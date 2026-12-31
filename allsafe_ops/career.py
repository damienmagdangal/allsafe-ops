"""Private practice analytics. Simulation and project data never enter skill scoring."""

import json
from collections import Counter, defaultdict
from contextlib import closing
from statistics import mean, median

from fastapi import APIRouter
from pydantic import BaseModel

from .briefs import BRIEFS
from .db import connect
from .incidents import fixture
from .portfolio import Owner, catalog
from .skills import SKILLS

router = APIRouter(prefix="/api")


class Times(BaseModel):
    resolved: int
    median: float | None
    averages: dict[str, float | None]


class Practice(BaseModel):
    attempted: int
    pending: int
    interrupted: int
    surrendered: int
    expired: int
    concluded: int
    independent: int
    first: int
    diagnosed: int
    assessed: int
    assisted: int
    first_hint: float | None
    hints: list[int]
    times: dict[str, Times]
    gaps: list[str]
    recommended: str


def timing(groups):
    times = [t for group in groups.values() for t in group]
    return Times(
        resolved=len(times),
        median=median(times) if times else None,
        averages={k: mean(groups[k]) if groups[k] else None for k in fixture.TEMPLATES},
    )


def practice(db, uid):
    # A ready ticket is not an attempt. Only read a grade after disclosure and cleanup.
    rows = db.execute(
        """SELECT i.closed,i.hints,i.difficulty,i.outcome,i.elapsed,i.mode,
            (SELECT min(e.elapsed) FROM incident_events e WHERE e.incident=i.id
             AND e.event='Hint 1 requested') first_hint,
            CASE WHEN i.closed IS NOT NULL AND i.review IS NOT NULL THEN
              (SELECT json_extract(v.result,'$.outcome') FROM incident_verdicts v
               WHERE v.incident=i.id ORDER BY v.revision LIMIT 1) END first_outcome,
            s.card,s.skill
        FROM incidents i LEFT JOIN reviewed_practice p ON p.id=i.id AND p.uid=i.uid
        LEFT JOIN incident_scores s ON s.incident=p.id AND s.revision=(
            SELECT max(revision) FROM incident_reports WHERE incident=p.id)
        WHERE i.uid=? AND EXISTS(SELECT 1 FROM incident_events e
            WHERE e.incident=i.id AND e.state='IN_PROGRESS')
        ORDER BY i.closed DESC,i.rowid DESC""",
        (uid,),
    )
    attempted = pending = interrupted = surrendered = expired = 0
    concluded = independent = first = diagnosed = assessed = 0
    hint_counts = [0] * 6
    first_hints = []
    times = {k: defaultdict(list) for k in ("all", "assisted", "unassisted")}
    gaps = Counter()
    levels = Counter()
    for row in rows:
        attempted += 1
        hints = row["hints"]
        hint_counts[hints] += 1
        if row["first_hint"] is not None:
            first_hints.append(row["first_hint"])
        if not row["closed"]:
            pending += 1
            continue
        outcome = row["outcome"]
        if outcome not in (
            "RESOLVED",
            "PARTIALLY_RESOLVED",
            "FAILED",
            "SURRENDERED",
            "EXPIRED",
        ):
            interrupted += 1
            continue
        if outcome == "EXPIRED" and row["mode"] == "pve_mock":
            # A lease timeout may reflect an infrastructure outage.
            interrupted += 1
            continue
        if not row["card"] and outcome not in ("SURRENDERED", "EXPIRED"):
            interrupted += 1
            continue
        concluded += 1
        surrendered += outcome == "SURRENDERED"
        expired += outcome == "EXPIRED"
        level = row["difficulty"]
        if outcome == "RESOLVED":
            times["all"][level].append(row["elapsed"])
            times["assisted" if hints else "unassisted"][level].append(row["elapsed"])
            first += row["first_outcome"] == "RESOLVED"
        if not row["card"]:
            levels[level] += 1
            continue
        card = json.loads(row["card"])
        assessed += 1
        diagnosed += bool(card["cause_supported"])
        passed = outcome == "RESOLVED" and card["independent"]
        independent += passed
        if not passed:
            levels[level] += 1
        for part in card["dimensions"]:
            if part["missing"] and part["title"] != "Time efficiency":
                gaps[(row["skill"], part["title"])] += 1
    target = (
        levels.most_common(1)[0][0]
        if levels
        else list(fixture.TEMPLATES)[min(independent, 2)]
    )
    return Practice(
        attempted=attempted,
        pending=pending,
        interrupted=interrupted,
        surrendered=surrendered,
        expired=expired,
        concluded=concluded,
        independent=independent,
        first=first,
        diagnosed=diagnosed,
        assessed=assessed,
        assisted=attempted - hint_counts[0],
        hints=hint_counts,
        first_hint=median(first_hints) if first_hints else None,
        times={k: timing(v) for k, v in times.items()},
        gaps=[
            f"{SKILLS[skill].title} · {title} ({n})"
            for (skill, title), n in gaps.most_common(5)
            if n > 1
        ],
        recommended=f"{target.title()} · {fixture.TEMPLATES[target].category.title()}",
    )


class Sample(BaseModel):
    id: str
    title: str
    finished: str
    state: str
    level: int


class Card(BaseModel):
    key: str
    title: str
    state: str
    skills: tuple[str, ...]
    hours: int


class Career(BaseModel):
    practice: Practice
    projects: list[Card]
    recent: list[Sample]
    weekly: int


@router.get("/career")
def dashboard(user: Owner) -> Career:
    with closing(connect()) as db:
        db.execute("BEGIN")
        uid = user["id"]
        projects = [
            Card(
                key=p.key,
                title=p.title,
                state=p.state,
                skills=BRIEFS[p.key].skills,
                hours=p.hours[1],
            )
            for p in catalog(db, uid)
        ]
        recent = [
            Sample(
                id=r["public_id"],
                title=SKILLS[r["skill"]].title,
                finished=r["finished"],
                state=r["state"],
                level=r["level"],
            )
            for r in db.execute(
                """SELECT public_id,skill,finished,state,level FROM placements
            WHERE uid=? AND finished IS NOT NULL ORDER BY finished DESC,id DESC LIMIT 5""",
                (uid,),
            )
        ]
        return Career(
            practice=practice(db, uid),
            projects=projects,
            recent=recent,
            weekly=user["weekly"],
        )
