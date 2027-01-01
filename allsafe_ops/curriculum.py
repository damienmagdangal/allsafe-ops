"""Career pathways reuse course units. The original Pathway owns all grading and access."""

from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .briefs import BRIEFS
from .db import connect
from .evidence import uses_browser_proof
from .placements.lessons import MODULES
from .readiness import PATHS, Learner
from .skills import LESSONS, SKILLS

router = APIRouter(prefix="/api/curriculum")
PREFIX = {
    "linux": "L",
    "network": "N",
    "sql": "S",
    "homelab": "H",
    "proxmox": "P",
    "ai": "A",
}
UNITS = {f"{PREFIX[p.track]}{n}": (p, n) for p in PATHS for n in p.order}
ACTIONS = {
    "I": "Improve",
    "E": "Expand",
    "C": "Consolidate",
    "O": "Reorganize",
    "R": "Retain",
}


@dataclass(frozen=True)
class Pathway:
    title: str
    entry: str
    outcome: str
    projects: tuple[str, ...]
    shared: str = ""
    practice: tuple[str, str] | None = None


# Primary membership lives in curriculum.lesson. These are deliberate cross-references.
PATHWAYS = {
    "01": Pathway(
        "Linux fundamentals",
        "Start with the terminal and sample output.",
        "Inventory a guest and summarize two logs while preserving errors and original files.",
        ("bash",),
        "L37",
    ),
    "02": Pathway(
        "Linux system administration",
        "Start with shell navigation and file operations.",
        "Restore a scheduled service. Verify startup, output and least privilege.",
        ("server", "sftp"),
        "L7 L12 L15 L17 L31 L55",
    ),
    "03": Pathway(
        "Storage administration",
        "Review identity, permissions and safe change planning.",
        "Reject a wrong disk and prove a clean restore using content, permissions and recovery time.",
        ("backup",),
        "L10 P19 P35",
    ),
    "04": Pathway(
        "Networking",
        "Start with addressing. Use only isolated network models.",
        "Trace a request and its reply. Restore name resolution and verify a prohibited path stays blocked.",
        ("https",),
        "N17 N18 N25 N34 N55 N56 N57",
    ),
    "05": Pathway(
        "Web hosting and application support",
        "Review services, DNS and restore procedures.",
        "Migrate a test site. Verify TLS identity, dynamic content and reverse cutover.",
        ("https", "migration", "performance"),
        "L14 L15 L24 L29 L56 N12 S36 H7",
    ),
    "06": Pathway(
        "Docker and containers",
        "Review services, persistent storage and sockets.",
        "Roll back a bad image and prove that the latest transaction survives recreation.",
        ("docker", "stack"),
        "L14 L20 N10 H56",
    ),
    "07": Pathway(
        "Database administration",
        "Start with synthetic tables. Use a disposable database for changes.",
        "Reconcile a failed transaction and prove a clean restore with restricted application rights.",
        ("database",),
        "S27 S34 S35 S36 S43 S47 S53 S54 S55 S56 S57",
        ("sql/prep", "SQL interview course"),
    ),
    "08": Pathway(
        "Monitoring and observability",
        "Review processes and service health checks.",
        "Detect a false green, verify notification and recovery, and account for planned downtime.",
        ("monitoring", "performance"),
        "L13 L14 L17 L27 L38",
    ),
    "09": Pathway(
        "Linux security administration",
        "Review accounts, recovery access and network boundaries.",
        "Preserve approved access while testing denied paths. Document a safe reversal.",
        ("hardening", "sftp"),
        "L8 L9 L10 L12 L18 L24 L42 N30",
    ),
    "10": Pathway(
        "Automation and scripting",
        "Review shell streams, quoting and error status.",
        "Produce repeatable health checks for invalid input, timeouts and partial failures.",
        ("bash", "ansible"),
        "L3 L6 L16 L50",
    ),
    "11": Pathway(
        "Virtualization and infrastructure",
        "Review network and storage inventory. Use simulations only.",
        "Reject an ambiguous guest identity and rehearse isolated recovery within resource limits.",
        ("proxmox",),
        "L19 H2 P16 P20 P21 P22 P23 P24 P26 P27 P29 P30 P31 P32 P36 P37 P39 P40 P41 P45 P50 P51 P53 P55 P56 P57",
    ),
    "12": Pathway(
        "Cloud operations",
        "Review networking, identity, observability and recovery. Use offline plans.",
        "Distinguish policy from routing failure. Review restore cost, retained data and teardown.",
        ("backup", "ansible"),
        "L24 L33 L35 N13 N25 P50",
    ),
    "13": Pathway(
        "DevOps fundamentals",
        "Review version control, scripting, containers and recovery.",
        "Promote a tested artifact through staging and demonstrate a reversible rollout.",
        ("pipeline", "stack"),
        "L30 L34 L45 L51 L52 L54 N46 H56",
    ),
    "14": Pathway(
        "Troubleshooting and incident management",
        "Start in week one with symptoms and a hypothesis.",
        "Resolve an unfamiliar ticket. Present a timeline, rejected hypothesis and verified recovery.",
        ("performance", "stack"),
        "L14 L15 L17 L24 N31",
        ("incidents", "Incident Simulator"),
    ),
    "15": Pathway(
        "Professional and freelance readiness",
        "Start with the first handover. Select a role before interview practice.",
        "Quote one scoped assignment. Record exclusions, change approval, acceptance, support limits and handover.",
        ("server", "migration", "backup"),
        "L36 L55 N17 S36 S56 H57 P57",
        ("readiness", "Role interviews"),
    ),
    "AI": Pathway(
        "Artificial intelligence",
        "Optional specialization. Follow the original four branch gates.",
        "Review a synthetic assistant for grounding, isolation, cost and independent validation.",
        (),
        practice=("ai", "AI course"),
    ),
}


@dataclass(frozen=True)
class Review:
    path: str
    action: str
    task: str


def load_reviews():
    result = {}
    for line in REVIEW_FILE.read_text(encoding="utf8").splitlines():
        code, path, action, task = line.split(maxsplit=3)
        if code in result or path not in PATHWAYS or not task.strip():
            raise ValueError("Invalid curriculum entry: " + code)
        result[code] = Review(path, ACTIONS[action], task)
    if list(result) != list(UNITS):
        raise ValueError("Review the curriculum against the current unit order.")
    return result


REVIEW_FILE = Path(__file__).with_suffix(".lesson")
REVIEWS = load_reviews()


def members(key):
    shared = PATHWAYS[key].shared.split()
    primary = [code for code, review in REVIEWS.items() if review.path == key]
    if not set(shared) <= UNITS.keys() or len(set(shared + primary)) != len(
        shared + primary
    ):
        raise ValueError("Check the shared units for " + key)
    return tuple(code for code in UNITS if code in primary or code in shared)


MEMBERS = {key: members(key) for key in PATHWAYS}
PLACEMENTS = {v.skill: (k, v.title) for k, v in MODULES.items()}


class Summary(BaseModel):
    key: str
    title: str
    entry: str
    outcome: str
    total: int
    completed: int
    available: int
    minutes: int


class Unit(BaseModel):
    code: str
    title: str
    track: str
    number: int
    minutes: int
    completed: bool
    prerequisite: str | None
    destination: str
    skill: str
    practice_only: bool
    shared: bool
    task: str | None


class Detail(BaseModel):
    path: Summary
    units: list[Unit]
    activities: dict[str, str]


def progress(db, uid):
    done = {
        r[0]
        for r in db.execute(
            "SELECT unit FROM pathway WHERE uid=? AND completed IS NOT NULL", (uid,)
        )
    }
    completed = {code for code, (p, n) in UNITS.items() if n + p.offset in done}
    before = {
        code: next(
            (
                f"{PREFIX[p.track]}{i}"
                for i in p.prerequisites(n)
                if i + p.offset not in done
            ),
            None,
        )
        for code, (p, n) in UNITS.items()
    }
    return completed, before


def summary(key, completed, before):
    path = PATHWAYS[key]
    codes = MEMBERS[key]
    return Summary(
        key=key,
        title=path.title,
        entry=path.entry,
        outcome=path.outcome,
        total=len(codes),
        completed=sum(c in completed for c in codes),
        available=sum(c not in completed and not before[c] for c in codes),
        minutes=sum(p.course[n]["minutes"] for p, n in map(UNITS.__getitem__, codes)),
    )


@router.get("")
def index(user: Learner) -> list[Summary]:
    with closing(connect()) as db:
        state = progress(db, user["id"])
    return [summary(k, *state) for k in PATHWAYS]


@router.get("/{key}")
def detail(key: str, user: Learner) -> Detail:
    if key not in PATHWAYS:
        raise HTTPException(404, "Unknown learning pathway.")
    with closing(connect()) as db:
        completed, before = progress(db, user["id"])
    path = PATHWAYS[key]
    units = []
    activities = {}
    for code in MEMBERS[key]:
        p, n = UNITS[code]
        u = p.course[n]
        skill = LESSONS[p.track][n]
        if skill in PLACEMENTS:
            slug, title = PLACEMENTS[skill]
            activities["placements/" + slug] = "Placement · " + title
        target, number = UNITS[before[code] or code]
        units.append(
            Unit(
                code=code,
                title=u["title"],
                track=p.track,
                number=n,
                minutes=u["minutes"],
                completed=code in completed,
                prerequisite=before[code],
                destination=f"{target.track}/{number}",
                skill=SKILLS[skill].title,
                practice_only=uses_browser_proof(u["questions"]),
                shared=REVIEWS[code].path != key,
                task=None if before[code] else REVIEWS[code].task,
            )
        )
    if path.practice:
        route, title = path.practice
        activities[route] = title
    for slug in path.projects:
        activities["projects/" + slug] = "Project · " + BRIEFS[slug].title
    return Detail(
        path=summary(key, completed, before), units=units, activities=activities
    )
