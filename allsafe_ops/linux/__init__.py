"""Private Linux curriculum. Blank lines separate units. Question records follow the reference."""

from pathlib import Path

from ..pathway import ORDER, STAGES, question
from ..pathway.author import choice, match, multi, order
from .records import RELATED as RELATED
from .records import assign
from .records import draft as draft
from .records import sections as sections

MODULES = [
    "Linux Foundations",
    "Identity and System Management",
    "Daily Server Operations",
    "Storage and Filesystem Administration",
    "Linux Infrastructure Services",
    "Security, Monitoring and Automation",
    "Advanced Linux Engineering and L2 Operations",
    "Virtualization, Containers and Reliability",
    "Cloud, DevOps and Infrastructure Automation",
]
TOOLS = {
    "shell": "Terminal Playground",
    "permissions": "Permission calculator",
    "tree": "Filesystem Explorer",
    "service": "Process and service simulator",
    "cron": "Cron expression trainer",
    "storage": "Storage and LVM simulator",
    "logs": "Log analysis",
    "performance": "Performance dashboard",
    "bash": "Bash playground",
    "config": "Configuration workbench",
}
RISKS = {
    "R": "Read-only",
    "C": "Configuration-changing",
    "S": "Service-impacting",
    "D": "Potentially destructive",
}
COURSE = {}
HINTS = {}


def parse_question(line):
    kind, prompt, key, why, hint = line.split("~")
    if kind in ("choice", "multi", "match"):
        left, right = key.split("::")
        return {"choice": choice, "multi": multi, "match": match}[kind](
            prompt, left, right, why, hint
        )
    if kind == "order":
        return order(prompt, key, why, hint)
    if kind not in ("text", "exact", "command", "number", "mode", "ip", "cidr"):
        raise ValueError(line)
    return question(prompt, key, why, hint, kind=kind)


def read_unit(block):
    (
        header,
        settings,
        mission,
        goals,
        theory,
        path,
        change,
        evidence,
        command,
        interpretation,
        rhel,
        steps,
        verify,
        mistake,
        rollback,
        task,
        source,
        *quiz,
    ) = block.splitlines()
    num, title = header.split(" ", 1)
    n = int(num)
    tool, risk, ci, files = settings.split("|")
    stage = (n - 1) // 18 if n <= 54 else n - 55
    challenge = n > 54
    diagram = path.split("|")
    edges = [[i, i + 1, node.split("~")[2]] for i, node in enumerate(diagram[1:])]
    independent, *hints = task.split("|")
    HINTS[n] = hints
    privileged = risk != "R"
    env = "Browser simulation"
    if n in {
        2,
        14,
        16,
        19,
        20,
        21,
        22,
        23,
        25,
        26,
        32,
        33,
        37,
        39,
        40,
        43,
        44,
        55,
        56,
        57,
    }:
        env += " or disposable full VM with console access"
    else:
        env += " or isolated Ubuntu Server lab"
    unit = {
        "id": n,
        "title": title,
        "stage": stage + 1,
        "difficulty": STAGES[stage],
        "module": MODULES[(n - 1) // 6] if not challenge else "Practical challenge",
        "challenge": challenge,
        "minutes": ([120, 240, 360] if challenge else [45, 75, 100])[stage],
        "mission": mission,
        "objectives": goals.split("|"),
        "theory": theory,
        "diagram": diagram,
        "edges": edges,
        "flow": [f"{a + 1}>{b + 1} {label}" for a, b, label in edges],
        "transition": change.split("|"),
        "evidence": evidence.replace("\\n", "\n"),
        "command": command.replace("\\n", "\n"),
        "interpretation": interpretation,
        "rhel": rhel,
        "steps": steps.split("|"),
        "verify": verify,
        "mistake": mistake,
        "rollback": rollback,
        "independent": independent,
        "reference": "https://" + source,
        "questions": [parse_question(q) for q in quiz],
        "tool": tool,
        "ci": ci,
        "files": files,
        "risk": RISKS[risk],
        "change": privileged,
        "extra": [],
        "equipment": env,
        "checklist": goals.split("|")
        + ["Recorded verification evidence and cleanup in my own isolated lab"],
    }
    if (
        n in COURSE
        or len(hints) != 2
        or len(unit["transition"]) != 2
        or not (8 <= len(quiz) <= 12 if challenge else 3 <= len(quiz) <= 5)
    ):
        raise ValueError(header)
    COURSE[n] = unit


for file in sorted(Path(__file__).parent.glob("*.lesson")):
    for block in file.read_text(encoding="utf-8").strip().split("\n\n"):
        read_unit(block)


if set(COURSE) != set(ORDER):
    raise RuntimeError("Missing Linux unit")
for unit in COURSE.values():
    assign(unit)
