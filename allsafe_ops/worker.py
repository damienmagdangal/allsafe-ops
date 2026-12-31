import asyncio
import json
import os
import time
from contextlib import suppress

from websockets.asyncio.server import serve

from .db import audit, digest, directory, transaction, MANILA
from .events import emit, send_one
from .incidents import maintain_lab
from .operations import process_one, restart_recovery, schedule
from .providers import health, provider
from .scenarios import catalog
from datetime import datetime, timedelta

PORT = int(os.getenv("ALLSAFE_OPS_WORKER_PORT", "8471"))


def reports(db):
    today = datetime.now(MANILA).date()
    end = today.isoformat()
    periods = [("daily", today - timedelta(days=1))]
    if today.weekday() == 0:
        periods.append(("weekly", today - timedelta(days=7)))
    for name, start in periods:
        key = name + "-" + start.isoformat()
        if db.execute("INSERT OR IGNORE INTO reports VALUES(?)", (key,)).rowcount:
            tickets = db.execute(
                "SELECT count(*) FROM tickets WHERE day>=? AND day<?",
                (start.isoformat(), end),
            ).fetchone()[0]
            attempts = db.execute(
                "SELECT count(*) FROM attempts WHERE date(at,'+8 hours')>=? AND date(at,'+8 hours')<?",
                (start.isoformat(), end),
            ).fetchone()[0]
            emit(
                db, "report." + name, key, {"tickets": tickets, "assessments": attempts}
            )


def lock_worker():
    f = (directory() / "worker.lock").open("a+b")
    if os.name == "nt":
        import msvcrt

        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    return f


connections = {}


async def terminal(ws):
    term = None
    rid = None
    counted = False
    tasks = []
    try:
        token = await asyncio.wait_for(ws.recv(), 3)
        with transaction() as db:
            grant = db.execute(
                """SELECT r.*,g.session FROM grants g JOIN sessions s ON s.token=g.session
                         JOIN runs r ON r.id=g.run WHERE g.token=? AND g.expires>? AND s.expires>? AND s.uid=r.uid
                         AND r.state='active' AND (SELECT killed FROM settings)=0""",
                (digest(token), time.time(), time.time()),
            ).fetchone()
            db.execute(
                "DELETE FROM grants WHERE token=? OR expires<?",
                (digest(token), time.time()),
            )
            if not grant:
                return
            rid = grant["id"]
            if connections.get(rid, 0) >= 3:
                return
            spec = catalog(db)[grant["scenario"]]
            audit(db, "terminal.opened", grant["uid"], rid)
        connections[rid] = connections.get(rid, 0) + 1
        counted = True
        adapter = await asyncio.to_thread(provider, grant["provider"], rid, spec)
        term = await asyncio.to_thread(adapter.terminal)
        last_input = time.monotonic()

        async def receive():
            nonlocal last_input
            async for message in ws:
                if isinstance(message, bytes) and len(message) <= 16384:
                    await asyncio.to_thread(term.write, message)
                elif isinstance(message, str):
                    cols, lines = json.loads(message)["size"]
                    if 20 <= cols <= 400 and 5 <= lines <= 180:
                        await asyncio.to_thread(term.resize, cols, lines)
                last_input = time.monotonic()

        async def output():
            while data := await asyncio.to_thread(term.read):
                await ws.send(data)

        async def monitor():
            while time.monotonic() - last_input < 600:
                with transaction() as db:
                    valid = db.execute(
                        """SELECT 1 FROM sessions s,runs r,settings c WHERE s.token=? AND s.expires>? AND s.uid=r.uid
                                     AND r.id=? AND r.state='active' AND c.killed=0""",
                        (grant["session"], time.time(), rid),
                    ).fetchone()
                if not valid:
                    break
                await asyncio.sleep(0.5)

        tasks = [asyncio.create_task(fn()) for fn in (receive, output, monitor)]
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    except Exception:
        pass
    finally:
        if term:
            with suppress(Exception):
                await asyncio.to_thread(term.close)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        if counted:
            connections[rid] -= 1
            with transaction() as db:
                audit(db, "terminal.closed", run=rid)


async def run():
    lock = lock_worker()
    with transaction() as db:
        restart_recovery(db)

    async def housekeeping():
        while True:
            await asyncio.to_thread(maintain_lab)
            states = await asyncio.to_thread(health)
            with transaction() as db:
                db.execute(
                    "UPDATE settings SET heartbeat=?,health=?",
                    (time.time(), json.dumps(states)),
                )
                schedule(db)
                reports(db)
            await asyncio.sleep(5)

    async def events():
        while True:
            await asyncio.to_thread(send_one)
            await asyncio.sleep(1)

    workers = []
    try:
        async with serve(
            terminal,
            os.getenv("ALLSAFE_OPS_WORKER_BIND", "127.0.0.1"),
            PORT,
            max_size=32768,
            open_timeout=3,
        ):
            workers = [asyncio.create_task(f()) for f in (housekeeping, events)]
            while True:
                for task in workers:
                    if task.done():
                        task.result()
                handled = await asyncio.to_thread(process_one)
                if not handled:
                    await asyncio.sleep(0.35)
    finally:
        for task in workers:
            task.cancel()
        lock.close()
