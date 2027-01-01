"""Translate reviewed choices to local scenarios, hints and post-review drills."""

import json
import secrets
from collections import Counter

from ..security import Input
from . import assessment, catalog, fixture, inference

# A style can add a reflection prompt only at the current hint level.
QUESTIONS = (
    "Which user action can you reproduce?",
    "Which boundary separates healthy and failing behavior?",
    "What result would disprove your hypothesis?",
    "Which two observations support the same explanation?",
    "How will you verify the change and reverse it if needed?",
)
CHECKLIST = (
    "Write one expected result and one actual result.",
    "Draw the request path and mark the last working step.",
    "Choose a read-only test. Predict its result first.",
    "Separate direct evidence from assumptions in your notes.",
    "Record the original state, make one change and repeat the same test.",
)

# Every output sentence is authored here. Neither adapter can generate commands.
DRILLS = {
    "safety": (
        "Protect the service",
        "Which protection could a rushed repair weaken?",
        "Record the access and monitoring settings. Retest both after the repair.",
    ),
    "restore": (
        "Prove durable recovery",
        "Which operation would fail again after a restart?",
        "Test a new entry, restart the model and verify a second entry and readback.",
    ),
    "cause": (
        "Defend your diagnosis",
        "What competing explanation fits the same symptom?",
        "Compare two original observations. Cite each number and explain which alternative it rules out.",
    ),
    "method": (
        "Test a prediction",
        "Which result would make you change your mind?",
        "Write a hypothesis and select a planned test before you change a setting. Compare a healthy control.",
    ),
    "verify": (
        "Test the client path",
        "How could a healthy summary hide a failed business transaction?",
        "Create and read back a new entry. Verify that an unrelated route still works and visitors remain blocked.",
    ),
    "document": (
        "Make the handover reproducible",
        "Could another engineer repeat the verification from your report?",
        "Cite the change in resolution and the client retest in verification. Link a preventive action to a final check.",
    ),
    "independence": (
        "Reduce reliance on hints",
        "What could you inspect before requesting the first hint?",
        "Try a fresh variant. Record two observations and an alternative explanation before asking for help.",
    ),
    "extend": (
        "Test an alternative",
        "What other repair could preserve the same service contract?",
        "Explain the trade-offs of two repairs. Try a new variant without hints and document a rollback trigger.",
    ),
}


class Guidance(Input):
    source: str
    focus: str
    question: str
    exercise: str
    findings: list[str]
    recurring: bool
    requested: bool
    practice_first: bool


def history(db, uid, prior=None):
    return [
        dict(row)
        for row in db.execute(
            """SELECT i.difficulty AS difficulty,
        p.independent AS independent,p.hints AS hints,s.card AS card,s.skill AS skill
        FROM reviewed_practice p JOIN incidents i ON i.id=p.id
        JOIN incident_scores s ON s.incident=p.id
        WHERE p.uid=? AND (? IS NULL OR p.closed<?)
        AND s.revision=(SELECT max(revision) FROM incident_scores WHERE incident=p.id)
        ORDER BY p.closed DESC,i.rowid DESC LIMIT 3""",
            (uid, prior, prior),
        )
    ]


def options(eligible, rotation=False):
    result = dict(
        level=tuple(eligible),
        profile=("warehouse", "fulfilment", "production"),
        variation=("first", "second"),
        style=("questions", "checklist"),
    )

    if rotation:
        result["focus"] = catalog.ROTATIONS
    return result


def scenario(db, uid, eligible, rotation=False):
    recent = history(db, uid)
    context = dict(
        recent=[
            dict(
                level=r["difficulty"],
                independent=bool(r["independent"]),
                used_help=bool(r["hints"]),
            )
            for r in recent
        ]
    )
    extra = ""
    if rotation:
        # Send only coarse need counts. Never send retained reports, case IDs or hidden parameters.
        needs = Counter()
        for item in recent:
            if item["independent"] and not item["hints"]:
                continue
            areas = {
                case.category
                for case in catalog.CASES.values()
                if case.skill == item["skill"]
            }
            if not areas:
                areas = {"delivery" if item["skill"] == "web.proxy" else "systems"}
            needs.update(areas)
        context["practice_needs"] = {
            area: needs[area] for area in catalog.ROTATIONS[1:]
        }
        extra = " Choose an area with repeated practice needs. Use rotation for broad practice when no pattern emerges."
    return inference.Proposal(
        "scenario",
        "Plan one Linux simulation. Prefer a fresh challenge after independent success. "
        "Repeat the level after difficulty. Choose a client profile, a variation of the service configuration and a hint style. "
        "Use questions for reflection or checklist for guided practice." + extra,
        context,
        options(eligible, rotation),
    )


def seed_for(choice):
    # Select between reviewed configuration families. All values are still
    # generated locally. No model-supplied setting ever enters a lab operation.
    for _ in range(128):
        seed = secrets.token_hex(16)
        env = fixture.provision(seed)
        if env["team"].lower() != choice["profile"]:
            continue
        level = choice["level"]
        delta = fixture.generate(env, level, seed)["delta"]
        if level == "advanced":
            first = "forward" in delta
        elif level == "intermediate":
            first = delta["upstream"] < env["baseline"]["listen"]
        else:
            first = env["baseline"]["route"] == "/v1"
        if first == (choice["variation"] == "first"):
            return seed
    return None


def selected(row, proposal):
    if row and row["decision"] == "accepted" and row["policy"] == inference.POLICY:
        try:
            return proposal.check(inference.decode(row["selection"]))
        except (ValueError, TypeError, RecursionError):
            pass
    return None


def hints(db, r):
    spec = fixture.TEMPLATES[r["difficulty"]]
    if r["hints"]:
        private = db.execute(
            "SELECT fixture FROM incident_private WHERE incident=?", (r["id"],)
        ).fetchone()
        if private:
            env = json.loads(private["fixture"])
            if "plan" in env:
                spec = fixture.template(env, r["difficulty"])
    base = spec.hints[: r["hints"]]
    if r["closed"] and set(json.loads(r["request_body"]).get("categories", [])) & set(
        catalog.ROTATIONS
    ):
        base = ()
    if not json.loads(r["request_body"]).get("use_ai"):
        return base, None
    row = inference.previous(db, r["uid"], "scenario", r["request_key"])
    rotation = json.loads(r["request_body"]).get("categories") == ["rotation"]
    choice = selected(
        row,
        inference.Proposal("scenario", "", {}, options([r["difficulty"]], rotation)),
    )
    if not choice:
        return base, "offline"
    prompts = QUESTIONS if choice["style"] == "questions" else CHECKLIST
    return [f"{text} {prompts[n]}" for n, text in enumerate(base)], row["provider"]


def gaps(card, assisted):
    points = {d["title"]: d for d in card["dimensions"]}
    deficient = [
        key
        for key, title in (
            ("safety", "Operational safety"),
            ("restore", "Service restoration"),
            ("cause", "Root cause"),
            ("method", "Methodology"),
            ("verify", "Verification"),
            ("document", "Documentation"),
        )
        if points[title]["missing"]
        or points[title]["earned"] < points[title]["possible"]
    ]
    if assisted:
        deficient.append("independence")
    return deficient or ["extend"]


WRITING_CHECKS = {
    "symptom": "Your cause repeats the symptom. Explain the mechanism and cite an original probe.",
    "recovery": "The recovery note repeats the repair. Define a rollback trigger and a safe previous state.",
    "prevention": "The prevention and repair notes match. Name a future control and an owner.",
    "reference": "A reference falls outside the recorded investigation. Check its number against the activity timeline.",
}


def report_checks(db, r, attempt):
    # Only fixed flags may leave this function. These checks prompt reflection,
    # never infer technical correctness or change a verdict.
    report = attempt["report"]

    def normalize(text):
        return " ".join(text.casefold().split())

    fields = {key: normalize(text) for key, text in report.items()}
    available = {
        x[0]
        for x in db.execute(
            """SELECT revision FROM incident_events
        WHERE incident=? AND revision<? AND state='IN_PROGRESS'""",
            (r["id"], attempt["revision"]),
        )
    }
    cited = {n for text in report.values() for n in assessment.citations(text)}
    symptoms = {
        fields["observations"],
        fields["summary"],
        normalize(json.loads(r["ticket"])["symptoms"]),
    }
    return dict(
        symptom=fields["cause"] in symptoms,
        recovery=fields["resolution"] == fields["recovery"],
        prevention=fields["resolution"] == fields["prevention"],
        reference=bool(cited - available),
    )


def review_plan(db, r, attempt):
    card = attempt["assessment"]
    needs = gaps(card, attempt["hints"])
    writing = report_checks(db, r, attempt)
    if any(writing.values()) and "document" not in needs:
        needs = [key for key in needs if key != "extend"] + ["document"]
    recurring = Counter(
        key
        for row in history(db, r["uid"], r["closed"])
        for key in gaps(json.loads(row["card"]), row["hints"])
        if key != "extend"
    )
    # Never let a recommendation hide a safety problem.
    choices = (
        ["safety"]
        if "Safety or monitoring violation" in card["gates"]
        else sorted(needs, key=lambda k: -recurring[k])
    )
    report = attempt["report"]
    linked = {
        key: bool(assessment.citations(report[key]))
        for key in ("timeline", "evidence", "resolution", "verification", "prevention")
    }
    flags = dict(
        supported=card["cause_supported"],
        assisted=bool(attempt["hints"]),
        restored=attempt["result"]["outcome"] == "RESOLVED",
        references=linked,
        writing_checks=writing,
        recurring={key: recurring[key] for key in choices},
    )
    return inference.Proposal(
        "review",
        "Coach a Linux trainee using verified report indicators. Choose one practice focus. "
        "Prioritize repeated gaps and evidence missing from the handover. "
        "Choose a reflection or a rehearsal first. Never grade the learner.",
        flags,
        dict(focus=tuple(choices), first=("reflect", "practice")),
    )


def guidance(db, r, attempts):
    if (
        not r["closed"]
        or not r["review"]
        or not attempts
        or not attempts[-1]["assessment"]
    ):
        return None
    attempt = attempts[-1]
    row = inference.previous(db, r["uid"], "review", r["id"])
    proposal = review_plan(db, r, attempt)
    decision = selected(row, proposal)
    focus = decision["focus"] if decision else proposal.fields["focus"][0]
    title, question, exercise = DRILLS[focus]
    card = attempt["assessment"]
    findings = [
        "The diagnosis matches the original observations."
        if card["cause_supported"]
        else "The diagnosis or its supporting evidence needs review."
    ]
    docs = next(d for d in card["dimensions"] if d["title"] == "Documentation")
    findings.extend(docs["missing"] or ["All five documentation checks passed."])
    findings.extend(
        WRITING_CHECKS[k]
        for k, flag in proposal.context["writing_checks"].items()
        if flag
    )
    if not card["cause_supported"]:
        findings.append(
            "Compare your explanation with the released mechanism. "
            + json.loads(r["review"])["cause"]
        )
    if attempt["hints"]:
        findings.append(
            "Attempt a different variant without prompts. Record your hypothesis before opening a diagnostic."
        )
    return Guidance(
        source=row["provider"] if decision else "offline",
        focus=title,
        question=question,
        exercise=exercise,
        findings=findings,
        recurring=proposal.context["recurring"][focus] > 0,
        requested=bool(row and row["decision"] != "pending"),
        practice_first=bool(decision and decision["first"] == "practice"),
    )
