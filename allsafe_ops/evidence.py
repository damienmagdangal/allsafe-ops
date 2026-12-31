"""Assessment policy and append-only observations. Only the graders call these writers."""

import json
from collections import defaultdict
from dataclasses import asdict, dataclass

from .skills import GUEST_CHECKS, GUEST_VERSION, LESSONS, SKILLS, VERSION


@dataclass(frozen=True)
class Policy:
    version: str = "1"
    execution: int = 35
    troubleshooting: int = 30
    knowledge: int = 15
    documentation: int = 10
    safety: int = 10
    threshold: int = 80
    retrieval_days: int = 7
    practice_days: int = 30
    freshness_days: int = 90

    def __post_init__(self):
        weights = [getattr(self, name) for name in DIMENSIONS]
        if (
            not self.version
            or any(type(w) is not int or w < 0 for w in weights)
            or sum(weights) != 100
            or not 0 < self.threshold <= 100
            or not 0 < self.retrieval_days < self.practice_days < self.freshness_days
        ):
            raise ValueError("Invalid assessment policy")

    def score(self, marks: dict[str, int]) -> float | None:
        """Never impute an unreviewed dimension."""
        if not set(marks) <= set(DIMENSIONS) or any(
            type(v) is not int or not 0 <= v <= 100 for v in marks.values()
        ):
            raise ValueError("Invalid assessment marks")
        if len(marks) != len(DIMENSIONS):
            return None
        return sum(getattr(self, name) * marks[name] for name in DIMENSIONS) / 100


DIMENSIONS = ("execution", "troubleshooting", "knowledge", "documentation", "safety")
POLICY = Policy()


def ensure_policy(db):
    definition = json.dumps(asdict(POLICY), sort_keys=True)
    db.execute(
        "INSERT INTO assessment_policy VALUES(?,?) ON CONFLICT(version) DO NOTHING",
        (POLICY.version, definition),
    )
    if (
        db.execute(
            "SELECT definition FROM assessment_policy WHERE version=?",
            (POLICY.version,),
        ).fetchone()[0]
        != definition
    ):
        raise ValueError("Policy changes require a new version")


def _record(
    db,
    uid,
    source,
    source_id,
    reference,
    version,
    assessor,
    environment,
    at,
    hints,
    score,
    observations,
):
    ensure_policy(db)
    session = db.execute(
        """INSERT INTO assessment_sessions
           (uid,source,source_id,reference,source_version,assessor,environment,policy,at,hints,score)
           VALUES(?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(uid,source,source_id) DO NOTHING RETURNING id""",
        (
            uid,
            source,
            source_id,
            reference,
            version,
            assessor,
            environment,
            POLICY.version,
            at,
            hints,
            score,
        ),
    ).fetchone()
    if session:
        db.executemany(
            """INSERT INTO skill_evidence
               (uid,session,skill,version,outcome,level,checks_passed,checks_total)
               VALUES(?,?,?,?,?,?,?,?)""",
            [
                (
                    uid,
                    session[0],
                    key,
                    SKILLS[key].version,
                    outcome,
                    level,
                    passed,
                    total,
                )
                for key, (outcome, level, passed, total) in observations.items()
            ],
        )


def uses_browser_proof(questions):
    return any(q["kind"] == "sql" for q in questions)


def record_lesson(db, attempt, track, topic, questions, answers, hints):
    """A full question set measures knowledge only, even in direct assessment."""
    skill = LESSONS.get(track, {}).get(topic)
    total = len(questions)
    if not skill or set(answers) != {str(i + 1) for i in range(total)}:
        return
    row = db.execute(
        "SELECT uid,at FROM network_attempts WHERE id=?", (attempt,)
    ).fetchone()
    correct = sum(a["correct"] for a in answers.values())
    score = 100 * correct // total
    passed = score >= 80  # Existing course rule, separate from the practical rubric.
    browser = uses_browser_proof(questions)
    outcome = "unverified" if browser else ("passed" if passed else "failed")
    _record(
        db,
        row["uid"],
        "lesson",
        attempt,
        f"{track}/{topic}",
        VERSION,
        "browser" if browser else "course",
        track,
        row["at"],
        hints,
        score,
        {skill: (outcome, int(passed and not browser), correct, total)},
    )


def record_guest(db, attempt, spec, *, live):
    """Fixed labs verify a guided task at most. Unreviewed contracts get no award."""
    checks = GUEST_CHECKS.get(spec["id"])
    if not checks or spec["version"] != GUEST_VERSION or spec["handler"] != spec["id"]:
        return
    row = db.execute(
        """SELECT r.uid,r.scenario,r.provider,a.results,a.score,a.at,a.hints
           FROM attempts a JOIN runs r ON r.id=a.run WHERE a.id=?""",
        (attempt,),
    ).fetchone()
    if row["scenario"] != spec["id"] or row["provider"] not in spec["providers"]:
        return
    results = json.loads(row["results"])
    grouped = defaultdict(list)
    names = [r["competency"] for r in results if r["competency"] != "Time management"]
    if len(names) != len(checks) or set(names) != checks.keys():
        return
    for result in results:
        name = result["competency"]
        if name in checks:
            grouped[checks[name]].append(result["passed"] is True)
    passed = row["score"] == 100 and all(r["passed"] is True for r in results)
    outcome = ("passed" if passed else "failed") if live else "unverified"
    _record(
        db,
        row["uid"],
        "guest",
        attempt,
        spec["id"],
        GUEST_VERSION,
        "worker" if live else "simulation",
        row["provider"],
        row["at"],
        row["hints"],
        row["score"],
        {
            key: (outcome, 2 if live and passed else 0, sum(flags), len(flags))
            for key, flags in grouped.items()
        },
    )
