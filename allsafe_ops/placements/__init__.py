"""Independent work samples with resumable, owner-scoped drafts and immutable results."""

import json
import re
import secrets
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import Field

from .. import evidence
from ..db import audit, connect, now, transaction
from ..security import Input, authenticate
from ..skills import SKILLS
from .checks import build
from .lessons import MODULES, VERSION

router = APIRouter(prefix="/api/placements")
Learner = Annotated[dict, Depends(authenticate)]


class Start(Input):
    mode: Literal["independent", "guided"] = "independent"


class Work(Input):
    work: str = Field(default="", max_length=1000)
    finding: str = Field(default="", max_length=100)
    verification: str = Field(default="", max_length=100)
    rollback: str = Field(default="", max_length=100)
    handover: str = Field(default="", max_length=700)


class Edit(Input):
    revision: int = Field(strict=True, ge=0)
    draft: Work


def policy_for(db, row):
    data = db.execute(
        "SELECT definition FROM assessment_policy WHERE version=?", (row["policy"],)
    ).fetchone()
    return evidence.Policy(**json.loads(data[0]))


def latest_pass(db, uid, slug, start, policy):
    """Time spent leaving an already issued exercise open cannot satisfy the delay."""
    at = datetime.fromisoformat(start)
    first = (at - timedelta(days=policy.freshness_days)).isoformat()
    skill = MODULES[slug].skill
    prior = db.execute(
        """SELECT id,family,finished,level FROM placements
           WHERE uid=? AND module=? AND skill=? AND skill_version=? AND version=?
           AND finished>? AND hints=0 AND state IN ('failed','passed')
           ORDER BY id DESC LIMIT 1""",
        (uid, slug, skill, SKILLS[skill].version, VERSION, first),
    ).fetchone()
    return prior if prior and prior["level"] >= 3 else None


def retest_date(prior, policy):
    if prior:
        return (
            datetime.fromisoformat(prior["finished"])
            + timedelta(days=policy.retrieval_days)
        ).isoformat()


def eligible_prior(db, uid, slug, start, policy):
    prior = latest_pass(db, uid, slug, start, policy)
    return prior if prior and start >= retest_date(prior, policy) else None


def owned(db, uid, public_id):
    row = db.execute(
        "SELECT * FROM placements WHERE uid=? AND public_id=?", (uid, public_id)
    ).fetchone()
    if not row:
        raise HTTPException(404, "Placement not found.")
    return row


def current(row):
    module = MODULES.get(row["module"])
    if (
        not module
        or row["version"] != VERSION
        or row["skill"] != module.skill
        or row["skill_version"] != SKILLS[module.skill].version
    ):
        raise HTTPException(
            409, "This placement changed. Start a new variant from the catalog."
        )
    return build(row["module"], row["family"], row["seed"])


def summary(row):
    return {
        "id": row["public_id"],
        "module": row["module"],
        "state": row["state"],
        "started": row["started"],
        "finished": row["finished"],
        "level": row["level"],
        "hints": row["hints"],
        "score": json.loads(row["result"])["score"] if row["result"] else None,
    }


def present(db, row):
    base = {
        **summary(row),
        "revision": row["revision"],
        "policy": asdict(policy_for(db, row)),
    }
    if row["state"] != "active":
        return {**base, "result": json.loads(row["result"])}
    case = current(row)
    return {
        **base,
        "task": case.public(),
        "draft": json.loads(row["draft"]),
        "help": case.hints[: row["hints"]],
    }


def _same(actual, expected):
    return bool(expected) and " ".join(actual.split()).casefold() == expected.casefold()


def check_work(case, work):
    try:
        return case.run(work)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


def grade(case, draft, policy):
    probe = check_work(case, draft.work)
    checks = probe.checks
    diagnosis = _same(draft.finding, case.finding)
    verified = _same(draft.verification, probe.measurement)
    rollback = _same(draft.rollback, case.fallback)
    named = bool(
        re.search(
            r"(?<![\w-])" + re.escape(case.asset) + r"(?![\w-])", draft.handover, re.I
        )
    )
    measured = bool(
        probe.measurement
        and re.search(
            r"(?<![\w-])" + re.escape(probe.measurement) + r"(?!\w)", draft.handover
        )
    )
    marks = {
        "execution": round(100 * sum(checks.values()) / len(checks)),
        "troubleshooting": 100 * diagnosis,
        "knowledge": 100 * verified,
        "documentation": 40 * named
        + 40 * measured
        + 20 * (case.fallback.casefold() in draft.handover.casefold()),
        "safety": 100 * int(probe.safe and rollback),
    }
    gates = {
        **checks,
        "Change stays inside the safety policy": probe.safe,
        "Original fault identified": diagnosis,
        "Reported measurement matches the output": verified,
        "Rollback reference matches the evidence": rollback,
        "Handover names the asset and includes the measurement": named and measured,
    }
    score = policy.score(marks)
    return {
        "score": score,
        "marks": marks,
        "checks": gates,
        "passed": all(gates.values()) and score >= policy.threshold,
        "observation": probe.output,
        "reported": probe.measurement,
    }


@router.get("")
def catalog(user: Learner):
    with closing(connect()) as db:
        db.execute("BEGIN")
        result = []
        stamp = now()
        for slug, module in MODULES.items():
            row = db.execute(
                "SELECT * FROM placements WHERE uid=? AND module=? ORDER BY id DESC LIMIT 1",
                (user["id"], slug),
            ).fetchone()
            prior = latest_pass(db, user["id"], slug, stamp, evidence.POLICY)
            if (
                row
                and row["state"] == "active"
                and (
                    row["version"] != VERSION
                    or row["skill_version"] != SKILLS[module.skill].version
                )
            ):
                row = None
            result.append(
                {
                    "slug": slug,
                    **asdict(module),
                    "latest": summary(row) if row else None,
                    "retest": retest_date(prior, evidence.POLICY),
                }
            )
        return {"modules": result, "policy": asdict(evidence.POLICY)}


@router.get("/history")
def history(
    user: Learner,
    module: str,
    before: Annotated[str | None, Query(max_length=40)] = None,
):
    if module not in MODULES:
        raise HTTPException(404, "Unknown placement.")
    with closing(connect()) as db:
        limit = owned(db, user["id"], before)["id"] if before else 2**63 - 1
        rows = db.execute(
            "SELECT * FROM placements WHERE uid=? AND module=? AND id<? ORDER BY id DESC LIMIT 11",
            (user["id"], module, limit),
        ).fetchall()
        return {
            "items": [summary(r) for r in rows[:10]],
            "cursor": rows[9]["public_id"] if len(rows) > 10 else None,
        }


@router.post("/{slug}/start")
def start(slug: str, data: Start, user: Learner):
    if slug not in MODULES:
        raise HTTPException(404, "Unknown placement.")
    uid, skill = user["id"], MODULES[slug].skill
    with transaction() as db:
        last = db.execute(
            "SELECT * FROM placements WHERE uid=? AND module=? ORDER BY id DESC LIMIT 1",
            (uid, slug),
        ).fetchone()
        stamp = now()
        if last and last["state"] == "active":
            if (
                last["version"] == VERSION
                and last["skill_version"] == SKILLS[skill].version
            ):
                return present(db, last)
            db.execute(
                """UPDATE placements SET state='surrendered',revision=revision+1,draft='{}',
                        finished=?,result=? WHERE id=?""",
                (
                    stamp,
                    json.dumps({"score": 0, "explanation": "Contract retired."}),
                    last["id"],
                ),
            )
        evidence.ensure_policy(db)
        prior = eligible_prior(db, uid, slug, stamp, evidence.POLICY)
        previous = prior or last
        family = 1 - previous["family"] if previous else secrets.randbelow(2)
        public_id = secrets.token_hex(16)
        db.execute(
            """INSERT INTO placements(public_id,uid,module,skill,skill_version,version,
                   policy,seed,family,started,hints) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (
                public_id,
                uid,
                slug,
                skill,
                SKILLS[skill].version,
                VERSION,
                evidence.POLICY.version,
                secrets.token_hex(16),
                family,
                stamp,
                int(data.mode == "guided"),
            ),
        )
        audit(db, "placement.started", uid, detail=public_id)
        return present(db, owned(db, uid, public_id))


@router.get("/{public_id}")
def detail(public_id: str, user: Learner):
    with closing(connect()) as db:
        return present(db, owned(db, user["id"], public_id))


@router.post("/{public_id}/{action}")
def edit(
    public_id: str,
    action: Literal["save", "hint", "preview", "submit", "surrender"],
    data: Edit,
    user: Learner,
):
    uid = user["id"]
    with transaction() as db:
        row = owned(db, uid, public_id)
        if row["state"] != "active" or row["revision"] != data.revision:
            raise HTTPException(409, "The attempt changed. Reload the saved version.")
        case = current(row)
        draft = data.draft
        if action in ("save", "hint", "preview"):
            output = (
                check_work(case, draft.work).output if action == "preview" else None
            )
            if action == "hint" and row["hints"] >= len(case.hints):
                raise HTTPException(409, "No further hints available.")
            db.execute(
                "UPDATE placements SET draft=?, revision=revision+1,hints=hints+? WHERE id=?",
                (draft.model_dump_json(), int(action == "hint"), row["id"]),
            )
        else:
            policy = policy_for(db, row)
            level, prior_id = 0, None
            state = "surrendered"
            result = {"score": 0, "checks": {}, "marks": {}, "passed": False}
            if action == "submit":
                if (
                    any(not field.strip() for field in draft.model_dump().values())
                    or len(draft.handover.split()) < 5
                ):
                    raise HTTPException(
                        422,
                        "Complete every field and provide a handover of at least five words.",
                    )
                result = grade(case, draft, policy)
                state = "passed" if result["passed"] else "failed"
                if result["passed"]:
                    level = 2 if row["hints"] else 3
                    prior = eligible_prior(
                        db, uid, row["module"], row["started"], policy
                    )
                    if level == 3 and prior and prior["family"] != row["family"]:
                        level, prior_id = 4, prior["id"]
            probe = case.run(case.reference)
            result.update(
                {
                    "task": case.public(),
                    "reference": case.reference,
                    "finding": case.finding,
                    "measurement": probe.measurement,
                    "fallback": case.fallback,
                    "explanation": case.explanation,
                    "expected": probe.output,
                }
            )
            db.execute(
                """UPDATE placements SET draft='{}',revision=revision+1,state=?,finished=?,
                        result=?,level=?,prior=? WHERE id=?""",
                (state, now(), json.dumps(result), level, prior_id, row["id"]),
            )
        if action != "save":
            audit(db, "placement." + action, uid, detail=public_id)
        payload = present(db, owned(db, uid, public_id))
        if action == "preview":
            payload["output"] = output
        return payload


@router.get("/{public_id}/handover")
def handover(public_id: str, user: Learner):
    with closing(connect()) as db:
        row = owned(db, user["id"], public_id)
    if row["state"] != "passed":
        raise HTTPException(409, "Complete the practical checks before exporting.")
    result = json.loads(row["result"])
    module = MODULES[row["module"]]
    # Generate the receipt from trusted synthetic facts. Never export free text.
    checks = "\n".join(
        f"- {name}" for name, passed in result["checks"].items() if passed
    )
    text = f"""# {module.title}

## Training handover

Asset · {result["task"]["asset"]}

{result["task"]["brief"]}

Completed {row["finished"]} · Level {row["level"]} · {row["hints"]} hints.
The assessment used isolated data. No live environment was changed.

## Finding and verification

{result["finding"]} · {result["explanation"]}

```
{result["observation"]}
```

{result["task"]["verification"]} **{result["reported"]}**

## Verified acceptance checks

{checks}

## Recovery and next owner

Rollback reference · {result["fallback"]}
Keep the original available. Ask the service owner to review the evidence before any real change.
This handover covers the training sample only. It does not authorize a live cutover.
"""
    return Response(
        text,
        media_type="text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="{row["module"]}-handover.md"'
        },
    )
