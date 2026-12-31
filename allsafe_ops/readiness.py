"""Owner-only, read-only skill projections. No provider or scenario execution."""

import json
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from . import network
from .db import connect, now
from .evidence import Policy, uses_browser_proof
from .operations import completed
from .placements.lessons import MODULES
from .scenarios import originals
from .security import authenticate
from .skills import GUEST_CHECKS, GUEST_VERSION, LESSONS, LEVELS, ROLES, SKILLS, VERSION

Learner = Annotated[dict, Depends(authenticate)]
PATHS = (
    network.systems,
    network.network,
    network.sql_path,
    network.home_path,
    network.pve_path,
    network.ai_path,
)


router = APIRouter(prefix="/api")


class Activity(BaseModel):
    title: str
    route: str
    kind: str


class Summary(BaseModel):
    key: str
    title: str
    version: str
    target: int | None
    available_level: int
    level: int
    current: int
    covered: bool
    met: bool
    status: str
    due: str | None
    last_assessed: str | None
    lessons: int
    completed: int
    knowledge: int
    practical: int
    placements: int
    mock_attempts: int
    mock_independent: int
    placement: str | None
    prerequisites: list[str]
    missing: list[str]
    activity: Activity | None
    alternative: Activity | None


class Profile(BaseModel):
    version: str
    levels: tuple[str, ...]
    roles: dict[str, str]
    role: str | None
    skills: list[Summary]
    covered: int
    met: int
    coverage_percent: int | None
    readiness_percent: int | None
    complete: bool


class Observation(BaseModel):
    title: str
    source: str
    source_version: str | None
    assessor: str
    environment: str
    at: str
    policy: str | None
    version: str | None
    hints: int
    score: int | None
    outcome: str
    level: int
    checks_passed: int
    checks_total: int


class PriorPass(BaseModel):
    title: str
    at: str
    track: str


class PlacementResult(BaseModel):
    id: str
    finished: str
    level: int
    state: str
    hints: int
    score: float


class PracticeResult(BaseModel):
    id: str
    number: str
    closed: str
    score: int
    independent: bool
    hints: int


class History(BaseModel):
    incidents: list[PracticeResult]
    items: list[Observation]
    previous: list[PriorPass]
    placements: list[PlacementResult]
    cursor: int | None


@dataclass
class Measurement:
    level: int = 0
    current: int = 0
    covered: bool = False
    status: str = "No verified assessment"
    last: str | None = None
    due: str | None = None
    knowledge: int = 0
    practical: int = 0
    placements: int = 0


def measure(rows, version, clock):
    """Keep the peak. A new quiz cannot renew a practical assessment."""
    state = Measurement()
    assessments = [r for r in rows if r["outcome"] != "unverified"]
    if not assessments:
        if rows:
            state.status = "Practice only"
        return state
    state.level = max(r["level"] for r in assessments)
    state.last = max(r["at"] for r in assessments)
    matching = [r for r in assessments if r["version"] == version]
    if not matching:
        state.status = "Assessment changed"
        return state

    def fresh(row):
        policy = Policy(**json.loads(row["definition"]))
        return (
            datetime.fromisoformat(row["at"]) + timedelta(days=policy.freshness_days)
            > clock
        )

    state.covered = any(fresh(r) for r in matching)
    by_source = {}
    failed = defaultdict(int)
    for r in matching:
        if r["outcome"] == "failed":
            failed[r["source"]] = max(failed[r["source"]], r["session"])
        if r["outcome"] == "passed":
            if r["source"] == "lesson":
                state.knowledge += r["count"]
            elif r["source"] == "guest":
                state.practical += r["count"]
            else:
                state.placements += r["count"]
        if (
            r["source"] not in by_source
            or r["session"] > by_source[r["source"]]["session"]
        ):
            by_source[r["source"]] = r
    # A retry must re-earn the level. Keep the previous peak for history only.
    valid = [
        r
        for r in matching
        if r["outcome"] == "passed" and r["session"] > failed[r["source"]] and fresh(r)
    ]
    if valid:
        best = max(valid, key=lambda r: (r["level"], r["at"]))
        state.current = best["level"]
        policy = Policy(**json.loads(best["definition"]))
        days = policy.retrieval_days if state.current == 1 else policy.practice_days
        due = datetime.fromisoformat(best["at"]) + timedelta(days=days)
        state.due = due.isoformat()
        state.status = "Review due" if due <= clock else "Current"
    elif not state.covered:
        state.status = "Evidence expired"
    if any(r["outcome"] == "failed" and fresh(r) for r in by_source.values()):
        state.status = "Retry needed"
    elif state.level > state.current and state.covered:
        state.status = "Reassessment needed"
    return state


def activities(done, passed, states):
    """Respect Pathway prerequisites, including the branching AI course."""
    totals, counts, ceilings = defaultdict(int), defaultdict(int), defaultdict(int)
    available, before, review, labs = {}, {}, {}, {}
    for path in PATHS:
        track = path.track
        for n in path.order:
            skill = LESSONS[track][n]
            totals[skill] += 1
            if not uses_browser_proof(path.course[n]["questions"]):
                ceilings[skill] = 1
            finished = path.offset + n in done
            counts[skill] += int(finished)
            needed = [p for p in path.prerequisites(n) if p + path.offset not in done]
            topic = needed[0] if needed else n
            group = before if needed else review if finished else available
            if skill not in group:
                group[skill] = Activity(
                    route=f"{track}/{topic}",
                    title=path.course[topic]["title"],
                    kind="Prerequisite"
                    if needed
                    else "Review"
                    if finished
                    else "Lesson",
                )
    for name, spec in originals().items():
        if name not in GUEST_CHECKS or spec["version"] != GUEST_VERSION:
            continue
        eligible = set(spec["prerequisites"]) <= passed
        for skill in GUEST_CHECKS[name].values():
            ceilings[skill] = 2
            if eligible and (skill not in labs or name not in passed):
                labs[skill] = Activity(
                    route=f"scenario/{name}",
                    title=spec["title"],
                    kind="Guest lab",
                )
    actions, alternatives = {}, {}
    for key, state in states.items():
        study = available.get(key) or before.get(key) or review.get(key)
        if key in labs and (state.level or key not in available):
            actions[key], alternatives[key] = labs[key], study
        else:
            actions[key], alternatives[key] = study, labs.get(key)
    return totals, counts, actions, alternatives, ceilings


def project(db, uid, role, clock):
    # Bound the summary to the distinct kinds of evidence. Fetch attempts on demand.
    grouped = defaultdict(list)
    for row in db.execute(
        """SELECT e.skill,e.version,e.level,e.outcome,s.source,p.definition,count(*) AS count,
                  max(s.at) AS at,max(e.session) AS session
           FROM skill_evidence e JOIN assessment_sessions s
             ON s.uid=e.uid AND s.id=e.session
           JOIN assessment_policy p ON s.policy=p.version
           WHERE e.uid=? GROUP BY e.skill,e.version,e.level,e.outcome,s.source,s.policy""",
        (uid,),
    ):
        grouped[row["skill"]].append(row)
    for row in db.execute(
        """SELECT t.skill,t.skill_version AS version,t.level,
                  t.state AS outcome, CASE WHEN t.hints>0 THEN 'guided' ELSE 'placement' END AS source,
                  p.definition,count(*) AS count,max(t.finished) AS at,max(t.id) AS session
           FROM placements t JOIN assessment_policy p ON t.policy=p.version
           WHERE t.uid=? AND t.state IN ('passed','failed')
           GROUP BY t.skill,t.skill_version,t.level,t.state,source,t.policy""",
        (uid,),
    ):
        grouped[row["skill"]].append(row)
    placements = {module.skill: slug for slug, module in MODULES.items()}
    # Simulated outcomes have their own counts. Never feed these into measure().
    practice = {
        r["skill"]: (r["attempts"], r["passes"])
        for r in db.execute(
            """SELECT skill,count(*) attempts,sum(independent) passes
           FROM reviewed_practice WHERE uid=? GROUP BY skill""",
            (uid,),
        )
    }
    practice["ops.incident"] = (
        sum(v[0] for v in practice.values()),
        sum(v[1] for v in practice.values()),
    )
    states = {k: measure(grouped[k], v.version, clock) for k, v in SKILLS.items()}
    done = {
        r[0]
        for r in db.execute(
            "SELECT unit FROM pathway WHERE uid=? AND completed IS NOT NULL", (uid,)
        )
    }
    totals, counts, actions, alternatives, ceilings = activities(
        done, completed(db, uid), states
    )
    targets = ROLES[role].targets if role else dict.fromkeys(SKILLS)
    skills = []
    for key, target in targets.items():
        skill = SKILLS[key]
        state = states[key]
        skills.append(
            Summary(
                key=key,
                title=skill.title,
                version=skill.version,
                target=target,
                available_level=4 if key in placements else ceilings[key],
                placements=state.placements,
                mock_attempts=practice.get(key, (0, 0))[0],
                mock_independent=practice.get(key, (0, 0))[1],
                placement=placements.get(key),
                level=state.level,
                current=state.current,
                covered=state.covered,
                met=bool(target and state.current >= target),
                last_assessed=state.last,
                due=state.due,
                status=state.status,
                lessons=totals[key],
                completed=counts[key],
                knowledge=state.knowledge,
                practical=state.practical,
                activity=actions[key],
                alternative=alternatives[key],
                prerequisites=[SKILLS[p].title for p in skill.requires],
                missing=[
                    SKILLS[p].title for p in skill.requires if states[p].current < 1
                ],
            )
        )
    covered = sum(s.covered for s in skills)
    met = sum(s.met for s in skills)
    return Profile(
        role=role,
        roles={k: v.title for k, v in ROLES.items()},
        version=VERSION,
        levels=LEVELS,
        skills=skills,
        covered=covered,
        met=met,
        coverage_percent=round(100 * covered / len(skills)) if skills else None,
        readiness_percent=round(100 * met / len(skills)) if skills and role else None,
        complete=bool(role and skills and met == len(skills)),
    )


@router.get("/competencies")
def competencies(user: Learner, role: str | None = None) -> Profile:
    if role is not None and role not in ROLES:
        raise HTTPException(404, "Unknown role.")
    with closing(connect()) as db:
        db.execute("BEGIN")
        return project(db, user["id"], role, datetime.fromisoformat(now()))


@router.get("/readiness/{role}")
def readiness(role: str, user: Learner) -> Profile:
    return competencies(user, role)


def history_page(db, uid, key, cursor, limit):
    # Positive IDs are ledger rows. Negative IDs traverse older guest attempts
    # after the ledger, without copying private attempt bodies into the response.
    specs = originals()
    titles = {
        f"{path.track}/{n}": path.course[n]["title"]
        for path in PATHS
        for n in path.order
        if LESSONS[path.track][n] == key
    }
    titles.update({name: spec["title"] for name, spec in specs.items()})
    # Unversioned course completions are bounded by the mapped units. Never
    # inspect an old answer or infer a knowledge level from a completion date.
    previous = []
    if cursor is None:
        courses = {
            path.offset + n: (path.track, path.course[n]["title"])
            for path in PATHS
            for n in path.order
            if LESSONS[path.track][n] == key
        }
        for row in db.execute(
            """SELECT p.unit,p.completed FROM pathway p
               WHERE p.uid=? AND p.completed IS NOT NULL AND NOT EXISTS (
                 SELECT 1 FROM network_attempts n JOIN assessment_sessions s
                   ON n.uid=s.uid AND s.source='lesson' AND s.source_id=n.id
                 WHERE n.uid=p.uid AND n.unit=p.unit)
               ORDER BY p.completed DESC""",
            (uid,),
        ):
            if row["unit"] in courses:
                track, title = courses[row["unit"]]
                previous.append(
                    PriorPass(title=title, at=row["completed"], track=track)
                )
    entries = []
    if cursor is None or cursor > 0:
        for row in db.execute(
            """SELECT e.session,e.version,e.level,e.outcome,e.checks_passed,e.checks_total,
                      s.reference,s.source,s.source_version,s.assessor,s.environment,
                      s.at,s.policy,s.hints,s.score
               FROM skill_evidence e JOIN assessment_sessions s
                 ON s.uid=e.uid AND s.id=e.session
               WHERE e.uid=? AND e.skill=? AND e.session<?
               ORDER BY e.session DESC LIMIT ?""",
            (uid, key, cursor or 2**63 - 1, limit + 1),
        ):
            entries.append(
                (
                    row["session"],
                    Observation(
                        title=titles.get(row["reference"], "Previous assessment"),
                        **dict(row),
                    ),
                )
            )
    if len(entries) <= limit:
        names = [s for s, checks in GUEST_CHECKS.items() if key in checks.values()]
        if names:
            for row in db.execute(
                """SELECT a.id,a.at,a.score,a.hints,a.results,r.provider,r.scenario
                   FROM attempts a JOIN runs r ON r.id=a.run
                   WHERE r.uid=? AND a.id<? AND r.scenario IN (SELECT value FROM json_each(?))
                     AND NOT EXISTS (SELECT 1 FROM assessment_sessions s
                         WHERE s.uid=r.uid AND s.source='guest' AND s.source_id=a.id)
                   ORDER BY a.id DESC LIMIT ?""",
                (
                    uid,
                    -cursor if cursor and cursor < 0 else 2**63 - 1,
                    json.dumps(names),
                    limit + 1 - len(entries),
                ),
            ):
                name = row["scenario"]
                checks = [
                    c
                    for c in json.loads(row["results"])
                    if GUEST_CHECKS[name].get(c["competency"]) == key
                ]
                entries.append(
                    (
                        -row["id"],
                        Observation(
                            title=titles[name],
                            source="guest",
                            assessor="historical",
                            environment=row["provider"],
                            at=row["at"],
                            hints=row["hints"],
                            score=row["score"],
                            checks_total=len(checks),
                            checks_passed=sum(c["passed"] is True for c in checks),
                            outcome="unverified",
                            level=0,
                            version=None,
                            source_version=None,
                            policy=None,
                        ),
                    )
                )
    recent = []
    if cursor is None:
        for row in db.execute(
            """SELECT public_id AS id,finished,level,state,hints,json_extract(result,'$.score') AS score
               FROM placements WHERE uid=? AND skill=? AND state!='active'
               ORDER BY placements.id DESC LIMIT 5""",
            (uid, key),
        ):
            recent.append(PlacementResult(**dict(row)))
    incidents = []
    if cursor is None:
        incidents = [
            PracticeResult(**dict(r))
            for r in db.execute(
                """SELECT id,number,closed,score,independent,hints FROM reviewed_practice
               WHERE uid=? AND (skill=? OR ?='ops.incident')
               ORDER BY closed DESC,id DESC LIMIT 5""",
                (uid, key, key),
            )
        ]
    return History(
        incidents=incidents,
        previous=previous,
        placements=recent,
        items=[item for _, item in entries[:limit]],
        cursor=entries[limit - 1][0] if len(entries) > limit else None,
    )


@router.get("/competencies/{key}/history")
def history(
    key: str,
    user: Learner,
    cursor: Annotated[int | None, Query(gt=-(2**63), lt=2**63)] = None,
    limit: Annotated[int, Query(ge=1, le=25)] = 10,
) -> History:
    if key not in SKILLS:
        raise HTTPException(404, "Unknown skill.")
    with closing(connect()) as db:
        db.execute("BEGIN")
        return history_page(db, user["id"], key, cursor, limit)
