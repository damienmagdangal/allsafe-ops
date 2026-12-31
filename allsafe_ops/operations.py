"""Durable ticket lifecycle. Only the worker executes provider operations."""

import json
import sqlite3
import time
import uuid
from datetime import datetime

from fastapi import HTTPException

from .db import audit, identifier, localday, now, transaction
from .events import emit
from .evidence import record_guest
from .scenarios import catalog, handlers

DONE = ("finished", "failed")
TRANSITIONS = {
    "New": ["Assigned"],
    "Assigned": ["In Progress", "Escalated"],
    "In Progress": ["On Hold", "Escalated"],
    "On Hold": ["In Progress", "Escalated"],
    "Escalated": ["In Progress", "On Hold"],
}


def completed(db, uid):
    return {
        r[0]
        for r in db.execute(
            "SELECT DISTINCT scenario FROM runs JOIN attempts ON attempts.run=runs.id WHERE uid=? AND score=100",
            (uid,),
        )
    }


def reserve(db, uid, scenario, provider, limit=0):
    settings = db.execute("SELECT * FROM settings").fetchone()
    if settings["killed"] or settings["paused"]:
        raise HTTPException(409, "Automation is stopped or paused.")
    spec = catalog(db).get(scenario)
    if not spec or provider not in spec["providers"]:
        raise HTTPException(422, "Unsupported scenario or provider.")
    if not set(spec["prerequisites"]) <= completed(db, uid):
        raise HTTPException(409, "Complete the prerequisite assessments first.")
    operational = int(spec["mode"] != "Free practice")
    if (
        operational
        and db.execute(
            "SELECT count(*) FROM tickets WHERE day=?", (localday(),)
        ).fetchone()[0]
        >= 4
    ):
        raise HTTPException(409, "Today's four tickets have been created.")
    rid = str(uuid.uuid4())
    try:
        db.execute(
            "INSERT INTO runs(id,uid,scenario,provider,operational,state,created,limit_minutes) VALUES(?,?,?,?,?,'queued',?,?)",
            (rid, uid, scenario, provider, operational, now(), limit),
        )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "A lab already holds this reservation.")
    audit(db, "lab.reserved", uid, rid)
    return rid


def owned(db, rid, user):
    row = db.execute(
        "SELECT * FROM runs WHERE id=? AND (uid=? OR ?='Administrator')",
        (rid, user["id"], user["role"]),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Lab session not found.")
    return dict(row)


def set_state(db, rid, state, detail=""):
    db.execute("UPDATE runs SET state=?,detail=? WHERE id=?", (state, detail, rid))
    audit(db, "lab." + state, run=rid, detail=detail)


def ticket_event(db, rid, event):
    ticket = db.execute("SELECT * FROM tickets WHERE run=?", (rid,)).fetchone()
    run = db.execute("SELECT scenario FROM runs WHERE id=?", (rid,)).fetchone()
    env = catalog(db)[run[0]]["environment"]
    emit(
        db,
        event,
        ticket["id"],
        {
            "ticket_id": ticket["id"],
            "title": ticket["title"],
            "priority": ticket["priority"],
            "severity": ticket["severity"],
            "hostname": env["hostname"],
            "service": env["service"],
            "status": ticket["status"],
            "assigned_team": "Infrastructure Operations",
        },
    )


def change(db, ticket, status, why=""):
    rid = ticket["run"]
    db.execute(
        "UPDATE tickets SET status=?,updated=?,resolved=CASE WHEN ?='Resolved' THEN ? ELSE resolved END WHERE run=?",
        (status, now(), status, now(), rid),
    )
    audit(db, "ticket." + status, run=rid, detail=why)
    event = {
        "Closed": "ticket.closed",
        "Assigned": "ticket.assigned",
        "Escalated": "ticket.escalated",
    }.get(status, "ticket.status_changed")
    ticket_event(db, rid, event)


def action(db, rid, user, verb, reason=""):
    run = owned(db, rid, user)
    ticket = db.execute("SELECT * FROM tickets WHERE run=?", (rid,)).fetchone()
    spec = catalog(db)[run["scenario"]]
    if verb == "recover":
        if (
            user["role"] != "Administrator"
            or run["state"] != "recovery"
            or db.execute("SELECT killed FROM settings").fetchone()[0]
        ):
            raise HTTPException(
                409,
                "Clear the emergency stop and select a recovery-blocked lab as administrator.",
            )
        set_state(db, rid, "recover_requested")
        return
    if (
        run["state"] != "active"
        or db.execute("SELECT killed FROM settings").fetchone()[0]
    ):
        raise HTTPException(409, "The lab is unavailable for this action.")
    if verb == "reset":
        set_state(db, rid, "reset_requested" if ticket else "close_requested")
    elif verb == "hint":
        hints = handlers()[spec["handler"]]["hints"]
        if not hints or spec["mode"] == "Practical assessment":
            raise HTTPException(409, "Hints are unavailable for this exercise.")
        n = min(run["hints"], len(hints) - 1)
        db.execute("UPDATE runs SET hints=min(hints+1,?) WHERE id=?", (len(hints), rid))
        audit(db, "mentor.hint", user["id"], rid)
        return {"hint": hints[n], "level": n + 1}
    elif ticket and verb in TRANSITIONS.get(ticket["status"], []):
        if verb == "Escalated" and not reason.strip():
            raise HTTPException(422, "Record the reason for escalation.")
        change(db, ticket, verb, reason)
    elif ticket and verb == "validate" and ticket["status"] == "In Progress":
        if spec["mode"] == "Change request" and not all(
            ticket[k].strip() for k in ("prechecks", "postchecks", "rollback")
        ):
            raise HTTPException(422, "Record change checks and rollback instructions.")
        change(db, ticket, "Validation")
        set_state(db, rid, "validate_requested")
    elif ticket and verb == "close" and ticket["status"] == "Resolved":
        approved = db.execute(
            "SELECT 1 FROM articles WHERE run=? AND status='Published'", (rid,)
        ).fetchone()
        if not approved or not all(
            ticket[k].strip() for k in ("notes", "summary", "evidence")
        ):
            raise HTTPException(
                409,
                "Publish the reviewed report and save the investigation, evidence and resolution first.",
            )
        set_state(db, rid, "close_requested")
    else:
        raise HTTPException(409, "This transition is unavailable.")
    return {}


def process_one(factory=None):
    live = factory is None
    if live:
        from .providers import provider as factory
    pending = {
        "queued": "preparing",
        "validate_requested": "validating",
        "close_requested": "cleaning",
        "recover_requested": "recovering",
        "reset_requested": "resetting",
        "stop_requested": "stopping",
    }
    with transaction() as db:
        row = db.execute(
            "SELECT * FROM runs WHERE state IN ('queued','validate_requested','close_requested','recover_requested','reset_requested','stop_requested') ORDER BY (state='stop_requested') DESC,created LIMIT 1"
        ).fetchone()
        if not row:
            return False
        run = dict(row)
        rid = run["id"]
        kind = pending[run["state"]]
        set_state(db, rid, kind)
        spec = catalog(db)[run["scenario"]]
        ticket = db.execute("SELECT * FROM tickets WHERE run=?", (rid,)).fetchone()
    adapter = None

    def gate():
        with transaction() as db:
            if db.execute("SELECT killed FROM settings").fetchone()[0]:
                raise RuntimeError("emergency stop")

    try:
        adapter = factory(run["provider"], rid, spec)
        if kind == "stopping":
            adapter.destroy()
            with transaction() as db:
                set_state(
                    db,
                    rid,
                    "recovery" if ticket else "failed",
                    "Emergency stop verified. Recover to reopen the assigned lab."
                    if ticket
                    else "Stopped safely.",
                )
            return True
        if kind == "cleaning":
            adapter.destroy()
            with transaction() as db:
                if ticket:
                    change(db, ticket, "Closed")
                set_state(db, rid, "finished")
            return True
        gate()
        if kind in ("recovering", "resetting"):
            adapter.destroy()
            if not ticket:
                with transaction() as db:
                    set_state(db, rid, "failed", "Removal verified.")
                return True
            with transaction() as db:
                change(db, ticket, "In Progress", "Rebuilding the isolated lab.")
                db.execute("UPDATE articles SET status='Draft' WHERE run=?", (rid,))
            kind = "preparing"
        handler = handlers()[spec["handler"]]
        if kind == "preparing":
            adapter.provision()
            initial = adapter.inspect()
            checkpoint = adapter.snapshot()
            with transaction() as db:
                db.execute(
                    "UPDATE runs SET initial=?,checkpoint=? WHERE id=?",
                    (json.dumps(initial), checkpoint, rid),
                )
            for step in ("preflight", "prepare", "fault", "symptom"):
                gate()
                if not adapter.execute(handler[step]):
                    raise RuntimeError(step)
                with transaction() as db:
                    audit(db, "handler." + step, run=rid)
            gate()
            with transaction() as db:
                if db.execute("SELECT killed FROM settings").fetchone()[0]:
                    raise RuntimeError("emergency stop")
                if run["operational"] and not ticket:
                    prefix = {
                        "Change request": "CHG",
                        "Incident troubleshooting": "INC",
                    }.get(spec["mode"], "SR")
                    tid = identifier(db, prefix)
                    priority, severity = (
                        ("P2", "high") if prefix == "INC" else ("P3", "low")
                    )
                    db.execute(
                        "INSERT INTO tickets(id,run,title,type,priority,severity,status,day,created,updated) VALUES(?,?,?,?,?,?,'New',?,?,?)",
                        (
                            tid,
                            rid,
                            spec["title"],
                            {
                                "INC": "Incident",
                                "SR": "Service request",
                                "CHG": "Change request",
                            }[prefix],
                            priority,
                            severity,
                            localday(),
                            now(),
                            now(),
                        ),
                    )
                    ticket_event(db, rid, "ticket.created")
                set_state(db, rid, "active")
            return True
        if kind == "validating":
            gate()
            adapter.inspect()
            results = []
            for chk in handler["checks"]:
                gate()
                results.append(
                    {
                        "label": chk["label"],
                        "competency": chk["competency"],
                        "passed": adapter.execute(chk["script"]),
                    }
                )
            score = (
                round(100 * sum(c["passed"] for c in results) / len(results))
                if results
                else 0
            )
            elapsed = max(
                0, int(time.time() - datetime.fromisoformat(run["created"]).timestamp())
            )
            if run["limit_minutes"] and elapsed > 60 * run["limit_minutes"]:
                score = 0
                results.append(
                    {
                        "label": "Assessment time limit",
                        "competency": "Time management",
                        "passed": False,
                    }
                )
            with transaction() as db:
                if db.execute("SELECT killed FROM settings").fetchone()[0]:
                    raise RuntimeError("emergency stop")
                attempt = db.execute(
                    "INSERT INTO attempts(run,at,score,results,seconds,hints) VALUES(?,?,?,?,?,?)",
                    (rid, now(), score, json.dumps(results), elapsed, run["hints"]),
                ).lastrowid
                record_guest(db, attempt, spec, live=live)
                passed = score == 100
                change(db, ticket, "Resolved" if passed else "In Progress")
                ticket_event(
                    db,
                    rid,
                    "ticket.validation_passed"
                    if passed
                    else "ticket.validation_failed",
                )
                emit(db, "assessment.completed", ticket["id"])
                if passed:
                    from .knowledge import generate_report

                    generate_report(db, run, ticket, spec, results)
                    emit(db, "learning.milestone_completed", ticket["id"])
                set_state(db, rid, "active")
            return True
    except Exception as exc:
        # Failure descriptions never persist guest output, parameters or credentials.
        detail = type(exc).__name__
        with transaction() as db:
            audit(db, "operation.failed", run=rid, detail=kind + " " + detail)
            emit(
                db,
                "lab.provision_failed"
                if kind == "preparing"
                else "lab.recovery_failed",
                rid,
            )
        try:
            if adapter is None:
                raise RuntimeError("No provider")
            if kind == "preparing":
                with transaction() as db:
                    checkpoint = db.execute(
                        "SELECT checkpoint FROM runs WHERE id=?", (rid,)
                    ).fetchone()[0]
                if checkpoint:
                    adapter.restore(checkpoint)
            adapter.destroy()
            with transaction() as db:
                set_state(
                    db,
                    rid,
                    "recovery" if ticket else "failed",
                    "Guest removal verified after " + kind + ".",
                )
        except Exception:
            with transaction() as db:
                set_state(
                    db,
                    rid,
                    "recovery",
                    "Recovery could not be verified. Check provider health and request recovery.",
                )
                emit(db, "lab.recovery_failed", rid)
    return True


def restart_recovery(db):
    for row in db.execute(
        "SELECT id FROM runs WHERE state IN ('preparing','validating','resetting','cleaning','recovering','stopping')"
    ).fetchall():
        set_state(
            db,
            row["id"],
            "recovery",
            "Worker interrupted. Verify the guest before recovery.",
        )


def schedule(db):
    cfg = db.execute("SELECT * FROM settings").fetchone()
    if (
        cfg["paused"]
        or cfg["killed"]
        or not cfg["scheduler_minutes"]
        or cfg["next_due"] > time.time()
    ):
        return
    db.execute(
        "UPDATE settings SET next_due=?", (time.time() + cfg["scheduler_minutes"] * 60,)
    )
    candidates = [
        s
        for s in catalog(db).values()
        if s["mode"]
        in ("Service request", "Incident troubleshooting", "Change request")
        and set(s["prerequisites"]) <= completed(db, cfg["scheduled_uid"])
        and any(json.loads(cfg["health"]).get(p) == "Ready" for p in s["providers"])
    ]
    if candidates:
        n = db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        spec = candidates[n % len(candidates)]
        try:
            reserve(
                db,
                cfg["scheduled_uid"],
                spec["id"],
                next(
                    p
                    for p in spec["providers"]
                    if json.loads(cfg["health"]).get(p) == "Ready"
                ),
            )
        except HTTPException:
            pass
