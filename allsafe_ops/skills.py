"""Reviewed mappings for existing courses and fixed guest checks. No answer keys."""

from dataclasses import dataclass
from graphlib import TopologicalSorter

VERSION = "1"
LEVELS = (
    "Not assessed",
    "Understands",
    "Executes with guidance",
    "Executes independently",
    "Troubleshoots independently",
    "Designs and maintains",
)


@dataclass(frozen=True)
class Skill:
    title: str
    # Advisory edges require concept evidence. Course unlocks stay in Pathway.
    requires: tuple[str, ...] = ()
    version: str = VERSION


SKILLS = {
    "linux.shell": Skill("Shell and file operations"),
    "linux.identity": Skill("Accounts and groups", ("linux.shell",)),
    "linux.access.effective": Skill(
        "Effective access and permissions", ("linux.identity",)
    ),
    "linux.packages": Skill("Packages and repositories", ("linux.shell",)),
    "linux.process": Skill("Process management", ("linux.shell",)),
    "linux.services": Skill("Service management", ("linux.process",)),
    "linux.schedule": Skill("Scheduled jobs", ("linux.services",)),
    "linux.boot": Skill(
        "Boot and system recovery", ("linux.services", "storage.filesystems")
    ),
    "linux.resources": Skill("Resource pressure", ("linux.process",)),
    "linux.hardening": Skill("System hardening", ("linux.access.effective",)),
    "linux.ssh": Skill("SSH administration", ("linux.access.effective", "net.ip")),
    "storage.devices": Skill("Block devices and redundancy", ("linux.shell",)),
    "storage.filesystems": Skill("Filesystems and mounts", ("storage.devices",)),
    "storage.lvm": Skill("Logical volumes", ("storage.devices",)),
    "storage.capacity": Skill("Storage capacity and faults", ("storage.filesystems",)),
    "storage.shared": Skill("Network file services", ("storage.filesystems", "net.ip")),
    "storage.restore": Skill("Backup and restore", ("storage.filesystems",)),
    "net.ip": Skill("IP addressing and transport"),
    "net.routes": Skill("Routing and NAT", ("net.ip",)),
    "net.dhcp": Skill("Dynamic addressing", ("net.ip",)),
    "net.dns": Skill("Name resolution", ("net.ip",)),
    "net.diagnosis": Skill("Connectivity diagnosis", ("net.routes", "net.dns")),
    "net.segmentation": Skill("Switching and segmentation", ("net.ip",)),
    "net.firewall": Skill("Firewall policy", ("net.ip",)),
    "net.security": Skill("Network security and VPNs", ("net.firewall",)),
    "web.server": Skill("Web service checks", ("linux.services", "net.ip")),
    "web.proxy": Skill("Reverse proxy and TLS", ("web.server", "net.dns")),
    "app.release": Skill("Application deployment", ("linux.services",)),
    "app.containers": Skill("Container operations", ("linux.services",)),
    "app.orchestration": Skill("Container orchestration", ("app.containers",)),
    "db.core": Skill("Database administration"),
    "db.query": Skill("Queries and reconciliation", ("db.core",)),
    "db.transactions": Skill("Transactions and locks", ("db.query",)),
    "db.performance": Skill("Query performance", ("db.query",)),
    "db.diagnosis": Skill("Database incident diagnosis", ("db.core", "db.query")),
    "db.access": Skill("Database access and audit", ("db.core",)),
    "db.restore": Skill("Database recovery", ("db.core",)),
    "ops.logs": Skill("Logs and journal analysis", ("linux.shell",)),
    "ops.monitor": Skill("Monitoring and alerts", ("ops.logs",)),
    "ops.incident": Skill("Incident investigation and handover", ("ops.logs",)),
    "ops.change": Skill("Change control and rollback", ("linux.shell",)),
    "ops.availability": Skill("Availability and failover", ("ops.monitor",)),
    "ops.bash": Skill("Bash automation", ("linux.shell",)),
    "ops.python": Skill("Python automation"),
    "ops.config": Skill("Configuration management", ("ops.change",)),
    "infra.virtual": Skill("Virtual machines and hosts"),
    "infra.network": Skill("Virtual networking", ("infra.virtual", "net.ip")),
    "infra.storage": Skill("Virtual storage", ("infra.virtual", "storage.devices")),
    "infra.backup": Skill("Guest backup and recovery", ("infra.virtual",)),
    "infra.cloud": Skill("Cloud infrastructure", ("net.ip",)),
    "ai.data": Skill("Data preparation and statistics"),
    "ai.models": Skill("Model selection and evaluation", ("ai.data",)),
    "ai.experiment": Skill("Experiment design", ("ai.models",)),
    "ai.neural": Skill("Neural networks", ("ai.models",)),
    "ai.retrieval": Skill("Language models and retrieval", ("ai.neural",)),
    "ai.deployment": Skill("Model deployment and safety", ("ai.models",)),
}


def units(groups):
    """Expand public topic numbers, including the non-contiguous challenge IDs."""
    result = {}
    for skill, numbers in groups.items():
        for number in numbers:
            if number in result or skill not in SKILLS:
                raise ValueError(f"Invalid mapping for {skill} at {number}")
            result[number] = skill
    return result


# A unit pass supports only its primary concept. Do not infer every skill in a gate.
LESSONS = {
    "linux": units(
        {
            "linux.shell": range(1, 8),
            "linux.identity": (8, 9),
            "linux.access.effective": (10, 11, 31),
            "linux.packages": (12,),
            "linux.process": (13,),
            "linux.services": (14,),
            "ops.logs": (15, 42),
            "linux.schedule": (16,),
            "linux.resources": (17, 38, 39),
            "linux.ssh": (18,),
            "storage.devices": (19, 22, 40),
            "storage.filesystems": (20,),
            "storage.lvm": (21,),
            "storage.capacity": (23,),
            "storage.restore": (24,),
            "net.ip": (25,),
            "storage.shared": (26,),
            "web.server": (27,),
            "web.proxy": (28,),
            "db.core": (29,),
            "app.release": (30, 53, 56),
            "linux.hardening": (32, 41),
            "net.firewall": (33,),
            "ops.bash": (34,),
            "ops.monitor": (35, 54),
            "ops.incident": (36, 55, 57),
            "linux.boot": (37,),
            "infra.virtual": (43,),
            "app.containers": (44, 45),
            "app.orchestration": (46,),
            "ops.availability": (47, 48),
            "ops.python": (49,),
            "ops.config": (50, 51),
            "infra.cloud": (52,),
        }
    ),
    "network": units(
        {
            "net.ip": (*range(1, 11), 15, 16, 45),
            "net.dhcp": (11,),
            "net.dns": (12, 27),
            "net.routes": (13, 14, 24, 40, 41),
            "net.diagnosis": (17, 31, 36, 48, 55, 57),
            "infra.network": (18, 22),
            "net.segmentation": (19, 20, 21, 28, 29, 37, 38, 39, 44, 56),
            "net.firewall": (23, 25, 26),
            "net.security": (30, 47),
            "ops.monitor": (32, 54),
            "ops.logs": (33,),
            "web.proxy": (34,),
            "storage.shared": (35,),
            "ops.availability": (42, 43),
            "app.containers": (46,),
            "infra.cloud": (49, 50, 51),
            "ops.python": (52,),
            "ops.config": (53,),
        }
    ),
    "sql": units(
        {
            "db.core": (*range(1, 7), 29, 31, 32, 33, 43, 44),
            "db.query": (*range(7, 25), 37, 38, 51, 55),
            "db.transactions": (25, 26, 41, 42),
            "db.access": (27, 47),
            "db.performance": (28, 39, 40),
            "db.restore": (30, 45),
            "db.diagnosis": (34, 36, 48, 54, 56, 57),
            "ops.monitor": (35, 53),
            "ops.availability": (46,),
            "ops.bash": (49,),
            "ops.python": (50,),
            "infra.cloud": (52,),
        }
    ),
    "homelab": units(
        {
            "infra.virtual": (1,),
            "infra.backup": (2, 57),
            "storage.capacity": (3, 4),
            "net.segmentation": (5,),
            "net.firewall": (6,),
            "net.dns": (7,),
            "web.proxy": (8,),
            "app.containers": (9,),
            "app.orchestration": (10,),
            "storage.restore": (11,),
            "ops.monitor": (12,),
            "net.security": (13,),
            "linux.hardening": (14,),
            "linux.identity": (15,),
            "db.access": (16,),
            "ops.config": (17,),
            "infra.cloud": (18,),
            "net.diagnosis": (55,),
            "app.release": (56,),
        }
    ),
    "proxmox": units(
        {
            "infra.virtual": (*range(1, 5), *range(6, 14), 42, 49, 51, 52, 55),
            "infra.network": (5, 25, 26, 27, 28),
            "app.containers": range(14, 19),
            "infra.storage": range(19, 25),
            "net.firewall": (29,),
            "linux.access.effective": (30, 50),
            "infra.backup": (*range(31, 37), 54, 56),
            "linux.packages": (37, 38),
            "ops.logs": (39,),
            "ops.monitor": (40, 53),
            "linux.resources": (41,),
            "ops.availability": range(43, 49),
            "ops.change": (57,),
        }
    ),
    "ai": units(
        {
            "ai.data": range(1, 9),
            "ai.models": (*range(9, 21), 61),
            "ai.experiment": (*range(21, 31), 62),
            "ai.neural": (*range(31, 41), 63),
            "ai.retrieval": (*range(41, 51), 64),
            "ai.deployment": (*range(51, 61), 65, 66),
        }
    ),
}

# Match each competency in the reviewed 1.0.0 manifests. Multiple checks can
# support one skill, but a single attempt can produce only one row per skill.
GUEST_VERSION = "1.0.0"
GUEST_CHECKS = {
    "handoff-permissions": {"File permissions": "linux.access.effective"},
    "log-inventory": {"Linux essential commands": "linux.shell"},
    "access-request": {
        "User management": "linux.identity",
        "Group management": "linux.identity",
        "File ownership": "linux.access.effective",
    },
    "receipt-package": {"Package management": "linux.packages"},
    "restore-runbook": {
        "Backup and restore": "storage.restore",
        "Bash scripting": "ops.bash",
    },
    "volume-pressure": {
        "Disk troubleshooting": "storage.capacity",
        "Log management": "ops.logs",
        "Incident management": "ops.incident",
    },
    "worker-pressure": {
        "Process management": "linux.process",
        "CPU troubleshooting": "linux.resources",
        "Memory troubleshooting": "linux.resources",
        "Resource monitoring": "ops.monitor",
    },
    "team-acl": {"Access control lists": "linux.access.effective"},
    "signed-repository": {"Repository configuration": "linux.packages"},
    "scheduled-heartbeat": {
        "Cron": "linux.schedule",
        "systemd timers": "linux.schedule",
    },
    "web-health": {
        "Service management": "linux.services",
        "systemd": "linux.services",
        "Network services": "net.ip",
        "Nginx or Apache": "web.server",
    },
    "journal-rotation": {"journald": "ops.logs", "logrotate": "ops.logs"},
    "isolated-network": {
        "TCP/IP fundamentals": "net.ip",
        "DHCP fundamentals": "net.dhcp",
        "Routing": "net.routes",
        "DNS troubleshooting": "net.dns",
        "Network troubleshooting": "net.diagnosis",
    },
    "maintenance-access": {
        "SSH administration": "linux.ssh",
        "Security hardening": "linux.hardening",
        "Firewall administration": "net.firewall",
    },
    "archive-volume": {
        "Disk and partition management": "storage.devices",
        "LVM": "storage.lvm",
        "File system management": "storage.filesystems",
        "Mount points and fstab": "storage.filesystems",
    },
    "container-inventory": {"Docker fundamentals": "app.containers"},
    "dispatch-change": {
        "Change management": "ops.change",
        "Technical documentation": "ops.change",
    },
}


@dataclass(frozen=True)
class Role:
    title: str
    targets: dict[str, int]


# All profile requirements are mandatory and equally weighted.
ROLES = {
    "linux-admin": Role(
        "Linux Systems Administrator",
        {
            "linux.shell": 3,
            "linux.identity": 3,
            "linux.access.effective": 3,
            "linux.packages": 3,
            "linux.services": 4,
            "linux.boot": 3,
            "linux.resources": 3,
            "linux.hardening": 3,
            "linux.ssh": 3,
            "storage.filesystems": 3,
            "storage.capacity": 4,
            "storage.restore": 3,
            "net.diagnosis": 3,
            "ops.logs": 3,
            "ops.monitor": 3,
            "ops.bash": 3,
            "ops.incident": 4,
        },
    ),
    "application-support": Role(
        "Linux Application Support Engineer",
        {
            "linux.shell": 3,
            "linux.services": 3,
            "linux.resources": 3,
            "ops.logs": 4,
            "web.server": 3,
            "web.proxy": 3,
            "app.release": 3,
            "net.diagnosis": 3,
            "db.query": 3,
            "db.transactions": 3,
            "db.diagnosis": 4,
            "ops.monitor": 3,
            "ops.change": 3,
            "ops.incident": 4,
        },
    ),
    "infrastructure-support": Role(
        "Infrastructure Support Engineer",
        {
            "linux.shell": 3,
            "linux.services": 3,
            "storage.devices": 3,
            "storage.capacity": 3,
            "storage.restore": 4,
            "net.diagnosis": 4,
            "net.segmentation": 3,
            "infra.virtual": 3,
            "infra.network": 3,
            "infra.backup": 3,
            "ops.monitor": 3,
            "ops.incident": 4,
        },
    ),
    "hosting-support": Role(
        "Web Hosting Support Engineer",
        {
            "linux.shell": 3,
            "linux.access.effective": 3,
            "linux.ssh": 3,
            "web.server": 3,
            "web.proxy": 4,
            "net.dns": 4,
            "storage.restore": 3,
            "db.restore": 3,
            "ops.logs": 3,
            "app.release": 3,
            "ops.change": 3,
            "ops.incident": 3,
        },
    ),
    "cloud-operations": Role(
        "Cloud Operations Engineer",
        {
            "linux.shell": 3,
            "linux.services": 3,
            "infra.cloud": 4,
            "infra.network": 3,
            "linux.access.effective": 3,
            "net.firewall": 3,
            "net.diagnosis": 4,
            "storage.restore": 3,
            "ops.monitor": 4,
            "ops.availability": 3,
            "ops.config": 3,
            "ops.bash": 3,
            "ops.incident": 3,
        },
    ),
    "junior-devops": Role(
        "Junior DevOps Engineer",
        {
            "linux.shell": 3,
            "linux.services": 3,
            "ops.bash": 3,
            "ops.config": 3,
            "app.containers": 4,
            "app.release": 4,
            "app.orchestration": 3,
            "infra.cloud": 3,
            "ops.change": 3,
            "ops.logs": 3,
            "ops.monitor": 3,
            "ops.incident": 3,
        },
    ),
    "freelance-linux": Role(
        "Freelance Linux Administrator",
        {
            "linux.shell": 3,
            "linux.services": 3,
            "linux.access.effective": 3,
            "linux.ssh": 3,
            "linux.hardening": 3,
            "web.proxy": 3,
            "net.dns": 3,
            "storage.restore": 4,
            "ops.monitor": 3,
            "ops.change": 3,
            "ops.incident": 4,
        },
    ),
    "infrastructure-security": Role(
        "Infrastructure Security Engineer",
        {
            "linux.shell": 3,
            "linux.identity": 3,
            "linux.access.effective": 4,
            "linux.hardening": 4,
            "linux.ssh": 3,
            "linux.packages": 3,
            "net.firewall": 3,
            "net.segmentation": 3,
            "net.security": 3,
            "ops.logs": 4,
            "ops.monitor": 3,
            "storage.restore": 3,
            "ops.incident": 4,
        },
    ),
}


def validate(skills, roles):
    graph = {}
    for key, skill in skills.items():
        if not skills.keys() >= set(skill.requires):
            raise ValueError(f"Unknown prerequisite for {key}")
        graph[key] = skill.requires
    TopologicalSorter(graph).prepare()
    for role in roles.values():
        if not skills.keys() >= role.targets.keys() or any(
            level not in (3, 4) for level in role.targets.values()
        ):
            raise ValueError(f"Invalid targets for {role.title}")


validate(SKILLS, ROLES)
