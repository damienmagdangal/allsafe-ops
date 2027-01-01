import asyncio
import json
import os
import secrets
import sqlite3
import time
from datetime import date
from typing import Literal
from urllib.parse import urlsplit

from starlette.websockets import WebSocketDisconnect
from fastapi import Depends, FastAPI, HTTPException, Response, WebSocket
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from pydantic import Field, SecretStr
from starlette.middleware.trustedhost import TrustedHostMiddleware
from websockets.asyncio.client import connect as wsconnect

from . import (
    career,
    curriculum,
    events,
    incidents,
    inventory,
    knowledge,
    network,
    night_shift,
    operations,
    placements,
    portfolio as projects,
    readiness,
    sql,
)
from .db import ROOT, audit, digest, localday, now, rows, transaction
from .knowledge import VISIBLE
from .scenarios import Scenario, catalog, reviewable
from .security import Input, admin, authenticate, sign_in

app = FastAPI(title="Allsafe Ops", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=[
        "localhost",
        "127.0.0.1",
        "[::1]",
        *filter(None, os.getenv("ALLSAFE_OPS_HOSTS", "").split(",")),
    ],
)
app.include_router(knowledge.router)
app.include_router(inventory.router)
app.include_router(night_shift.router)
app.include_router(network.router)
app.include_router(sql.router)
app.include_router(readiness.router)
app.include_router(projects.router)
app.include_router(career.router)
app.include_router(curriculum.router)
app.include_router(placements.router)
app.include_router(incidents.router)
app.include_router(incidents.lab_router)
app.mount("/assets", StaticFiles(directory=ROOT / "static"), name="assets")
app.post("/api/login")(sign_in)


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse(
        {
            "detail": "Invalid input in "
            + ", ".join(".".join(map(str, e["loc"])) for e in exc.errors())
        },
        status_code=422,
    )


class ReplacementToken(Input):
    token: SecretStr


@app.post("/api/integration/rotate")
def rotate(data: ReplacementToken, user=Depends(admin)):
    try:
        events.rotate_header_token(data.token.get_secret_value())
    except (OSError, ValueError):
        raise HTTPException(422, "Check the configured secret file and token format.")
    with transaction() as db:
        audit(db, "integration.credential_replaced", user["id"])
    return {"saved": True}


@app.middleware("http")
async def security_headers(request, call_next):
    if request.method in ("POST", "PUT", "PATCH"):
        size = request.headers.get("content-length", "")
        if not size.isdigit() or int(size) > 2_100_000:
            return JSONResponse(
                {"detail": "Send a bounded request with Content-Length."},
                status_code=413,
            )
    response = await call_next(request)
    response.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "SAMEORIGIN",
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; font-src 'self'; frame-src 'self'; frame-ancestors 'self'; object-src 'none'; base-uri 'none'; form-action 'self'",
        }
    )
    if request.url.path == "/assets/adops/worker.js":
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'"
        )
    return response


@app.get("/")
def index():
    return FileResponse(ROOT / "static/shell.html")


@app.get("/health")
def health():
    with transaction() as db:
        db.execute("SELECT id FROM settings").fetchone()
    return {"application": "Allsafe Ops", "status": "ok"}


@app.get("/api/me")
def me(user=Depends(authenticate)):
    return {k: v for k, v in user.items() if k != "token"}


@app.post("/api/logout")
def logout(response: Response, user=Depends(authenticate)):
    with transaction() as db:
        db.execute("DELETE FROM sessions WHERE token=?", (user["token"],))
    response.delete_cookie("allsafe_session")
    return {"signed_out": True}


class Prefs(Input):
    weekly: int = Field(ge=1, le=80)
    theme: Literal["dark", "light"]


@app.put("/api/settings")
def preferences(data: Prefs, user=Depends(authenticate)):
    with transaction() as db:
        db.execute(
            "UPDATE users SET weekly=?,theme=? WHERE id=?",
            (data.weekly, data.theme, user["id"]),
        )
    return {"saved": True}


@app.get("/api/overview")
def overview(user=Depends(authenticate), shift_history: bool = False):
    uid = user["id"]
    with transaction() as db:
        cfg = db.execute("SELECT * FROM settings").fetchone()
        specs = catalog(db)
        runs = rows(
            db,
            """SELECT r.id,r.uid,r.scenario,r.provider,r.operational,r.state,r.created,r.detail,t.id ticket,t.status,t.priority,t.title,u.name analyst
                     FROM runs r JOIN users u ON u.id=r.uid LEFT JOIN tickets t ON r.id=t.run WHERE r.uid=? OR ?='Administrator' ORDER BY r.created DESC,r.rowid DESC""",
            (uid, user["role"]),
        )
        attempts = rows(
            db,
            "SELECT attempts.*,r.scenario,t.id ticket FROM attempts JOIN runs r ON r.id=attempts.run LEFT JOIN tickets t ON t.run=r.id WHERE r.uid=? ORDER BY attempts.id DESC",
            (uid,),
        )
        for a in attempts:
            a["results"] = json.loads(a["results"])
        verified = sorted(operations.completed(db, uid))
        for s in specs.values():
            s["eligible"] = set(s["prerequisites"]) <= set(verified)
        docs = rows(
            db,
            "SELECT a.id,a.title,a.status,a.kind,a.run,a.updated,a.category,a.uid=:uid AS mine FROM articles a WHERE "
            + VISIBLE
            + " ORDER BY a.updated DESC",
            {"uid": uid},
        )
        return {
            "day": localday(),
            "campaign": night_shift.overview(db, uid, shift_history),
            "quota": db.execute(
                "SELECT count(*) FROM tickets WHERE day=?", (localday(),)
            ).fetchone()[0],
            "reserved": bool(
                db.execute(
                    "SELECT 1 FROM runs WHERE operational=1 AND state NOT IN('finished','failed')"
                ).fetchone()
            ),
            "worker_online": time.time() - cfg["heartbeat"] < 30,
            "providers": json.loads(cfg["health"]),
            "paused": bool(cfg["paused"]),
            "killed": bool(cfg["killed"]),
            "interval": cfg["scheduler_minutes"],
            "integration": bool(cfg["integration"]),
            "runs": runs,
            "attempts": attempts,
            "completed": verified,
            "network": network.progress(db, uid),
            "linux": network.systems.progress(db, uid),
            "sql": network.sql_path.progress(db, uid),
            "homelab": network.home_path.progress(db, uid),
            "proxmox": network.pve_path.progress(db, uid),
            "ai": network.ai_path.progress(db, uid),
            "projects": network.homelab.PROJECTS,
            "activity": rows(
                db,
                """SELECT date(at,'+8 hours') day, count(*) checks, sum(correct) correct
                   FROM network_attempts WHERE uid=? GROUP BY day ORDER BY day DESC""",
                (uid,),
            ),
            "sqlRelated": network.database.RELATED,
            "related": network.linux.RELATED,
            "catalog": list(specs.values()),
            "articles": docs,
            "tasks": rows(db, "SELECT * FROM tasks WHERE uid=? ORDER BY id", (uid,)),
            "delivery": rows(db, "SELECT state,count(*) n FROM events GROUP BY state"),
            "history": rows(
                db,
                "SELECT day,count(*) n FROM tickets GROUP BY day ORDER BY day DESC LIMIT 30",
            ),
        }


class Start(Input):
    scenario: str
    provider: Literal["docker", "virtualbox"]
    limit_minutes: int = Field(default=0, ge=0, le=240)


@app.post("/api/runs", status_code=202)
def start(data: Start, user=Depends(authenticate)):
    with transaction() as db:
        worker = db.execute("SELECT heartbeat, health FROM settings").fetchone()
        if (
            time.time() - worker["heartbeat"] >= 30
            or json.loads(worker["health"]).get(data.provider) != "Ready"
        ):
            raise HTTPException(
                409,
                "The provider is unavailable. Check the worker and provider setup before starting a lab.",
            )
        return {
            "id": operations.reserve(
                db, user["id"], data.scenario, data.provider, data.limit_minutes
            )
        }


@app.get("/api/runs/{rid}")
def run_detail(rid: str, user=Depends(authenticate)):
    with transaction() as db:
        run = operations.owned(db, rid, user)
        ticket = db.execute("SELECT * FROM tickets WHERE run=?", (rid,)).fetchone()
        return {
            "run": {k: v for k, v in run.items() if k not in ("initial", "checkpoint")},
            "ticket": dict(ticket) if ticket else None,
            "scenario": catalog(db)[run["scenario"]],
            "audit": rows(
                db,
                "SELECT at,action,detail FROM audit WHERE run=? ORDER BY id DESC",
                (rid,),
            ),
            "articles": rows(
                db,
                "SELECT a.id,a.title,a.status FROM articles a WHERE a.run=:run AND "
                + VISIBLE,
                {"run": rid, "uid": user["id"]},
            ),
            "attempts": rows(
                db,
                "SELECT at,score,results,seconds,hints FROM attempts WHERE run=? ORDER BY id DESC",
                (rid,),
            ),
        }


class Notes(Input):
    notes: str = Field(default="", max_length=8000)
    commands: str = Field(default="", max_length=8000)
    evidence: str = Field(default="", max_length=8000)
    summary: str = Field(default="", max_length=4000)
    prechecks: str = Field(default="", max_length=4000)
    postchecks: str = Field(default="", max_length=4000)
    rollback: str = Field(default="", max_length=4000)


@app.put("/api/runs/{rid}/notes")
def notes(rid: str, data: Notes, user=Depends(authenticate)):
    with transaction() as db:
        run = operations.owned(db, rid, user)
        if run["state"] != "active":
            raise HTTPException(409, "Save notes in an active lab.")
        db.execute(
            "UPDATE tickets SET notes=?,commands=?,evidence=?,summary=?,prechecks=?,postchecks=?,rollback=?,updated=? WHERE run=?",
            (*data.model_dump().values(), now(), rid),
        )
        audit(db, "ticket.notes_saved", user["id"], rid)
    return {"saved": True}


class Action(Input):
    action: str = Field(max_length=32)
    reason: str = Field(default="", max_length=2000)


@app.post("/api/runs/{rid}/actions")
def action(rid: str, data: Action, user=Depends(authenticate)):
    with transaction() as db:
        return operations.action(db, rid, user, data.action, data.reason)


@app.websocket("/terminal/{rid}")
async def terminal(ws: WebSocket, rid: str):
    origin = urlsplit(ws.headers.get("origin", ""))
    if origin.netloc != ws.headers.get("host") or origin.scheme != (
        "https" if ws.url.scheme == "wss" else "http"
    ):
        await ws.close(1008)
        return
    token = digest(ws.cookies.get("allsafe_session", ""))
    with transaction() as db:
        ok = db.execute(
            """SELECT r.id FROM sessions s JOIN runs r ON r.uid=s.uid WHERE s.token=? AND s.expires>? AND r.id=? AND r.state='active' AND (SELECT killed FROM settings)=0""",
            (token, time.time(), rid),
        ).fetchone()
        if ok:
            grant = secrets.token_urlsafe(32)
            db.execute("DELETE FROM grants WHERE expires<?", (time.time(),))
            db.execute(
                "INSERT INTO grants VALUES(?,?,?,?)",
                (digest(grant), token, rid, time.time() + 8),
            )
    if not ok:
        await ws.close(1008)
        return
    await ws.accept()
    tasks = []
    try:
        addr = os.getenv("ALLSAFE_OPS_WORKER_HOST", "127.0.0.1")
        port = int(os.getenv("ALLSAFE_OPS_WORKER_PORT", "8471"))
        async with wsconnect(
            f"ws://{addr}:{port}", max_size=32768, open_timeout=3, proxy=None
        ) as upstream:
            await upstream.send(grant)

            async def from_browser():
                while True:
                    msg = await ws.receive()
                    if msg["type"] == "websocket.disconnect":
                        return
                    data = (
                        msg.get("bytes")
                        if msg.get("bytes") is not None
                        else msg.get("text")
                    )
                    if data is None or len(data) > 16384:
                        return
                    await upstream.send(data)

            async def to_browser():
                async for msg in upstream:
                    await ws.send_bytes(msg)

            tasks = [asyncio.create_task(f()) for f in (from_browser, to_browser)]
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    except (OSError, RuntimeError, TimeoutError):
        pass
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        try:
            await ws.close()
        except (RuntimeError, WebSocketDisconnect):
            pass


class Task(Input):
    title: str = Field(min_length=1, max_length=160)
    stage: Literal[
        "Backlog", "Ready", "In Progress", "Practice", "Review", "Completed"
    ] = "Backlog"
    priority: Literal["Low", "Normal", "High"] = "Normal"
    due: date | None = None
    tags: str = Field(default="", max_length=240)
    platform: str = Field(default="", max_length=120)
    minutes: int = Field(default=30, ge=1, le=20000)
    scenario: str = ""
    article: str = ""
    prerequisite: int | None = None
    notes: str = Field(default="", max_length=8000)


@app.put("/api/tasks/{tid}")
def task(tid: int, data: Task, user=Depends(authenticate)):
    uid = user["id"]
    with transaction() as db:
        if data.scenario and data.scenario not in catalog(db):
            raise HTTPException(422, "Unknown scenario.")
        if data.article:
            knowledge.get_article(db, data.article, user)
        if data.prerequisite:
            chain = set()
            cursor = data.prerequisite
            while cursor:
                dep = db.execute(
                    "SELECT prerequisite,stage FROM tasks WHERE id=? AND uid=?",
                    (cursor, uid),
                ).fetchone()
                if not dep or cursor == tid or cursor in chain:
                    raise HTTPException(422, "Invalid prerequisite.")
                if data.stage != "Backlog" and dep["stage"] != "Completed":
                    raise HTTPException(409, "Complete the prerequisite first.")
                chain.add(cursor)
                cursor = dep["prerequisite"]
        vals = (
            *data.model_dump(mode="json").values(),
            now() if data.stage == "Completed" else None,
        )
        fields = "title stage priority due tags platform minutes scenario article prerequisite notes completed".split()
        if tid == 0:
            tid = db.execute(
                "INSERT INTO tasks(uid,"
                + ",".join(fields)
                + ") VALUES("
                + ",".join("?" for _ in range(13))
                + ")",
                (uid, *vals),
            ).lastrowid
        elif not db.execute(
            "UPDATE tasks SET "
            + ",".join(k + "=?" for k in fields)
            + " WHERE id=? AND uid=?",
            (*vals, tid, uid),
        ).rowcount:
            raise HTTPException(404, "Work item not found.")
        return {"id": tid}


class Automation(Input):
    paused: bool
    killed: bool
    interval: int = Field(ge=0, le=10080)
    account: str = Field(default="", max_length=32)


@app.put("/api/automation")
def automation(data: Automation, user=Depends(admin)):
    with transaction() as db:
        target = db.execute(
            "SELECT id FROM users WHERE name=?", (data.account or user["name"],)
        ).fetchone()
        if not target:
            raise HTTPException(422, "Unknown scheduler account.")
        old = db.execute("SELECT * FROM settings").fetchone()
        db.execute(
            "UPDATE settings SET paused=?,killed=?,scheduler_minutes=?,scheduled_uid=?,next_due=?",
            (
                data.paused,
                data.killed,
                data.interval,
                target[0],
                time.time() + data.interval * 60,
            ),
        )
        if data.killed:
            incidents.stop_all(db)
            db.execute(
                "UPDATE runs SET state='stop_requested' WHERE state IN ('active','queued','validate_requested','reset_requested','recover_requested','close_requested')"
            )
        if bool(old["paused"] or old["killed"]) != bool(data.paused or data.killed):
            events.emit(
                db,
                "system.automation_paused"
                if data.paused or data.killed
                else "system.automation_resumed",
                "automation",
            )
        audit(db, "automation.updated", user["id"])
    return {"saved": True}


@app.post("/api/imports")
def import_scenario(data: Scenario, user=Depends(admin)):
    spec = data.model_dump()
    try:
        reviewable(spec)
        with transaction() as db:
            db.execute(
                "INSERT INTO imports(id,manifest) VALUES(?,?)",
                (data.id, data.model_dump_json()),
            )
            audit(db, "scenario.imported", user["id"], detail=data.id)
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise HTTPException(422, str(exc))
    return {"id": data.id, "enabled": False}


@app.get("/api/admin")
def administration(user=Depends(admin)):
    with transaction() as db:
        return {
            "imports": rows(db, "SELECT * FROM imports ORDER BY id"),
            "users": rows(db, "SELECT name,role FROM users ORDER BY name"),
            "audit": rows(
                db, "SELECT at,action,detail FROM audit ORDER BY id DESC LIMIT 100"
            ),
        }


@app.post("/api/imports/{key}/enable")
def enable(key: str, user=Depends(admin)):
    with transaction() as db:
        row = db.execute("SELECT manifest FROM imports WHERE id=?", (key,)).fetchone()
        if not row:
            raise HTTPException(404, "Import not found.")
        reviewable(Scenario.model_validate_json(row[0]).model_dump())
        db.execute("UPDATE imports SET enabled=1 WHERE id=?", (key,))
        audit(db, "scenario.approved", user["id"], detail=key)
    return {"enabled": True}


class Integration(Input):
    enabled: bool
    subscriptions: list[str] = Field(max_length=30)


@app.get("/api/integration")
def integration(user=Depends(admin)):
    with transaction() as db:
        cfg = db.execute("SELECT integration,subscriptions FROM settings").fetchone()
        dest = os.getenv("ALLSAFE_OPS_WEBHOOK_URL", "")
        url = urlsplit(dest)
        return {
            "name": "n8n notifications",
            "enabled": bool(cfg[0]),
            "destination": (
                url.scheme + "://" + (url.hostname or "") + " (pinned path)"
            )
            if dest
            else "",
            "can_rotate": bool(os.getenv("ALLSAFE_OPS_WEBHOOK_TOKEN_FILE")),
            "auth_configured": bool(
                os.getenv("ALLSAFE_OPS_WEBHOOK_TOKEN")
                or os.path.isfile(os.getenv("ALLSAFE_OPS_WEBHOOK_TOKEN_FILE", ""))
            ),
            "subscriptions": json.loads(cfg[1]),
            "types": events.EVENTS,
            "events": rows(
                db,
                "SELECT id,type,at,state,result,attempts FROM events ORDER BY rowid DESC LIMIT 150",
            ),
            "deliveries": rows(
                db, "SELECT * FROM deliveries ORDER BY id DESC LIMIT 150"
            ),
        }


@app.put("/api/integration")
def save_integration(data: Integration, user=Depends(admin)):
    if not set(data.subscriptions) <= set(events.EVENTS):
        raise HTTPException(422, "Unknown event subscription.")
    if data.enabled:
        try:
            events.destination()
        except ValueError:
            raise HTTPException(
                422,
                "Configure the approved URL, IP and header secret in the service environment.",
            )
    with transaction() as db:
        db.execute(
            "UPDATE settings SET integration=?,subscriptions=?",
            (data.enabled, json.dumps(data.subscriptions)),
        )
        audit(db, "integration.updated", user["id"])
    return {"saved": True}


@app.post("/api/integration/test")
def test_event(user=Depends(admin)):
    with transaction() as db:
        cfg = db.execute("SELECT integration,subscriptions FROM settings").fetchone()
        if not cfg[0] or "integration.test" not in json.loads(cfg[1]):
            raise HTTPException(
                409, "Enable the integration and subscribe to integration.test."
            )
        return {"id": events.emit(db, "integration.test", "manual-test")}


@app.post("/api/integration/retry/{eid}")
def retry(eid: str, user=Depends(admin)):
    with transaction() as db:
        if not db.execute(
            "UPDATE events SET state='pending',attempts=0,due=0 WHERE id=? AND state='failed'",
            (eid,),
        ).rowcount:
            raise HTTPException(409, "Only failed deliveries can be retried.")
        audit(db, "integration.retry", user["id"], detail=eid)
    return {"queued": True}


@app.get("/api/portfolio")
def portfolio(user=Depends(authenticate)):
    with transaction() as db:
        records = rows(
            db,
            "SELECT t.id,t.type,t.status,r.scenario,a.at,a.score,a.hints,a.seconds FROM attempts a JOIN runs r ON r.id=a.run JOIN tickets t ON t.run=r.id WHERE r.uid=? ORDER BY a.id",
            (user["id"],),
        )
    return JSONResponse(
        {"organization": "Allsafe Cybersecurity", "assessments": records},
        headers={
            "Content-Disposition": 'attachment; filename="allsafe-portfolio.json"'
        },
    )
