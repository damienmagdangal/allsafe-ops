"""Service Desk assignments, competency evidence and editable KMS records."""

from ..knowledge import Article, create_article

INCIDENTS = {
    10: "User cannot access a shared directory",
    14: "Linux application service fails to start",
    16: "Cron job runs without expected output",
    17: "Root filesystem reaches maximum capacity",
    36: "Server experiences high load",
    18: "DNS resolution fails",
    26: "NFS mount times out",
    31: "Application receives permission denied",
    27: "Reverse proxy returns HTTP 502",
    29: "Database connection fails",
    23: "Storage filesystem becomes read-only",
    40: "Proxmox thin pool approaches capacity",
    45: "Container repeatedly restarts",
    28: "TLS certificate expires",
    24: "Backup restoration fails",
    37: "Server fails during boot",
    38: "Application experiences memory exhaustion",
    35: "Monitoring stops receiving metrics",
    30: "Deployment introduces a configuration error",
    51: "Infrastructure automation partially fails",
}
DOMAINS = {
    "Linux fundamentals": [1, 2, 3, 4, 5, 6, 7, 12, 55],
    "Filesystem administration": [4, 5, 6, 10, 20, 26, 31, 56],
    "User and access management": [8, 9, 10, 11, 31, 41, 55],
    "Process management": [13, 38, 39, 55],
    "Service management": [14, 15, 16, 30, 37, 55, 56],
    "Storage administration": [17, 19, 20, 21, 22, 23, 24, 40, 48, 56, 57],
    "Network administration": [18, 25, 26, 33, 47, 56, 57],
    "Infrastructure services": [26, 27, 28, 29, 30, 41, 47, 56, 57],
    "Security hardening": [11, 31, 32, 33, 42, 56, 57],
    "Monitoring": [15, 17, 35, 38, 42, 54, 56, 57],
    "Troubleshooting": [14, 17, 18, 23, 36, 37, 38, 48, 55, 56, 57],
    "Bash scripting": [3, 6, 16, 34, 53],
    "Python automation": [49, 57],
    "Virtualization": [2, 43, 44, 56, 57],
    "Containers": [44, 45, 46, 57],
    "Cloud administration": [52, 57],
    "Infrastructure as Code": [50, 51, 52, 53, 57],
    "Incident management": [15, 36, 42, 48, 54, 55, 57],
    "Technical documentation": [1, 36, 48, 50, 55, 56, 57],
}
RELATED = {
    2: [18],
    18: [3, 10, 12, 17],
    25: [6, 13, 15],
    26: [35, 16],
    27: [34],
    28: [34, 12],
    33: [25, 26],
    35: [32, 54],
    41: [27],
    43: [18, 22],
    45: [46],
    46: [46],
    47: [42, 43],
    51: [52, 53],
    52: [49, 50, 51],
    54: [54],
}


def command_info(line):
    """Classify only authored examples. No shell is involved."""
    cmd = line.removeprefix("sudo ")
    risk = "Read-only"
    if cmd.startswith(
        (
            "useradd ",
            "passwd ",
            "chage -E",
            "groupadd ",
            "usermod ",
            "chown ",
            "chmod ",
            "apt ",
            "mkdir ",
            "touch ",
            "ln ",
            "cp ",
            "nano ",
            "vim ",
            "setfacl ",
            "netplan generate",
            "git switch",
            "git revert",
            "python3 -m venv",
            "terraform init",
            "echo approved",
            "pg_dump ",
            "tar -c",
            "tar -x",
            "sha256sum data",
            "bash health",
            "bash deploy",
            ".venv/bin/python health.py",
            "visudo -f",
            "createdb ",
            "ansible-playbook ",
        )
    ) and not any(flag in cmd for flag in [" -S ", "--syntax-check", "--check"]):
        risk = "Configuration-changing"
    if cmd.startswith(
        (
            "systemctl restart",
            "systemctl set-property",
            "netplan try",
            "ufw allow",
            "mount ",
            "exportfs -r",
            "docker compose up",
        )
    ):
        risk = "Service-impacting"
    if cmd.startswith(("lvextend ", "pg_restore ")):
        risk = "Potentially destructive"
    access = (
        "Lab administrator"
        if line.startswith("sudo ")
        or cmd.startswith(("systemctl restart", "docker ", "qm ", "pct "))
        else "Authorized lab account"
    )
    return {"line": line, "risk": risk, "access": access}


def assign(u):
    n = u["id"]
    ticket = {
        54: "INC-LNX-154",
        55: "INC-LNX-001",
        56: "CHG-LNX-001",
        57: "PRJ-LNX-001",
    }.get(n)
    if n in INCIDENTS:
        ticket = f"INC-LNX-{101 + list(INCIDENTS).index(n)}"
    if not ticket:
        ticket = ("CHG" if u["change"] else "SR") + f"-LNX-{200 + n}"
    priority = 1 if n in (23, 36, 37, 55, 57) else 2 if n in INCIDENTS or n == 56 else 3
    role = {
        1: "Service Desk",
        17: "NOC Analyst",
        35: "NOC Analyst",
        36: "Incident Manager",
        48: "Incident Manager",
        53: "Quality Assurance",
        56: "Change Manager",
        57: "Infrastructure Engineer",
    }.get(
        n,
        [
            "L1 Linux Administrator",
            "L2 Linux Administrator",
            "Senior Linux Administrator",
        ][u["stage"] - 1],
    )
    u["changedNode"] = {
        2: 1,
        5: 1,
        6: 1,
        8: 2,
        11: 1,
        13: 2,
        14: 1,
        16: 1,
        18: 1,
        19: 1,
        20: 1,
        21: 2,
        22: 1,
        23: 1,
        24: 2,
        26: 1,
        27: 1,
        28: 1,
        29: 1,
        30: 1,
        34: 2,
        35: 1,
        36: 2,
        37: 3,
        38: 1,
        41: 1,
        43: 3,
        46: 2,
        47: 1,
        48: 1,
        50: 2,
        51: 2,
        52: 2,
        53: 3,
        54: 2,
        55: 1,
        56: 1,
        57: 3,
    }.get(n, 1)
    u["commands"] = [command_info(line) for line in u["command"].splitlines()]
    u["ticket"] = ticket
    u["case"] = {
        "priority": "P" + str(priority),
        "role": role,
        "impact": u["mission"],
        "symptom": INCIDENTS.get(n, u["title"]),
        "details": f"Severity {priority} · {role} · {u['ci']} · {u['files']}",
        "escalate": "Escalate to the incident manager if access or data integrity is at risk. Stop if verification fails after rollback.",
    }
    u["domains"] = [name for name, ids in DOMAINS.items() if n in ids]
    if n in (47, 57):
        u["edges"] = [[0, 1, "Private request"], [1, 2, "Probe A"], [1, 3, "Probe B"]]
        if n == 57:
            u["edges"] += [[2, 4, "App identity"], [3, 4, "App identity"]]
    if n == 37:
        u["edges"] = [
            [0, 1, "Load GRUB"],
            [1, 2, "Start kernel"],
            [2, 3, "Switch to root"],
            [3, 4, "Start services"],
        ]
    u["flow"] = [f"{a + 1}>{b + 1} {label}" for a, b, label in u["edges"]]


def sections(u):
    nodes = [s.split("~") for s in u["diagram"]]
    diagram = "\n".join(
        [f'  D{i}["{x[0]} · {x[1]}"]' for i, x in enumerate(nodes)]
        + [f'  D{a} -->|"{name}"| D{b}' for a, b, name in u["edges"]]
    )
    return {
        "Summary": u["mission"],
        "Concepts": u["theory"],
        "Environment": u["equipment"]
        + "\n\n"
        + u["rhel"]
        + "\n\n```mermaid\nflowchart TD\n"
        + diagram
        + "\n```",
        "Step-by-step procedure": "\n".join(
            f"{i}. {s}" for i, s in enumerate(u["steps"], 1)
        ),
        "Commands and flag explanations": u["risk"]
        + "\n\n```text\n"
        + u["command"]
        + "\n```\n\n"
        + u["interpretation"],
        "Configuration files": u["files"],
        "Expected output": "```text\n" + u["evidence"] + "\n```\n\n" + u["verify"],
        "Verification": "Record actual checks separately from this example.\n\n"
        + u["verify"],
        "Troubleshooting": "\n".join("- " + o for o in u["objectives"]),
        "Gotchas and lessons learned": u["mistake"],
        "Rollback": u["rollback"],
        "References": u["reference"] + f"\n\n[Linux lesson](#linux/{u['id']})",
        "Related tickets": u["ticket"] + " · " + u["case"]["symptom"],
    }


def draft(db, uid, u):
    body = (
        "# "
        + u["title"]
        + "\n\n"
        + "\n\n".join(
            "## " + name + "\n\n" + value for name, value in sections(u).items()
        )
    )
    return create_article(
        db,
        uid,
        Article(
            kind="Runbook" if u["challenge"] else "Personal note",
            body=body,
            title=u["ticket"] + " · " + u["title"],
            tags="linux " + u["ticket"],
            category=f"Linux pathway / {u['id']}",
        ),
    )
