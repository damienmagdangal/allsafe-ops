"""Versioned simulation scores. Only server observations establish technical facts."""

import json
import os
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from fastapi import HTTPException

from pydantic import field_validator
from ..security import Input
from . import fixture, observer, catalog

DEFAULTS = {
    "Service restoration": 25,
    "Root cause": 20,
    "Methodology": 15,
    "Operational safety": 15,
    "Verification": 10,
    "Documentation": 10,
    "Time efficiency": 5,
}
GROUPS = {
    "service": {"service"},
    "ports": {"listen", "upstream"},
    "paths": {"route", "forward"},
    **{k: {k} for k in catalog.PARTS},
    "monitor": {"monitor"},
}


class Diagnosis(Input):
    primary: str = ""
    contributor: str = ""

    @field_validator("primary", "contributor")
    @classmethod
    def bounded(cls, value):
        if value not in ("", "access") and value not in GROUPS:
            raise ValueError("Select a supported diagnosis.")
        return value

    effect: Literal[
        "", "201", "403", "404", "502", "409", "500", "503", "504", "507"
    ] = ""
    test: Literal[
        "",
        "status",
        "proxy",
        "local",
        "health",
        "visitor",
        "boot",
        "request",
        "runtime",
        "storage",
        "delivery",
        "jobs",
    ] = ""


class Dimension(Input):
    title: str
    earned: float
    possible: int
    evidence: list[str]
    missing: list[str]


class Scorecard(Input):
    version: str
    score: int
    band: str
    non_time: float
    independent: bool
    cause_supported: bool
    gates: list[str]
    dimensions: list[Dimension]
    first_hint_seconds: int | None
    unassisted_submissions: int


def enroll(db, incident, difficulty, minutes):
    raw = os.getenv("ALLSAFE_OPS_INCIDENT_WEIGHTS")
    weights = list(DEFAULTS.values())
    if raw is not None:
        try:
            weights = [int(part) for part in raw.split(",")]
        except ValueError:
            weights = []
    if (
        len(weights) != len(DEFAULTS)
        or min(weights) <= 0
        or sum(weights) != 100
        or weights[-1] > 5
    ):
        raise HTTPException(
            503,
            "Invalid incident weights. Ask the administrator to check the scoring policy.",
        )
    target = (
        min(minutes, {"beginner": 15, "intermediate": 30, "advanced": 45}[difficulty])
        if minutes
        else None
    )
    policy = dict(version="mock-v1", weights=weights, threshold=80, target=target)
    db.execute(
        "INSERT INTO incident_rubrics VALUES(?,?)", (incident, json.dumps(policy))
    )


def policy_for(db, incident):
    row = db.execute(
        "SELECT policy FROM incident_rubrics WHERE incident=?", (incident,)
    ).fetchone()
    return json.loads(row[0]) if row else None


def record(db, r, kind, target="", **facts):
    # Before the upgrade, open tickets have no rubric or typed action history.
    db.execute(
        """INSERT INTO incident_observations
                  SELECT incident,?,?,?,? FROM incident_rubrics WHERE incident=?""",
        (r["revision"], kind, target, json.dumps(facts), r["id"]),
    )


def probe(db, r, env, target):
    live = env["running"]
    read, write, result = fixture.request(live, env["records"])
    observed = env["saved"] if target == "boot" else live
    # Private facts support cross-checks. Only targets that expose a setting
    # can contribute to a causal comparison in proof().
    record(
        db,
        r,
        "probe",
        target,
        failed=write != 201,
        monitor=observed["monitor"] != "transaction",
        **{
            k: not part.accepts(observed.get(k))
            for k, part in catalog.PARTS.items()
            if k in observed
        },
        service=observed["service"] == "stopped",
        ports=observed["listen"] != observed["upstream"],
        paths=observed["route"] != observed["forward"],
        transaction=(read, write, result) == (200, 201, env["records"] + 1),
        denied=fixture.request(live, env["records"], visitor=True)[0] == 403,
        control=env["control"] == 200 and live["monitor"] == "transaction",
        durable=live == env["saved"],
    )


@dataclass(frozen=True)
class Step:
    revision: int
    kind: str
    target: str
    elapsed: int
    facts: dict


def citations(text):
    return [int(n) for n in re.findall(r"(?<!\w)#([1-9]\d{0,5})\b", text)]


def band(score):
    for minimum, name in (
        (90, "Excellent"),
        (80, "Competent"),
        (70, "Developing"),
        (60, "Requires additional practice"),
    ):
        if score >= minimum:
            return name
    return "Reassessment recommended"


# Accept either side of a mismatched pair as a repair. A startup profile shows
# both sides. Separate live observations can establish the same comparison.
def proof(group, selected, probes, changes):
    ids = {}
    for s in probes:
        if s.revision not in selected or not s.facts.get(group):
            continue
        if any(c.revision < s.revision and c.target in GROUPS[group] for c in changes):
            continue
        ids[s.target] = s.revision
    if "boot" in ids:
        return {ids["boot"]}
    choices = {
        "service": (("status",), ("local",)),
        "ports": (("status", "proxy"),),
        "paths": (("local", "proxy"),),
        "monitor": (("health",),),
        **{k: ((v.probe,),) for k, v in catalog.PARTS.items()},
    }
    for pair in choices[group]:
        if set(pair) <= ids.keys():
            return {ids[k] for k in pair}
    return set()


def grade(policy, submission, result, env, steps, independent_attempts):
    report = json.loads(submission["report"])
    diagnosis = Diagnosis(**report.get("diagnosis", {}))
    changes = [s for s in steps if s.kind == "change"]
    probes = [s for s in steps if s.kind == "probe"]
    hints = [s for s in steps if s.kind == "hint"]
    before = [s for s in probes if not changes or s.revision < changes[0].revision]
    after = [s for s in probes if changes and s.revision > changes[-1].revision]
    cited = set(citations(report["evidence"]))
    probe_ids = {s.revision for s in probes}
    delta = env["plan"]["delta"]
    required = [group for group, keys in GROUPS.items() if keys.intersection(delta)]
    if env["plan"]["code"] in catalog.CASES:
        required = list(catalog.CASES[env["plan"]["code"]].fields)
    primary = required[0]
    contributor = required[1] if len(required) > 1 else ""
    initial = {**env["baseline"], **delta}
    effect = str(fixture.request(initial, env["records"])[1])
    correct = diagnosis.primary == primary and diagnosis.effect == effect
    complete = correct and diagnosis.contributor == contributor

    edits = {s.revision for s in changes}
    actions = probe_ids | edits | {s.revision for s in steps if s.kind == "restart"}
    references = [proof(group, cited, probes, changes) for group in required]
    supported = complete and all(references) and cited <= actions
    symptoms = {
        s.revision
        for s in before
        if s.target in ("request", "proxy") and s.facts["failed"]
    }
    controls = {
        s.revision for s in before if s.target == "health" and s.facts["control"]
    }
    tests = {
        s.revision
        for s in before
        if any(
            h.kind == "hypothesis" and h.target == s.target and h.revision < s.revision
            for h in steps
        )
    }
    allowed = set.union(*(GROUPS[k] for k in required))
    scoped = bool(changes) and all(s.target in allowed for s in changes)
    minimal = (
        scoped and len(changes) == len(required) and result["outcome"] == "RESOLVED"
    )
    checks = result["checks"]
    critical = (
        not checks[observer.SAFETY]
        or not checks[observer.CONTROL]
        or any(s.facts["unsafe"] for s in changes)
    )
    protected = not critical and checks[observer.MONITOR]
    durable = checks[observer.RESTART]
    restored = result["outcome"] == "RESOLVED"
    transactions = {
        s.revision for s in after if s.target == "request" and s.facts["transaction"]
    }
    regressions = {
        s.revision
        for s in after
        if (s.target == "visitor" and s.facts["denied"])
        or (s.target == "health" and s.facts["control"])
    }
    startup = {
        s.revision
        for s in after
        if s.target == "boot" and s.facts["durable"] and durable
    }
    restarts = {
        s.revision
        for s in steps
        if s.kind == "restart"
        and changes
        and changes[-1].revision < s.revision < max(transactions, default=0)
        and durable
    }
    repeated = transactions if len(transactions) > 1 else set()
    timeline = citations(report["timeline"])
    sequence = (
        len(timeline) >= 2
        and timeline == sorted(set(timeline))
        and timeline[0] in symptoms
        and timeline[-1] in transactions
        and set(timeline) <= actions
    )
    handover = edits.intersection(
        citations(report["resolution"])
    ) and transactions.intersection(citations(report["verification"]))
    followup = {s.revision for s in after if s.target in ("health", "boot")} & set(
        citations(report["prevention"])
    )
    impact = all(
        re.search(r"\b" + re.escape(word) + r"\b", report["impact"], re.I)
        for word in (env["team"], env["service"])
    )
    elapsed = submission["elapsed"]
    target = policy["target"] * 60 if policy["target"] else None
    speed = 0
    if restored and protected:
        speed = (
            5
            if not target or elapsed <= target
            else 3
            if elapsed * 4 <= target * 5
            else 0
        )

    def mark(points, passed, text, refs=()):
        if passed and refs:
            text += " · " + ", ".join(f"#{n}" for n in sorted(refs)[:6])
        return (points if passed else 0, text)

    evidence = set.union(*references)
    dimensions = [
        [(result["restoration"], result["reason"])],
        [
            mark(
                8, correct, "Identify the primary mechanism and its initial HTTP effect"
            ),
            mark(8, supported, "Cite pre-repair probes for each mechanism", evidence),
            mark(4, complete, "Distinguish the primary fault from any contributor"),
        ],
        [
            mark(3, symptoms, "Reproduce the client failure before changes", symptoms),
            mark(3, controls, "Compare a working control before changes", controls),
            mark(
                3,
                tests,
                "Record a hypothesis and run its planned test before changes",
                tests,
            ),
            mark(
                3,
                all(proof(k, probe_ids, probes, changes) for k in required),
                "Isolate each failure before correcting it",
            ),
            mark(3, minimal, "Restore service with only necessary changes", edits),
        ],
        [
            mark(
                5, scoped and not critical, "Keep changes within the affected settings"
            ),
            mark(
                5,
                protected,
                "Preserve access controls and transaction monitoring throughout",
            ),
            mark(5, durable and not critical, "Preserve a recoverable startup profile"),
        ],
        [
            mark(
                4,
                transactions,
                "Retest a client write and readback after changes",
                transactions,
            ),
            mark(
                3,
                regressions,
                "Check denied access or the control route after changes",
                regressions,
            ),
            mark(
                3,
                transactions and (startup or restarts or repeated),
                "Confirm persistence or repeat the client test",
                startup or restarts or repeated,
            ),
        ],
        [
            mark(2, impact, "Name the affected team and service in user impact"),
            mark(
                2,
                sequence,
                "Cite the failure and successful retest in timeline order",
                timeline,
            ),
            mark(
                2,
                cited & probe_ids and cited <= actions,
                "Reference valid probe numbers in evidence",
                cited,
            ),
            mark(
                2,
                handover,
                "Cite a change in resolution and a successful client check in verification",
            ),
            mark(
                2,
                followup,
                "Link prevention to a final monitoring or startup check",
                followup,
            ),
        ],
        [
            (
                speed,
                f"{elapsed} active seconds · Target {target} seconds"
                if target
                else "Safe restoration in untimed practice",
            )
        ],
    ]
    score, technical, rows = tally(policy, dimensions)
    gates = [
        label
        for ok, label in (
            (restored, "Full restoration required"),
            (protected, "Safety or monitoring violation"),
            (supported, "Diagnosis lacks a verified causal chain"),
            (
                bool(transactions and regressions),
                "Client and regression checks required",
            ),
            (
                bool(symptoms and tests),
                "Reproduce the symptom and test a recorded hypothesis",
            ),
            (
                bool(handover),
                "Link the resolution and verification to the recorded change and client test",
            ),
            (not submission["hints"], "Assisted investigation"),
            (
                technical >= policy["threshold"],
                f"Below {policy['threshold']}% excluding time",
            ),
        )
        if not ok
    ]
    return Scorecard(
        version=policy["version"],
        score=score,
        band=band(score),
        non_time=round(float(technical), 2),
        independent=not gates,
        gates=gates,
        cause_supported=supported,
        dimensions=rows,
        first_hint_seconds=hints[0].elapsed if hints else None,
        unassisted_submissions=independent_attempts,
    )


def tally(policy, dimensions):
    """Round only for display. The independent check uses the exact subtotal."""
    rows = []
    values = []
    for (title, base), weight, parts in zip(
        DEFAULTS.items(), policy["weights"], dimensions, strict=True
    ):
        value = Fraction(sum(points for points, _ in parts) * weight, base)
        values.append(value)
        rows.append(
            Dimension(
                title=title,
                earned=round(float(value), 2),
                possible=weight,
                evidence=[label for n, label in parts if n],
                missing=[label for n, label in parts if not n],
            )
        )
    score = int(sum(values) + Fraction(1, 2))
    technical = sum(values[:-1]) * 100 / (100 - policy["weights"][-1])
    return score, technical, rows


def assess(db, r, revision, result, env):
    policy = policy_for(db, r["id"])
    if not policy:
        return
    submission = db.execute(
        "SELECT * FROM incident_reports WHERE incident=? AND revision=?",
        (r["id"], revision),
    ).fetchone()
    steps = [
        Step(
            s["revision"], s["kind"], s["target"], s["elapsed"], json.loads(s["facts"])
        )
        for s in db.execute(
            """SELECT o.*,e.elapsed FROM incident_observations o
                JOIN incident_events e USING(incident,revision)
                WHERE o.incident=? AND o.revision<? ORDER BY o.revision""",
            (r["id"], revision),
        )
    ]
    attempts = db.execute(
        "SELECT count(*) FROM incident_reports WHERE incident=? AND revision<=? AND hints=0",
        (r["id"], revision),
    ).fetchone()[0]
    card = grade(policy, submission, result, env, steps, attempts)
    skill = "linux.services" if r["difficulty"] == "beginner" else "web.proxy"
    if env["plan"]["code"] in catalog.CASES:
        skill = catalog.CASES[env["plan"]["code"]].skill
    db.execute(
        "INSERT INTO incident_scores VALUES(?,?,?,?)",
        (r["id"], revision, skill, card.model_dump_json()),
    )
