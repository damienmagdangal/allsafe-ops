"""Transactional mock lifecycle. No job, side effect or lease outside SQLite."""

import json
import secrets
from datetime import datetime, timedelta

from fastapi import HTTPException

from ..db import audit, identifier, localday
from . import fixture, observer

FLOW = {
    "REQUESTED": {"PROVISIONING"},
    "PROVISIONING": {"BASELINE_VALIDATION"},
    "BASELINE_VALIDATION": {"SCENARIO_GENERATION"},
    "SCENARIO_GENERATION": {"SCENARIO_VALIDATION"},
    "SCENARIO_VALIDATION": {"FAULT_APPLICATION"},
    "FAULT_APPLICATION": {"FAULT_VERIFICATION"},
    "FAULT_VERIFICATION": {"READY"},
    "READY": {"IN_PROGRESS"},
    "IN_PROGRESS": {"PAUSED", "SUBMITTED"},
    "PAUSED": {"IN_PROGRESS"},
    "SUBMITTED": {"VALIDATING"},
    "VALIDATING": {"RESOLVED", "PARTIALLY_RESOLVED", "FAILED", "INCONCLUSIVE"},
    "INCONCLUSIVE": {"VALIDATING"},
    "PARTIALLY_RESOLVED": {"IN_PROGRESS", "REVIEWED"},
    "FAILED": {"IN_PROGRESS", "REVIEWED"},
    "RESOLVED": {"REVIEWED"},
    "SURRENDERED": {"REVIEWED"},
    "REVIEWED": {"RESTORING"},
    "ERROR": {"RESTORING"},
    "CANCELLED": {"RESTORING"},
    "EXPIRED": {"RESTORING"},
    "RESTORING": {"ARCHIVED"},
}
for state in (
    "READY",
    "IN_PROGRESS",
    "PAUSED",
    "PARTIALLY_RESOLVED",
    "FAILED",
    "INCONCLUSIVE",
):
    FLOW[state].update(("CANCELLED", "EXPIRED"))
FLOW["IN_PROGRESS"].add("SURRENDERED")


def seconds(start, end):
    return max(
        0,
        int(
            (
                datetime.fromisoformat(end) - datetime.fromisoformat(start)
            ).total_seconds()
        ),
    )


def elapsed(row, stamp):
    return row["elapsed"] + (seconds(row["since"], stamp) if row["since"] else 0)


def owned(db, uid, id):
    row = db.execute(
        "SELECT * FROM incidents WHERE uid=? AND id=?", (uid, id)
    ).fetchone()
    if not row:
        raise HTTPException(404, "Incident not found.")
    return dict(row)


def event(db, r, stamp, label, state=None):
    if state:
        if state not in FLOW[r["state"]] and not (
            state == "ERROR" and r["state"] != "ARCHIVED"
        ):
            raise RuntimeError("Invalid incident transition")
        if r["since"]:
            r["elapsed"] = elapsed(r, stamp)
            r["since"] = None
        if state == "IN_PROGRESS":
            r["since"] = stamp
        r["state"] = state
    r["revision"] += 1
    db.execute(
        "INSERT INTO incident_events VALUES(?,?,?,?,?,?)",
        (r["id"], r["revision"], stamp, elapsed(r, stamp), r["state"], label),
    )
    if state:
        audit(db, "mock." + state.lower(), r["uid"], detail=r["id"])


def persist(db, r):
    db.execute(
        """UPDATE incidents SET state=:state,revision=:revision,elapsed=:elapsed,
        since=:since,hints=:hints,report=:report,outcome=:outcome,review=:review,
        closed=:closed,number=:number,ticket=:ticket WHERE id=:id AND uid=:uid""",
        r,
    )


def archive(db, r, stamp, reason, env=None):
    if reason != "REVIEWED":
        event(db, r, stamp, reason.replace("_", " ").title(), reason)
        r["outcome"] = reason
    if reason in ("REVIEWED", "SURRENDERED"):
        r["review"] = json.dumps(fixture.debrief(env, r["difficulty"]))
        event(db, r, stamp, "Debrief released", "REVIEWED")
    event(db, r, stamp, "Discarding isolated model", "RESTORING")
    db.execute("DELETE FROM incident_private WHERE incident=?", (r["id"],))
    if db.execute(
        "SELECT 1 FROM incident_private WHERE incident=?", (r["id"],)
    ).fetchone():
        raise RuntimeError("Mock cleanup failed")
    event(db, r, stamp, "Model discarded", "ARCHIVED")
    r["closed"] = stamp
    persist(db, r)


def reconcile(db, uid, stamp):
    active = db.execute(
        "SELECT * FROM incidents WHERE uid=? AND closed IS NULL", (uid,)
    ).fetchone()
    if not active:
        return
    r = dict(active)
    if db.execute("SELECT killed FROM settings").fetchone()[0]:
        archive(db, r, stamp, "CANCELLED")
    elif seconds(r["created"], stamp) >= 30 * 86400 or (
        r["since"] and r["minutes"] and elapsed(r, stamp) >= r["minutes"] * 60
    ):
        if r["since"] and r["minutes"]:
            r["elapsed"] = r["minutes"] * 60
            r["since"] = None
        archive(db, r, stamp, "EXPIRED")


def prepare(db, user, stamp, data, key, body, difficulty):
    seed = secrets.token_hex(16)
    id = secrets.token_hex(16)
    db.execute(
        """INSERT INTO incidents(id,uid,request_key,request_body,day,created,difficulty,minutes)
        VALUES(?,?,?,?,?,?,?,?)""",
        (
            id,
            user["id"],
            key,
            body,
            str(localday(datetime.fromisoformat(stamp))),
            stamp,
            difficulty,
            data.minutes,
        ),
    )
    r = owned(db, user["id"], id)

    def stage(state):
        event(db, r, stamp, state.replace("_", " ").title(), state)

    event(db, r, stamp, "Requested")
    try:
        stage("PROVISIONING")
        env = fixture.provision(seed)
        stage("BASELINE_VALIDATION")
        if not observer.healthy(env):
            raise ValueError()
        stage("SCENARIO_GENERATION")
        plan = fixture.generate(env, difficulty, seed)
        stage("SCENARIO_VALIDATION")
        if not fixture.approved(env, difficulty, plan):
            raise ValueError()
        stage("FAULT_APPLICATION")
        fixture.apply(env, plan)
        stage("FAULT_VERIFICATION")
        if not observer.reproduced(env, plan):
            raise ValueError()
    except (ValueError, KeyError, TypeError, TimeoutError):
        archive(db, r, stamp, "ERROR")
        return r
    db.execute("INSERT INTO incident_private VALUES(?,?)", (id, json.dumps(env)))
    r["ticket"] = json.dumps(dict(**fixture.ticket(env), engineer=user["name"]))
    r["number"] = identifier(db, "INC")
    stage("READY")
    persist(db, r)
    return r


def verdicts(db, id):
    return [
        dict(
            revision=x["revision"],
            submitted=x["submitted"],
            elapsed=x["elapsed"],
            hints=x["hints"],
            report=json.loads(x["report"]),
            result=json.loads(x["result"]) if x["result"] else None,
        )
        for x in db.execute(
            """SELECT s.*,v.result FROM incident_reports s
              LEFT JOIN incident_verdicts v USING(incident,revision)
              WHERE s.incident=? ORDER BY s.revision""",
            (id,),
        )
    ]


def assess(db, r, stamp, env):
    event(db, r, stamp, "Independent client checks", "VALIDATING")
    revision = db.execute(
        "SELECT MAX(revision) FROM incident_reports WHERE incident=?", (r["id"],)
    ).fetchone()[0]
    try:
        if env.get("settling", "") > stamp:
            raise TimeoutError()
        result = observer.validate(env)
    except TimeoutError:
        event(
            db,
            r,
            stamp,
            "No stable observation yet. Reassess the frozen report.",
            "INCONCLUSIVE",
        )
        r["outcome"] = "INCONCLUSIVE"
        return
    db.execute(
        "INSERT INTO incident_verdicts VALUES(?,?,?,?)",
        (r["id"], revision, stamp, json.dumps(result)),
    )
    r["outcome"] = result["outcome"]
    event(db, r, stamp, result["reason"], result["outcome"])
    if result["outcome"] == "RESOLVED":
        archive(db, r, stamp, "REVIEWED", env)


def act(db, r, stamp, data):
    action = data.action
    if action == "cancel":
        archive(db, r, stamp, "CANCELLED")
        return
    private = db.execute(
        "SELECT fixture FROM incident_private WHERE incident=?", (r["id"],)
    ).fetchone()
    env = json.loads(private[0]) if private else {}
    if env.get("version") != fixture.VERSION:
        archive(db, r, stamp, "ERROR")
        return
    steps = {
        "accept": ("READY", "IN_PROGRESS"),
        "pause": ("IN_PROGRESS", "PAUSED"),
        "resume": ("PAUSED", "IN_PROGRESS"),
    }
    state = r["state"]
    if action in steps and state == steps[action][0]:
        label = {
            "accept": "Ticket accepted",
            "pause": "Investigation paused",
            "resume": "Investigation resumed",
        }[action]
        event(db, r, stamp, label, steps[action][1])
    elif action == "reassess" and state == "INCONCLUSIVE":
        assess(db, r, stamp, env)
    elif state in ("PARTIALLY_RESOLVED", "FAILED") and action in ("retry", "finish"):
        if action == "finish":
            archive(db, r, stamp, "REVIEWED", env)
            return
        if len(verdicts(db, r["id"])) >= 3 or env["unsafe"]:
            raise HTTPException(409, "Finish this review and start a fresh incident.")
        r["outcome"] = None
        event(db, r, stamp, "Further investigation", "IN_PROGRESS")
    elif state != "IN_PROGRESS":
        raise HTTPException(409, "This operation is unavailable in the current state.")
    elif action == "surrender":
        archive(db, r, stamp, "SURRENDERED", env)
        return
    elif action == "submit":
        if (
            not all(value.strip() for value in json.loads(r["report"]).values())
            or r["report"] == "{}"
        ):
            raise HTTPException(
                422, "Complete all twelve report fields before submission."
            )
        event(db, r, stamp, "Report submitted", "SUBMITTED")
        db.execute(
            "INSERT INTO incident_reports VALUES(?,?,?,?,?,?)",
            (r["id"], r["revision"], stamp, r["report"], r["hints"], r["elapsed"]),
        )
        assess(db, r, stamp, env)
    elif action == "hint" and r["hints"] < 5:
        r["hints"] += 1
        event(db, r, stamp, f"Hint {r['hints']} requested")
    elif action == "probe" and data.target in fixture.PROBES:
        event(db, r, stamp, fixture.probe(env, data.target))
    elif action in ("change", "restart"):
        if action == "restart":
            env["running"] = env["saved"].copy()
            env["settling"] = (
                datetime.fromisoformat(stamp) + timedelta(seconds=5)
            ).isoformat()
            label = "Restarted from saved settings. Allow five seconds for observation."
        else:
            try:
                fixture.change(env, data.target, data.value, data.persist)
            except ValueError as exc:
                raise HTTPException(422, "Use a listed mock setting.") from exc
            label = f"{data.target} → {data.value} · " + (
                "saved" if data.persist else "runtime only"
            )
        db.execute(
            "UPDATE incident_private SET fixture=? WHERE incident=?",
            (json.dumps(env), r["id"]),
        )
        event(db, r, stamp, label)
    else:
        raise HTTPException(409, "Select an available action.")
    if not r["closed"]:
        persist(db, r)
