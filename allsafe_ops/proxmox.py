"""Private Proxmox VE course. Use the existing 54-topic assessment sequence."""

from pathlib import Path

from .homelab import sections as lab_sections
from .knowledge import Article, create_article
from .pathway import ORDER, STAGES, question
from .pathway.author import choice, multi, order

MODULES = (
    "Inspect the node",
    "Operate virtual machines",
    "Operate Linux containers",
    "Storage and capacity",
    "Virtual networking and access",
    "Backup and recovery",
    "Updates and observability",
    "Cluster and availability simulations",
    "Infrastructure engineering",
)
COURSE = {}
HINTS = {}
TOOLS = {"evidence": "Diagnostic console", "drill": "Recovery simulation"}
TICKETS = ("INC-PVE-001", "CHG-PVE-001", "PRJ-PVE-001")


def assessment(line, hint):
    prompt, key, why = line.split("~")
    if key.startswith(">"):
        return order(prompt, key[1:], why, hint)
    if "::" in key:
        correct, other = key.split("::")
        factory = multi if "|" in correct else choice
        return factory(prompt, correct, other, why, hint)
    kind = "number" if key.isdigit() else "text"
    if key.startswith(("command:", "exact:", "ip:")):
        kind, key = key.split(":", 1)
    return question(prompt, key, why, hint, kind=kind)


def read(block):
    header, mission, theory, diagram, first, second, guide, end, extra, *questions = (
        block.splitlines()
    )
    number, ref, title = header.split(" ", 2)
    n = int(number)
    stage = ORDER.index(n) // 19
    challenge = n > 54
    ticket = TICKETS[stage] if challenge else f"LAB-PVE-{n:03d}"
    observations = [line.split(" => ") for line in (first, second)]
    evidence = "\n".join(f"{name}\n{result}" for name, result in observations)
    steps = guide.split("|")
    verify, rollback = end.split("|")
    module = "Practical challenge" if challenge else MODULES[(n - 1) // 6]
    reference = (
        "https://pve.proxmox.com/pve-docs/pve-admin-guide.html#" + ref[1:]
        if ref.startswith("#")
        else "https://github.com/proxmox/pve-docs/blob/master/" + ref + ".adoc"
    )
    hints = [steps[0], theory, verify, *steps[1:], evidence]
    HINTS[n] = [theory.split(". ")[0] + ".", verify]
    if n in {1, 2, 4, 5, 6, 13, 19, 20, 21, 34, 37, 39}:
        scope = "Read-only inspection"
    elif n in {7, 8, 9, 10, 11, 12, 14, 16, 17, 18, 31}:
        scope = "Optional configuration change on a disposable copy"
    else:
        scope = "Simulation only"
    COURSE[n] = {
        "scope": scope,
        "id": n,
        "title": title,
        "module": module,
        "stage": stage + 1,
        "difficulty": STAGES[stage],
        "equipment": "Browser simulation"
        if scope == "Simulation only"
        else "Browser or test environment",
        "challenge": challenge,
        "minutes": 90 if challenge else 45 + stage * 15,
        "ticket": ticket,
        "mission": mission,
        "theory": theory,
        "diagram": diagram,
        "observations": observations,
        "tool": "drill" if challenge else "evidence",
        "objectives": [steps[0], verify],
        "evidence": evidence,
        "steps": steps,
        "checklist": steps + [verify],
        "extra": extra,
        "verify": verify,
        "rollback": rollback,
        "reference": reference,
        "questions": [
            assessment(line, hints[i % len(hints)]) for i, line in enumerate(questions)
        ],
        "case": {
            "priority": "P2" if challenge else "P3",
            "impact": mission,
            "symptom": title,
            "details": diagram,
            "timeline": "Log the starting state, test result and handover time in UTC.",
            "escalate": "Stop if the change risks management access, a running service or the only backup. Escalate to the infrastructure owner.",
        },
    }


for block in (
    Path(__file__)
    .with_suffix(".lesson")
    .read_text(encoding="utf8")
    .strip()
    .split("\n\n")
):
    read(block)


def sections(u):
    return {
        "Ticket": f"[{u['ticket']}](#proxmox/{u['id']}) · Proxmox VE 9.3 training scenario",
        "Practice limits": u["scope"],
        **lab_sections(u),
    }


def draft(db, uid, u):
    return create_article(
        db,
        uid,
        Article(
            title=u["ticket"] + " · " + u["title"],
            category=f"Proxmox / {u['id']}",
            tags="proxmox " + u["ticket"],
            kind="Runbook",
            body="\n\n".join("## " + k + "\n\n" + v for k, v in sections(u).items()),
        ),
    )
