"""Fenced single-slot leases for the local Proxmox rehearsal only."""

import hashlib
import json
import os
from datetime import datetime, timedelta

from fastapi import HTTPException

from . import fixture, observer, pve

MODE = "pve_mock"


def initialize(db):
    if pve.enabled():
        db.execute(
            "INSERT OR IGNORE INTO lab_device(slot,inventory) VALUES(1,?)",
            (json.dumps(pve.inventory()),),
        )


def device(db):
    return db.execute("SELECT * FROM lab_device WHERE slot=1").fetchone()


def current(db):
    return db.execute("SELECT * FROM lab_leases WHERE released IS NULL").fetchone()


def adapter(db, r, stamp):
    lease = current(db)
    pve.require(lease and lease["incident"] == r["id"], "fence")
    return pve.Adapter(db, pve.Fence(r["id"], lease["generation"]), stamp)


def remaining_minutes():
    try:
        minutes = int(os.getenv("ALLSAFE_OPS_PVE_LEASE_MINUTES", "120"))
    except ValueError:
        return 0
    return minutes if 5 <= minutes <= 120 else 0


def health(db):
    initialize(db)
    target = device(db)
    lease = current(db)
    stopped = bool(db.execute("SELECT killed FROM settings").fetchone()[0])
    reason = "ready"
    if not pve.enabled():
        reason = "disabled"
    elif stopped:
        reason = "stopped"
    elif not target["online"]:
        reason = "offline"
    elif not remaining_minutes():
        reason = "capacity"
    else:
        try:
            pve.check(json.loads(target["inventory"]), True)
            if lease and lease["state"] == "RECOVERY_REQUIRED":
                reason = "recovery_required"
            else:
                pve.require(
                    target["power"] == ("running" if lease else "stopped"), "power"
                )
        except (pve.Denied, ValueError):
            reason = "blocked"
    return dict(
        enabled=pve.enabled(),
        live=False,
        health=reason,
        reserved=lease is not None,
        minutes=remaining_minutes(),
        available=not lease and reason == "ready",
    )


def admit(db):
    report = health(db)
    if report["reserved"]:
        raise HTTPException(
            409, "The rehearsal guest is reserved. Use the standard mock or try later."
        )
    if not report["available"]:
        raise HTTPException(503, "Proxmox rehearsal unavailable. Check lab health.")


def reserve(db, r, stamp, seed):
    expires = (
        datetime.fromisoformat(stamp) + timedelta(minutes=remaining_minutes())
    ).isoformat()
    db.execute(
        """INSERT INTO lab_leases(slot,incident,state,expires,seed)
            VALUES(1,?,'PREPARING',?,?)""",
        (r["id"], expires, seed),
    )
    client = adapter(db, r, stamp)
    client.log("reserve")
    return reset(client, False)


def reset(client, cleanup):
    db = client.db
    lease = current(db)
    power = client.guard(cleanup=cleanup)
    if power == "running":
        pve.require(cleanup, "power")
        client.lifecycle("stop", cleanup=True)
    client.lifecycle("rollback", cleanup=cleanup)
    # The synthetic offline snapshot is the deterministic, original clean image.
    env = fixture.provision(lease["seed"])
    db.execute(
        """INSERT INTO incident_private VALUES(?,?) ON CONFLICT(incident)
                DO UPDATE SET fixture=excluded.fixture""",
        (lease["incident"], json.dumps(env)),
    )
    client.lifecycle("start", cleanup=cleanup)
    clean = read(db, lease["incident"])
    try:
        pve.require(clean == env and observer.healthy(clean) is True, "baseline")
    except (TimeoutError, ValueError, KeyError, TypeError) as exc:
        raise pve.Denied("baseline") from exc
    client.guard(cleanup=cleanup, agent=True)
    client.log("baseline")
    return clean


def read(db, id):
    row = db.execute(
        "SELECT fixture FROM incident_private WHERE incident=?", (id,)
    ).fetchone()
    pve.require(row is not None, "missing")
    try:
        env = json.loads(row[0])
    except ValueError as exc:
        raise pve.Denied("missing") from exc
    pve.require(
        isinstance(env, dict) and env.get("version") == fixture.VERSION, "version"
    )
    return env


def fingerprint(env):
    return hashlib.sha256(json.dumps(env, sort_keys=True).encode()).hexdigest()


def save(db, r, stamp, operation):
    client = adapter(db, r, stamp)
    client.guard(agent=True)
    state = read(db, r["id"])
    db.execute(
        "UPDATE lab_leases SET state='ACTIVE',checkpoint=? WHERE generation=?",
        (fingerprint(state), client.fence.generation),
    )
    client.log(operation)


def verify(db, r, stamp):
    client = adapter(db, r, stamp)
    client.guard(agent=True)
    pve.require(
        current(db)["checkpoint"] == fingerprint(read(db, r["id"])), "checkpoint"
    )


def hold(db, r, stamp, reason):
    client = adapter(db, r, stamp)
    db.execute(
        "UPDATE lab_leases SET state='RECOVERY_REQUIRED' WHERE generation=?",
        (client.fence.generation,),
    )
    client.log("quarantine", reason)


def release(db, r, stamp):
    client = adapter(db, r, stamp)
    client.log("revoke")
    reset(client, True)
    client.lifecycle("stop", cleanup=True)
    pve.require(client.guard(cleanup=True) == "stopped", "power")
    db.execute(
        """UPDATE lab_leases SET state='RELEASED',released=?,seed=NULL,
        checkpoint=NULL,previous=NULL WHERE generation=?""",
        (stamp, client.fence.generation),
    )
    client.log("release")


def history(db, id):
    row = db.execute("SELECT * FROM lab_leases WHERE incident=?", (id,)).fetchone()
    if not row:
        return None
    return dict(
        state=row["state"],
        expires=row["expires"],
        actions=[
            dict(x)
            for x in db.execute(
                """SELECT at,operation,result FROM lab_actions
            WHERE generation=? ORDER BY id DESC LIMIT 12""",
                (row["generation"],),
            )
        ],
    )
