"""Private client workbooks and allowlisted Markdown previews. No publishing."""

import json
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field, StrictBool, StrictInt

from .briefs import BRIEFS, Brief
from .db import audit, now, transaction
from .evidence import DIMENSIONS, POLICY, Policy, ensure_policy
from .incidents import catalog as rotation, engine, fixture, observer
from .security import Input, authenticate
from .skills import SKILLS

router = APIRouter(prefix="/api/portfolio")
Owner = Annotated[dict, Depends(authenticate)]
Note = Annotated[str, Field(max_length=1600)]
Mark = Annotated[StrictInt, Field(ge=0, le=100)]
ENVIRONMENTS = {
    "model": "Offline design rehearsal",
    "fixture": "Synthetic local fixture",
    "guest": "Disposable training guest",
}
RUBRIC = {
    "execution": "List the implementation steps and actual results for all three tests.",
    "troubleshooting": "Record the failure, a competing explanation, the decisive test and a successful retest.",
    "knowledge": "Explain your design and one trade-off against an alternative.",
    "documentation": "Record the client walkthrough, support boundary, next owner and open risks.",
    "safety": "Explain isolation, approval, rollback trigger, recovery steps and cleanup evidence.",
}


class Workbook(Input):
    environment: Literal["model", "fixture", "guest"] = "model"
    hours: Annotated[StrictInt, Field(ge=0, le=500)] = 0
    scope: Note = ""
    execution: Note = ""
    troubleshooting: Note = ""
    knowledge: Note = ""
    documentation: Note = ""
    safety: Note = ""
    checks: tuple[StrictBool, StrictBool, StrictBool] = (False, False, False)
    marks: dict[str, Mark] = Field(default_factory=dict)
    safe: StrictBool = False
    handover: StrictBool = False
    privacy: StrictBool = False


class Submission(Input):
    version: StrictInt
    workbook: Workbook
    complete: StrictBool = False


class Listing(BaseModel):
    key: str
    title: str
    client: str
    goal: str
    skills: list[str]
    hours: tuple[int, int]
    state: str


class Project(BaseModel):
    brief: Brief
    skills: list[str]
    revision: int
    updated: str | None
    completed: str | None
    workbook: Workbook
    rubric: dict[str, str]
    weights: dict[str, int]
    threshold: int
    environments: dict[str, str]
    score: float | None
    missing: list[str]


class Preview(BaseModel):
    filename: str
    markdown: str


def catalog(db, uid):
    work = {
        (r["project"], r["version"]): r["completed"]
        for r in db.execute(
            "SELECT project,version,completed FROM portfolio_work WHERE uid=?", (uid,)
        )
    }
    result = []
    for key, brief in BRIEFS.items():
        ref = key, brief.version
        state = "New" if ref not in work else "Completed" if work[ref] else "Draft"
        result.append(
            Listing(
                key=key,
                title=brief.title,
                client=brief.client,
                goal=brief.goal,
                skills=[SKILLS[s].title for s in brief.skills],
                hours=brief.hours,
                state=state,
            )
        )
    return result


def policy_for(db, uid, key, version):
    row = db.execute(
        """SELECT p.definition FROM portfolio_work w JOIN assessment_policy p ON p.version=w.policy
        WHERE w.uid=? AND w.project=? AND w.version=?""",
        (uid, key, version),
    ).fetchone()
    return Policy(**json.loads(row[0])) if row else POLICY


def evaluate(brief, w, policy):
    if not w.marks.keys() <= RUBRIC.keys():
        raise HTTPException(422, "Unknown rubric dimension.")
    if brief is BRIEFS["proxmox"] and w.environment != "model":
        raise HTTPException(422, "Use the offline model for Proxmox.")
    score = policy.score(w.marks) if len(w.marks) == len(RUBRIC) else None
    notes = {getattr(w, k).strip().casefold() for k in ("scope", *DIMENSIONS)}
    requirements = [
        (w.hours > 0, "Record the actual time."),
        (
            len(notes) == 6 and all(notes),
            "Supply a distinct scope and evidence for all five dimensions.",
        ),
        (all(w.checks), "Complete all three acceptance tests."),
        (
            score is not None
            and score >= policy.threshold
            and min(w.marks.values()) > 0,
            "Rate all five dimensions above zero and meet the weighted threshold.",
        ),
        (
            w.safe and w.marks.get("safety") == 100,
            "Resolve safety concerns and confirm full safety credit.",
        ),
        (w.handover, "Review documentation and rehearse the handover."),
        (w.privacy, "Check the work for private data."),
    ]
    return score, [msg for passed, msg in requirements if not passed]


def project(db, uid, key):
    brief = BRIEFS.get(key)
    if not brief:
        raise HTTPException(404, "Project not found.")
    row = db.execute(
        "SELECT * FROM portfolio_work WHERE uid=? AND project=? AND version=?",
        (uid, key, brief.version),
    ).fetchone()
    w = Workbook.model_validate_json(row["workbook"]) if row else Workbook()
    policy = policy_for(db, uid, key, brief.version)
    score, missing = evaluate(brief, w, policy)
    return Project(
        brief=brief,
        skills=[SKILLS[s].title for s in brief.skills],
        revision=row["revision"] if row else 0,
        updated=row and row["updated"],
        completed=row and row["completed"],
        workbook=w,
        rubric=RUBRIC,
        weights={k: getattr(policy, k) for k in DIMENSIONS},
        threshold=policy.threshold,
        environments={
            k: v for k, v in ENVIRONMENTS.items() if key != "proxmox" or k == "model"
        },
        score=score,
        missing=missing,
    )


@router.get("/projects")
def projects(user: Owner) -> list[Listing]:
    with transaction() as db:
        return catalog(db, user["id"])


@router.get("/projects/{key}")
def detail(key: str, user: Owner) -> Project:
    with transaction() as db:
        return project(db, user["id"], key)


@router.put("/projects/{key}")
def save(
    key: str,
    data: Submission,
    user: Owner,
    match: Annotated[str, Header(alias="If-Match", max_length=24)],
) -> Project:
    uid = user["id"]
    with transaction() as db:
        current = project(db, uid, key)
        if match != f'"{current.revision}"' or current.brief.version != data.version:
            raise HTTPException(
                412, "This workbook changed. Copy your notes and reload the project."
            )
        policy = policy_for(db, uid, key, data.version)
        _, missing = evaluate(current.brief, data.workbook, policy)
        if data.complete and missing:
            raise HTTPException(422, " ".join(missing))
        stamp = now()
        ensure_policy(db)
        db.execute(
            """INSERT INTO portfolio_work(uid,project,version,revision,updated,workbook,completed,policy)
            VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(uid,project,version) DO UPDATE SET
            revision=excluded.revision,updated=excluded.updated,workbook=excluded.workbook,
            completed=excluded.completed,policy=excluded.policy""",
            (
                uid,
                key,
                data.version,
                current.revision + 1,
                stamp,
                data.workbook.model_dump_json(),
                stamp if data.complete else None,
                policy.version,
            ),
        )
        audit(
            db,
            "portfolio.completed" if data.complete else "portfolio.saved",
            uid,
            detail=key,
        )
        return project(db, uid, key)


@router.get("/projects/{key}/preview")
def project_preview(key: str, user: Owner) -> Preview:
    with transaction() as db:
        p = project(db, user["id"], key)
        if not p.completed or p.missing:
            raise HTTPException(
                409, "Complete the workbook and review its privacy first."
            )
    b, w = p.brief, p.workbook
    checks = "\n".join(f"- [x] {check}" for check in b.checks)
    marks = "\n".join(
        f"- {k.title()} · {w.marks[k]}/100, weight {p.weights[k]}%" for k in DIMENSIONS
    )
    # Only reviewed catalog values, bounded numbers and explicit selections enter Markdown.
    return Preview(
        filename=f"allsafe-{key}.md",
        markdown=f"""# {b.title}

Self-reviewed training project · {ENVIRONMENTS[w.environment]} · {w.hours} hours
Fictional client · {b.client}

## Brief
{b.goal}
{b.constraint}

## Reference design
{b.design}

## Reproduction task
{b.build}

## Verification reported by the learner
{checks}

## Recovery exercise
{b.challenge}

## Handover requirement
{b.handover}

## Self-assessment · {p.score:g}/100
{marks}

## Limitations
This is a synthetic exercise. Allsafe Ops did not inspect an external system.
Private implementation notes and logs are omitted. Add independently reviewed evidence before publication.
""",
    )


# Public descriptions never copy ticket text, learner input, raw events or a reference repair.
CAUSE = {
    "beginner": "The application service was unavailable behind the proxy.",
    "intermediate": "The proxy target did not match the application listener.",
    "advanced": "The proxy and application disagreed on the listener and request path.",
}
CHANGES = {
    "service": "service state",
    "listen": "application listener",
    "upstream": "proxy target",
    "route": "application route",
    "forward": "forwarded path",
    "access": "access policy",
    "monitor": "monitoring",
    **{k: k.replace("_", " ") for k in rotation.PARTS},
}


@router.get("/incidents/{id}/preview")
def case_preview(id: str, user: Owner) -> Preview:
    with transaction() as db:
        r = engine.owned(db, user["id"], id)
        if not r["closed"] or not r["review"]:
            raise HTTPException(409, "Only released reports have a case study.")
        attempts = engine.verdicts(db, id)
        if not attempts or not attempts[-1]["result"]:
            raise HTTPException(409, "No validated submission is available.")
        attempt = attempts[-1]
        card = attempt["assessment"]
        result = attempt["result"]
        changes = []
        probes = []
        for row in db.execute(
            """SELECT kind,target FROM incident_observations WHERE incident=?
            AND revision<? ORDER BY revision""",
            (id, attempt["revision"]),
        ):
            kind, target = row
            if kind == "probe" and target in fixture.ALL_PROBES:
                probes.append(fixture.ALL_PROBES[target])
            if kind == "change" and target in CHANGES:
                changes.append(CHANGES[target])
    status = {
        "RESOLVED": "Resolved",
        "PARTIALLY_RESOLVED": "Partially resolved",
        "FAILED": "Failed",
    }[result["outcome"]]
    if r["outcome"] == "SURRENDERED":
        status = "Surrendered after assessment"
    support = bool(card and card["cause_supported"])
    diagnosis = (
        CAUSE[r["difficulty"]]
        if support
        else "The submitted evidence did not establish a verified cause."
    )
    if support:
        # Match only reviewed public language. Never interpolate the saved review or user text.
        cause = json.loads(r["review"]).get("cause")
        if set(json.loads(r["request_body"]).get("categories", [])) & set(
            rotation.ROTATIONS
        ):
            approved = {spec.cause: spec.title for spec in rotation.CASES.values()}
            approved.update(
                {spec.cause: CAUSE[level] for level, spec in fixture.TEMPLATES.items()}
            )
            diagnosis = approved.get(
                cause, "The observed fault was verified in the model."
            )
    grade = f"{int(card['score'])}/100" if card else "Restoration checks only"
    independence = (
        "Independent simulation"
        if card and card["independent"] and r["outcome"] == "RESOLVED"
        else "Practice only"
    )
    checks = "\n".join(
        f"- {k} · {'Pass' if result['checks'].get(k) is True else 'Fail'}"
        for k in sorted(observer.REQUIRED)
    )
    return Preview(
        filename="allsafe-case-study.md",
        markdown=f"""# Incident report · Transaction outage

Synthetic exercise · {status} · {grade} · {independence}

## Impact and observations
A team could not record new transactions through the application.

## Investigation timeline
{len(attempts)} submission(s) · {int(attempt["elapsed"])} active seconds · {int(attempt["hints"])} hint(s).
Recorded tests in first-use order · {", ".join(dict.fromkeys(probes)) or "No recorded probe evidence"}.

## Diagnosis
{diagnosis}

## Resolution work
Recorded change areas · {", ".join(dict.fromkeys(changes)) or "No recorded change evidence"}.

## Final validation
{checks}

## Recovery and prevention review
Keep the previous settings available. Check a fresh write, readback, access policy and restart before closing.
Review monitoring against the client transaction. Private report text and lab identifiers are omitted.
""",
    )
