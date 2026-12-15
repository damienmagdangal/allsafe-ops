"""Private course data. The tuple order sets prerequisites, including stage gates."""

STAGES = ("Easy", "Medium", "Hard")
MODULES = (
    "Understanding networks",
    "Addressing and protocols",
    "Practical network operations",
    "Switching and segmentation",
    "Network security and services",
    "Monitoring and service delivery",
    "Enterprise network infrastructure",
    "Advanced infrastructure operations",
    "Cloud and network automation",
)
ORDER = (*range(1, 19), 55, *range(19, 37), 56, *range(37, 55), 57)
COURSE = {}


def question(prompt, key, why, hint, choices=(), kind="text", labels=()):
    """A pipe separates equivalent answers. Lists represent structured answers."""
    return {
        "prompt": prompt,
        "key": key,
        "explanation": why,
        "hint": hint,
        "choices": choices,
        "kind": "choice" if choices and kind == "text" else kind,
        "labels": labels,
    }


def unit(
    number,
    title,
    mission,
    objectives,
    theory,
    diagram,
    evidence,
    command,
    interpretation,
    steps,
    verify,
    mistake,
    rollback,
    independent,
    reference,
    questions,
    tool="terminal",
    *,
    minutes=None,
    equipment="",
    flow="",
    extra=(),
    ticket=None,
    checklist=None,
    change=False,
):
    stage = (number - 1) // 18 if number <= 54 else number - 55
    challenge = number > 54
    module = MODULES[(number - 1) // 6] if not challenge else "Practical challenge"
    nodes = diagram.split("|")
    edges = [[i, i + 1, node.split("~")[2]] for i, node in enumerate(nodes[1:])]
    COURSE[number] = {
        "id": number,
        "title": title,
        "stage": stage + 1,
        "difficulty": STAGES[stage],
        "module": module,
        "challenge": challenge,
        "minutes": minutes or (45, 65, 90)[stage],
        "mission": mission,
        "objectives": objectives.split("|"),
        "theory": theory,
        "diagram": nodes,
        "edges": edges,
        "evidence": evidence,
        "command": command,
        "interpretation": interpretation,
        "steps": steps.split("|"),
        "verify": verify,
        "mistake": mistake,
        "rollback": rollback,
        "independent": independent,
        "reference": reference,
        "questions": questions,
        "tool": tool,
        "equipment": equipment or "Browser with the supplied simulation",
        "flow": flow.split("|") if flow else [],
        "extra": extra,
        "ticket": ticket,
        "change": change,
        "checklist": checklist or objectives.split("|"),
    }


from . import easy, hard, medium  # noqa: F401

if set(COURSE) != set(ORDER):
    raise RuntimeError("Check networking prerequisites and course order.")

# Branches and redundant links override the default linear topology.
COURSE[38]["edges"] = [[0, 1, "Cost 4"], [1, 2, "Cost 4"], [0, 2, "Cost 4"]]
COURSE[42]["edges"] = [[0, 1, "LAN"], [0, 2, "LAN"], [1, 2, "Private sync link"]]
COURSE[43]["edges"] = [[0, 1, "TCP 443"], [1, 2, "Private LAN"], [1, 3, "Private LAN"]]

# A practice ticket has a named business impact and escalation boundary.
CASES = {
    1: (
        "SR",
        "P3",
        "Onboarding cannot verify the storage path.",
        "Escalate if the local route points to an external gateway.",
    ),
    4: (
        "INC",
        "P3",
        "Backups may miss the overnight window.",
        "Escalate continued errors after a known-good cable test.",
    ),
    11: (
        "INC",
        "P2",
        "New desktops cannot obtain leases.",
        "Escalate if no conflict-free pool space remains.",
    ),
    12: (
        "INC",
        "P2",
        "Users reach an obsolete storage node.",
        "Escalate if the cached answer stays stale after expiry.",
    ),
    17: (
        "INC",
        "P2",
        "File retrieval fails by name.",
        "Escalate if direct DNS queries fail on both resolvers.",
    ),
    18: (
        "CHG",
        "P3",
        "A wrong bridge could interrupt home services.",
        "Stop if a port or VM role remains unknown.",
    ),
    25: (
        "SR",
        "P3",
        "The support team needs restricted HTTPS.",
        "Escalate requests that exceed the approved scope.",
    ),
    26: (
        "CHG",
        "P2",
        "A broad exception could expose stored files.",
        "Restore policy if an unrelated source can connect.",
    ),
    32: (
        "INC",
        "P3",
        "Capacity alert threatens application response times.",
        "Escalate a sustained high rate with loss.",
    ),
    36: (
        "INC",
        "P2",
        "Video calls stall during backup transfers.",
        "Escalate if loss persists at low load.",
    ),
    42: (
        "INC",
        "P1",
        "A gateway outage affects multiple departments.",
        "Escalate if no peer assumes ownership.",
    ),
    48: (
        "INC",
        "P1",
        "Intermittent loss interrupts branch transactions.",
        "Escalate if errors follow the switch port.",
    ),
    51: (
        "INC",
        "P2",
        "Private cloud applications cannot return office traffic.",
        "Escalate a missing route after propagation.",
    ),
    52: (
        "INC",
        "P2",
        "Automation hides failed health checks.",
        "Escalate repeated false success after fixture validation.",
    ),
    54: (
        "CHG",
        "P2",
        "Duplicate incidents overload the queue.",
        "Stop if an alert can trigger an unapproved change.",
    ),
    55: (
        "INC",
        "P2",
        "The records team cannot retrieve files.",
        "Escalate if both corrected paths still fail.",
    ),
    56: (
        "CHG",
        "P2",
        "Segmentation must protect existing home connectivity.",
        "Roll back on management loss or an unexpected pass.",
    ),
    57: (
        "PRJ",
        "P1",
        "Branch users cannot reach the hybrid service.",
        "Escalate if the known-good table does not restore replies.",
    ),
}
for n, (prefix, priority, impact, escalate) in CASES.items():
    item = COURSE[n]
    item["ticket"] = item["ticket"] or f"{prefix}-NET-{100 + n:03d}"
    item["case"] = {"priority": priority, "impact": impact, "escalate": escalate}
