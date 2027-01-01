"""Transactional mock lifecycle. No job, side effect or lease outside SQLite."""

import json
import secrets
from datetime import datetime, timedelta

from fastapi import HTTPException

from ..db import audit, identifier, localday
from . import assessment, catalog, fixture, observer, lab, pve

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
SUSPENDABLE = {
    "READY",
    "IN_PROGRESS",
    "PAUSED",
    "INCONCLUSIVE",
    "PARTIALLY_RESOLVED",
    "FAILED",
}
for state in SUSPENDABLE:
    FLOW[state].update(("PAUSED_OFFLINE", "CANCELLED", "EXPIRED"))
FLOW["IN_PROGRESS"].add("SURRENDERED")
FLOW["PAUSED_OFFLINE"] = SUSPENDABLE | {"CANCELLED", "EXPIRED"}
FLOW["RECOVERY_REQUIRED"] = {"RESTORING"}
for state in FLOW:
    if state != "ARCHIVED":
        FLOW[state].add("RECOVERY_REQUIRED")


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


def quarantine(db, r, stamp, reason):
    lab.hold(db, r, stamp, reason)
    event(
        db,
        r,
        stamp,
        "Access revoked. Administrator recovery required.",
        "RECOVERY_REQUIRED",
    )
    persist(db, r)


def archive(db, r, stamp, reason, env=None):
    if reason != "REVIEWED":
        event(db, r, stamp, reason.replace("_", " ").title(), reason)
        r["outcome"] = reason
    if reason in ("REVIEWED", "SURRENDERED"):
        r["review"] = json.dumps(fixture.debrief(env, r["difficulty"]))
        event(db, r, stamp, "Debrief released", "REVIEWED")
    finish(db, r, stamp)


def finish(db, r, stamp):
    event(db, r, stamp, "Discarding isolated model", "RESTORING")
    if r["mode"] == lab.MODE:
        try:
            lab.release(db, r, stamp)
        except pve.Denied as exc:
            quarantine(db, r, stamp, str(exc))
            return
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
    if r["state"] == "RECOVERY_REQUIRED":
        return
    if db.execute("SELECT killed FROM settings").fetchone()[0]:
        archive(db, r, stamp, "CANCELLED")
    elif seconds(r["created"], stamp) >= 30 * 86400 or (
        r["since"] and r["minutes"] and elapsed(r, stamp) >= r["minutes"] * 60
    ):
        if r["since"] and r["minutes"]:
            r["elapsed"] = r["minutes"] * 60
            r["since"] = None
        archive(db, r, stamp, "EXPIRED")
    elif r["mode"] == lab.MODE:
        lease = lab.current(db)
        if stamp >= lease["expires"]:
            archive(db, r, stamp, "EXPIRED")
        elif not lab.device(db)["online"]:
            if r["state"] != "PAUSED_OFFLINE":
                db.execute(
                    "UPDATE lab_leases SET state='OFFLINE', previous=? WHERE generation=?",
                    (r["state"], lease["generation"]),
                )
                event(
                    db, r, stamp, "Rehearsal offline. Clock paused.", "PAUSED_OFFLINE"
                )
                persist(db, r)
        else:
            try:
                if r["state"] == "PAUSED_OFFLINE":
                    db.execute(
                        "UPDATE lab_leases SET state='ACTIVE', previous=NULL WHERE generation=?",
                        (lease["generation"],),
                    )
                    lab.verify(db, r, stamp)
                    prior = lease["previous"]
                    event(
                        db,
                        r,
                        stamp,
                        "Reconnected. Identity and saved model verified.",
                        "PAUSED" if prior == "IN_PROGRESS" else prior,
                    )
                    persist(db, r)
                else:
                    lab.verify(db, r, stamp)
            except pve.Denied as exc:
                quarantine(db, r, stamp, str(exc))


def sweep(db, stamp):
    lease = lab.current(db)
    if lease:
        owner = db.execute(
            "SELECT uid FROM incidents WHERE id=?", (lease["incident"],)
        ).fetchone()
        reconcile(db, owner[0], stamp)


def prepare(db, user, stamp, data, key, body, difficulty, seed=None, focus=None):
    if data.mode == lab.MODE:
        lab.admit(db)
    seed = seed or secrets.token_hex(16)
    id = secrets.token_hex(16)
    db.execute(
        """INSERT INTO incidents(id,uid,request_key,request_body,day,created,difficulty,minutes,mode)
        VALUES(?,?,?,?,?,?,?,?,?)""",
        (
            id,
            user["id"],
            key,
            body,
            str(localday(datetime.fromisoformat(stamp))),
            stamp,
            difficulty,
            data.minutes,
            data.mode,
        ),
    )
    assessment.enroll(db, id, difficulty, data.minutes)
    r = owned(db, user["id"], id)

    def stage(state):
        event(db, r, stamp, state.replace("_", " ").title(), state)

    event(db, r, stamp, "Requested")
    try:
        stage("PROVISIONING")
        rehearsal = data.mode == lab.MODE
        env = lab.reserve(db, r, stamp, seed) if rehearsal else fixture.provision(seed)
        if data.categories and data.categories[0] in catalog.ROTATIONS:
            category = data.categories[0]
            if focus is not None:
                if category != "rotation" or focus not in catalog.ROTATIONS:
                    raise ValueError()
                category = focus
            fixture.rotation(env, category)
        stage("BASELINE_VALIDATION")
        if not observer.healthy(env):
            raise ValueError()
        stage("SCENARIO_GENERATION")
        plan = fixture.generate(env, difficulty, seed)
        stage("SCENARIO_VALIDATION")
        if not fixture.approved(env, difficulty, plan):
            raise ValueError()
        stage("FAULT_APPLICATION")
        if rehearsal:
            lab.adapter(db, r, stamp).fault(env, difficulty, plan)
        else:
            fixture.apply(env, plan)
        stage("FAULT_VERIFICATION")
        if not observer.reproduced(env, plan):
            raise ValueError()
        if rehearsal:
            db.execute(
                "UPDATE incident_private SET fixture=? WHERE incident=?",
                (json.dumps(env), id),
            )
            lab.save(db, r, stamp, "symptoms")
    except pve.Denied as exc:
        quarantine(db, r, stamp, str(exc))
        return r
    except (ValueError, KeyError, TypeError, TimeoutError):
        archive(db, r, stamp, "ERROR")
        return r
    ticket = fixture.ticket(env)
    if rehearsal:
        ticket["environment"] = "Proxmox rehearsal · simulated QEMU guest"
    else:
        db.execute("INSERT INTO incident_private VALUES(?,?)", (id, json.dumps(env)))
    r["ticket"] = json.dumps(dict(**ticket, engineer=user["name"]))
    r["number"] = identifier(db, "INC")
    stage("READY")
    persist(db, r)
    return r


def verdicts(db, id):
    rows = db.execute(
        """SELECT s.*,v.result,
                     CASE WHEN i.closed IS NOT NULL AND i.review IS NOT NULL THEN c.card END AS released
              FROM incident_reports s JOIN incidents i ON i.id=s.incident
              LEFT JOIN incident_scores c ON c.incident=s.incident AND c.revision=s.revision
              LEFT JOIN incident_verdicts v ON v.incident=s.incident AND v.revision=s.revision
              WHERE s.incident=? ORDER BY s.revision""",
        (id,),
    )
    attempts = []
    for x in rows:
        report, diagnosis = split_report(x["report"])
        attempts.append(
            dict(
                revision=x["revision"],
                submitted=x["submitted"],
                elapsed=x["elapsed"],
                hints=x["hints"],
                report=report,
                diagnosis=diagnosis,
                assessment=json.loads(x["released"]) if x["released"] else None,
                result=json.loads(x["result"]) if x["result"] else None,
            )
        )
    return attempts


def split_report(raw):
    report = json.loads(raw)
    diagnosis = report.pop("diagnosis", None)
    return report, diagnosis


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
    assessment.assess(db, r, revision, result, env)
    r["outcome"] = result["outcome"]
    event(db, r, stamp, result["reason"], result["outcome"])
    if result["outcome"] == "RESOLVED":
        archive(db, r, stamp, "REVIEWED", env)


def act(db, r, stamp, data):
    if r["mode"] != lab.MODE:
        return apply_action(db, r, stamp, data)
    if r["state"] == "RECOVERY_REQUIRED":
        raise HTTPException(409, "Administrator recovery required.")
    if data.action == "cancel":
        archive(db, r, stamp, "CANCELLED")
        return
    if r["state"] == "PAUSED_OFFLINE":
        raise HTTPException(409, "Wait for the rehearsal to reconnect.")
    # All mock device state lives in this transaction. Roll back the learner change
    # before retaining the reservation if the post-operation check fails.
    db.execute("SAVEPOINT checked_action")
    try:
        lab.verify(db, r, stamp)
        apply_action(db, r, stamp, data)
        if not r["closed"] and r["state"] != "RECOVERY_REQUIRED":
            lab.save(db, r, stamp, data.action)
    except pve.Denied as exc:
        db.execute("ROLLBACK TO checked_action")
        r.update(owned(db, r["uid"], r["id"]))
        quarantine(db, r, stamp, str(exc))
    db.execute("RELEASE checked_action")


def apply_action(db, r, stamp, data):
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
        report, _ = split_report(r["report"])
        if len(report) != 12 or not all(value.strip() for value in report.values()):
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
        assessment.record(db, r, "hint")
    elif action == "probe" and data.target in (
        fixture.ALL_PROBES if env.get("rotation") else fixture.PROBES
    ):
        event(db, r, stamp, fixture.probe(env, data.target))
        assessment.probe(db, r, env, data.target)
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
        live = env["running"]
        assessment.record(
            db,
            r,
            action,
            data.target,
            unsafe=live["access"] != "private"
            or (
                live["monitor"] != "transaction"
                and (not env.get("rotation") or data.target == "monitor")
            ),
        )
    else:
        raise HTTPException(409, "Select an available action.")
    if not r["closed"]:
        persist(db, r)
