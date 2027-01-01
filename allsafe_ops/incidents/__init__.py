"""Owner-only, mock-only incident API. Only the public projection crosses the API."""

import json
import os
import secrets
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import Field, model_validator

from ..db import localday, now, transaction
from ..security import Input, authenticate, admin
from . import catalog, assessment, coaching, engine, fixture, inference, lab, pve

router = APIRouter(prefix="/api/incidents")
User = Annotated[dict, Depends(authenticate)]
Match = Annotated[str, Header(alias="If-Match", max_length=24)]
Key = Annotated[str, Header(alias="Idempotency-Key", pattern=r"^[A-Za-z0-9_-]{12,80}$")]


class Start(Input):
    mode: Literal["mock", "pve_mock"] = "mock"
    difficulty: Literal["random", "beginner", "intermediate", "advanced"] = "random"
    categories: list[
        Literal["application", "web", "rotation", "systems", "delivery", "data"]
    ] = Field(default_factory=list, max_length=2)
    minutes: int | None = Field(None, strict=True, ge=5, le=120)
    use_ai: bool = Field(False, strict=True)


Note = Annotated[str, Field(max_length=1400)]


class Report(Input):
    summary: Note = ""
    impact: Note = ""
    timeline: Note = ""
    observations: Note = ""
    hypotheses: Note = ""
    evidence: Note = ""
    cause: Note = ""
    resolution: Note = ""
    verification: Note = ""
    recovery: Note = ""
    prevention: Note = ""
    lessons: Note = ""


class Draft(Report):
    diagnosis: assessment.Diagnosis | None = None


class Action(Input):
    action: Literal[
        "accept",
        "pause",
        "resume",
        "probe",
        "change",
        "restart",
        "hint",
        "surrender",
        "submit",
        "retry",
        "finish",
        "reassess",
        "cancel",
    ]
    target: str = Field("", max_length=20)
    value: str = Field("", max_length=20)
    persist: bool = Field(True, strict=True)

    @model_validator(mode="after")
    def check_action(self):
        if self.action == "change":
            if self.value not in fixture.ALL_CONTROLS.get(self.target, ()):
                raise ValueError("Unsupported setting")
        elif self.action == "probe":
            if self.target not in fixture.ALL_PROBES or self.value or not self.persist:
                raise ValueError("Unsupported observation")
        elif self.target or self.value or not self.persist:
            raise ValueError("Unexpected parameters")
        return self


class Ticket(Input):
    title: str
    client: str
    service: str
    environment: str
    severity: str
    priority: str
    symptoms: str
    observation: str
    impact: str
    monitoring: str
    expected: str
    engineer: str


class Summary(Input):
    mode: Literal["mock", "pve_mock"]
    id: str
    number: str | None
    created: str
    state: str
    revision: int
    difficulty: str
    minutes: int | None
    hints: int
    elapsed: int
    closed: str | None
    outcome: str | None
    ticket: Ticket | None


class Transition(Input):
    revision: int
    at: str
    elapsed: int
    state: str
    event: str


class Result(Input):
    outcome: str
    reason: str
    checks: dict[str, bool]
    restoration: int


class Attempt(Input):
    revision: int
    submitted: str
    elapsed: int
    hints: int
    report: Report
    result: Result | None
    diagnosis: assessment.Diagnosis | None
    assessment: assessment.Scorecard | None


class Review(Input):
    cause: str
    resolution: str
    reference: list[str]
    followup: str


class LabAction(Input):
    operation: str
    result: str
    at: str


class Lease(Input):
    state: str
    expires: str
    actions: list[LabAction]


class Assistant(Input):
    provider: Literal["mock", "ollama"]
    remaining: int
    limit: int


class Detail(Summary):
    assistant: Assistant | None
    scenario_source: str | None
    coaching: coaching.Guidance | None
    weights: dict[str, int] | None
    target_minutes: int | None
    diagnosis: assessment.Diagnosis | None
    offline_draft: bool
    lab: Lease | None
    report: Report
    history: list[Transition]
    attempts: list[Attempt]
    review: Review | None
    help: list[str]
    probes: dict[str, str]
    controls: dict[str, list[str]]
    can_retry: bool


def summary(r, stamp):
    fields = {k: r[k] for k in Summary.model_fields}
    fields["ticket"] = json.loads(r["ticket"]) if r["ticket"] else None
    fields["elapsed"] = engine.elapsed(r, stamp)
    return Summary(**fields)


def show(db, r, stamp, response):
    response.headers["ETag"] = f'"{r["revision"]}"'
    active = r["state"] == "IN_PROGRESS"
    attempts = engine.verdicts(db, r["id"])
    retry = (
        r["state"] in ("PARTIALLY_RESOLVED", "FAILED")
        and len(attempts) < 3
        and attempts[-1]["result"]["reason"] != "New operational risk"
    )
    policy = assessment.policy_for(db, r["id"])
    report, diagnosis = engine.split_report(r["report"])
    hints, source = coaching.hints(db, r)
    rotation = bool(
        set(json.loads(r["request_body"]).get("categories", []))
        & set(catalog.ROTATIONS)
    )
    return Detail(
        assistant=inference.usage(db, r["uid"], stamp)
        if r["closed"] and r["review"]
        else None,
        scenario_source=source,
        coaching=coaching.guidance(db, r, attempts),
        target_minutes=policy["target"] if policy else None,
        weights=dict(zip(assessment.DEFAULTS, policy["weights"], strict=True))
        if policy
        else None,
        diagnosis=diagnosis,
        **summary(r, stamp).model_dump(),
        offline_draft=r["state"] == "PAUSED_OFFLINE"
        and lab.current(db)["previous"] == "IN_PROGRESS",
        lab=lab.history(db, r["id"]) if r["mode"] == lab.MODE else None,
        report=report,
        attempts=attempts,
        can_retry=retry,
        review=json.loads(r["review"]) if r["review"] else None,
        history=[
            dict(row)
            for row in db.execute(
                """SELECT revision,at,elapsed,state,event
            FROM incident_events WHERE incident=? ORDER BY revision""",
                (r["id"],),
            )
        ],
        help=hints,
        probes=(fixture.ALL_PROBES if rotation else fixture.PROBES) if active else {},
        controls=(fixture.ALL_CONTROLS if rotation else fixture.CONTROLS)
        if active
        else {},
    )


def capacity(db, uid, stamp):
    stopped = bool(db.execute("SELECT killed FROM settings").fetchone()[0])
    try:
        maximum = max(0, min(int(os.getenv("ALLSAFE_OPS_MOCK_DAILY", "12")), 100))
    except ValueError:
        maximum = 0
    used = db.execute(
        "SELECT COUNT(*) FROM incidents WHERE uid=? AND day=?",
        (uid, str(localday(datetime.fromisoformat(stamp)))),
    ).fetchone()[0]
    return dict(stopped=stopped, limit=maximum, remaining=max(0, maximum - used))


@router.get("/options")
def options(user: User):
    with transaction() as db:
        return dict(
            mode="mock",
            rehearsal=pve.enabled(),
            assistant=inference.usage(db, user["id"], now()),
            categories={k: v.category for k, v in fixture.TEMPLATES.items()},
            **capacity(db, user["id"], now()),
        )


@router.get("")
def queue(user: User, before: str | None = None):
    uid = user["id"]
    with transaction() as db:
        stamp = now()
        engine.reconcile(db, uid, stamp)
        if before:
            engine.owned(db, uid, before)
        rows = db.execute(
            """SELECT * FROM incidents WHERE uid=? AND
            (? IS NULL OR rowid<(SELECT rowid FROM incidents WHERE id=? AND uid=?))
            ORDER BY rowid DESC LIMIT 11""",
            (uid, before, before, uid),
        ).fetchall()
        stats = db.execute(
            """SELECT count(*) total, count(*) FILTER(WHERE outcome='RESOLVED') resolved,
            count(*) FILTER(WHERE outcome='RESOLVED' AND hints=0) unassisted,
            count(*) FILTER(WHERE closed IS NULL) active FROM incidents WHERE uid=?""",
            (uid,),
        ).fetchone()
        independent = db.execute(
            "SELECT count(*) FROM reviewed_practice WHERE uid=? AND independent=1",
            (uid,),
        ).fetchone()[0]
        return dict(
            independent=independent,
            items=[summary(row, stamp) for row in rows[:10]],
            cursor=rows[9]["id"] if len(rows) > 10 else None,
            **dict(stats),
        )


def admission(db, stamp, data, uid, key, body, response):
    engine.reconcile(db, uid, stamp)
    previous = db.execute(
        "SELECT * FROM incidents WHERE uid=? AND request_key=?", (uid, key)
    ).fetchone()
    if previous:
        if previous["request_body"] != body:
            raise HTTPException(409, "Start request already used with other options.")
        return show(db, previous, stamp, response)
    limits = capacity(db, uid, stamp)
    if limits["stopped"]:
        raise HTTPException(503, "Emergency stop is active.")
    if db.execute(
        "SELECT 1 FROM incidents WHERE uid=? AND closed IS NULL", (uid,)
    ).fetchone():
        raise HTTPException(409, "Resume or close your open incident first.")
    if not limits["remaining"]:
        raise HTTPException(429, "Daily mock limit reached.")
    rotation = set(data.categories) & set(catalog.ROTATIONS)
    if rotation and len(data.categories) != 1:
        raise HTTPException(422, "Choose one rotation.")
    eligible = [
        k
        for k, v in fixture.TEMPLATES.items()
        if data.difficulty in ("random", k)
        and (
            not data.categories
            or v.category in data.categories
            or (rotation and catalog.eligible(k, data.categories[0]))
        )
    ]
    if not eligible:
        raise HTTPException(422, "No mock matches this combination.")
    if data.mode == lab.MODE:
        engine.sweep(db, stamp)
        lab.admit(db)
    return eligible


@router.post("")
def start(data: Start, user: User, key: Key, response: Response) -> Detail:
    uid = user["id"]
    # Preserve the canonical request body of older start keys.
    body = data.model_dump_json(exclude=set() if data.use_ai else {"use_ai"})
    with transaction() as db:
        stamp = now()
        eligible = admission(db, stamp, data, uid, key, body, response)
        if isinstance(eligible, Detail):
            return eligible
        if not data.use_ai:
            if inference.previous(db, uid, "scenario", key):
                raise HTTPException(409, "This request key has different options.")
            r = engine.prepare(
                db, user, stamp, data, key, body, secrets.choice(eligible)
            )
            return show(db, r, stamp, response)
        proposal = coaching.scenario(db, uid, eligible, data.categories == ["rotation"])
        job = inference.reserve(db, uid, key, body, stamp, proposal)
    # No database write lock or simulated guest lease during inference.
    inference.run(job)
    with transaction() as db:
        stamp = now()
        eligible = admission(db, stamp, data, uid, key, body, response)
        if isinstance(eligible, Detail):
            return eligible
        row = inference.previous(db, uid, "scenario", key)
        if row and row["decision"] == "stopped":
            raise HTTPException(
                409, "Start cancelled by emergency stop. Start a new request."
            )
        choice = coaching.selected(row, proposal)
        difficulty = choice["level"] if choice else secrets.choice(eligible)
        seed = coaching.seed_for(choice) if choice else None
        focus = choice.get("focus") if choice else None
        r = engine.prepare(db, user, stamp, data, key, body, difficulty, seed, focus)
        return show(db, r, stamp, response)


@router.post("/{id}/coach")
def coach(
    id: str, user: User, match: Match, data: Input | None = None
) -> coaching.Guidance:
    uid = user["id"]
    with transaction() as db:
        r = engine.owned(db, uid, id)
        if match != f'"{r["revision"]}"':
            raise HTTPException(412, "Reload this incident before requesting coaching.")
        attempts = engine.verdicts(db, id)
        guidance = coaching.guidance(db, r, attempts)
        if not guidance:
            raise HTTPException(409, "Coaching requires a released assessment.")
        if guidance.requested:
            return guidance
        proposal = coaching.review_plan(db, r, attempts[-1])
        job = inference.reserve(db, uid, id, match, now(), proposal)
    inference.run(job)
    with transaction() as db:
        return coaching.guidance(db, r, attempts)


@router.get("/{id}")
def detail(id: str, user: User, response: Response) -> Detail:
    with transaction() as db:
        stamp = now()
        engine.reconcile(db, user["id"], stamp)
        return show(db, engine.owned(db, user["id"], id), stamp, response)


def update(id, data, user, match, response):
    with transaction() as db:
        stamp = now()
        uid = user["id"]
        r = engine.owned(db, uid, id)
        if match != f'"{r["revision"]}"':
            raise HTTPException(412, "This ticket changed. Reload the saved version.")
        if r["closed"]:
            raise HTTPException(409, "This incident is archived.")
        engine.reconcile(db, uid, stamp)
        r = engine.owned(db, uid, id)
        if match != f'"{r["revision"]}"':
            return show(db, r, stamp, response)
        if not r["closed"]:
            if r["revision"] >= 400 and (
                isinstance(data, Report)
                or data.action not in ("submit", "finish", "surrender", "cancel")
            ):
                raise HTTPException(
                    409, "Practice limit reached. Submit, surrender or cancel."
                )
            if isinstance(data, Report):
                offline_draft = (
                    r["state"] == "PAUSED_OFFLINE"
                    and lab.current(db)["previous"] == "IN_PROGRESS"
                )
                if r["state"] != "IN_PROGRESS" and not offline_draft:
                    raise HTTPException(409, "The report is locked.")
                previous = json.loads(r["report"])
                r["report"] = data.model_dump_json(exclude_none=True)
                engine.event(db, r, stamp, "Report draft saved")
                if (
                    data.diagnosis
                    and data.diagnosis.test
                    and data.hypotheses.strip()
                    and (
                        previous.get("hypotheses") != data.hypotheses
                        or previous.get("diagnosis", {}).get("test")
                        != data.diagnosis.test
                    )
                ):
                    assessment.record(db, r, "hypothesis", data.diagnosis.test)
                engine.persist(db, r)
            else:
                engine.act(db, r, stamp, data)
        return show(db, r, stamp, response)


@router.put("/{id}/report")
def save(id: str, data: Draft, user: User, match: Match, response: Response) -> Detail:
    return update(id, data, user, match, response)


@router.post("/{id}/actions")
def action(
    id: str, data: Action, user: User, match: Match, response: Response
) -> Detail:
    return update(id, data, user, match, response)


def stop_all(db):
    db.execute(
        "UPDATE incident_inference SET decision='stopped' WHERE decision='pending'"
    )
    for row in db.execute("SELECT * FROM incidents WHERE closed IS NULL").fetchall():
        if row["state"] != "RECOVERY_REQUIRED":
            engine.archive(db, dict(row), now(), "CANCELLED")


lab_router = APIRouter(prefix="/api")


class Control(Input):
    action: Literal["disconnect", "reconnect", "recover"]
    generation: int = Field(strict=True, ge=0)
    revision: int = Field(strict=True, ge=0)


def lab_status(db, user):
    result = lab.health(db)
    target = lab.device(db)
    if target and user["role"] == "Administrator":
        lease = lab.current(db)
        result["operator"] = dict(
            online=bool(target["online"]),
            revision=target["revision"],
            generation=lease["generation"] if lease else 0,
            state=lease["state"] if lease else "FREE",
            power=target["power"],
        )
    return result


@lab_router.get("/lab/health")
def health(user: User):
    with transaction() as db:
        engine.sweep(db, now())
        return lab_status(db, user)


@lab_router.post("/admin/lab/actions")
def control(data: Control, user: Annotated[dict, Depends(admin)]):
    from ..db import audit

    with transaction() as db:
        stamp = now()
        info = lab_status(db, user)
        if not info["enabled"] or info["health"] == "stopped":
            raise HTTPException(503, "Rehearsal controls are disabled.")
        op = info["operator"]
        if (data.generation, data.revision) != (op["generation"], op["revision"]):
            raise HTTPException(412, "The reservation changed. Refresh lab health.")
        if data.action == "recover":
            if not op["online"] or op["state"] != "RECOVERY_REQUIRED":
                raise HTTPException(
                    409, "Only an online, held reservation can be reconciled."
                )
            lease = lab.current(db)
            r = dict(
                db.execute(
                    "SELECT * FROM incidents WHERE id=?", (lease["incident"],)
                ).fetchone()
            )
            r["outcome"] = r["outcome"] or "ERROR"
            engine.finish(db, r, stamp)
        else:
            online = data.action == "reconnect"
            if op["online"] == online:
                raise HTTPException(409, "The rehearsal is already in that state.")
            db.execute("UPDATE lab_device SET online=? WHERE slot=1", (online,))
            engine.sweep(db, stamp)
        db.execute("UPDATE lab_device SET revision=revision+1 WHERE slot=1")
        audit(db, "lab." + data.action, user["id"], detail="Rehearsal")
        return lab_status(db, user)


def maintain_lab():
    if pve.enabled():
        with transaction() as db:
            engine.sweep(db, now())
