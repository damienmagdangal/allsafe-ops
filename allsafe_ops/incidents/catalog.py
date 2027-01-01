"""Private, versioned rotation for the synthetic transaction appliance only."""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Component:
    probe: str
    healthy: str
    fault: str
    status: int
    signal: str
    repair: str
    alternate: str = ""

    def accepts(self, value):
        return value == self.healthy or bool(self.alternate and value == self.alternate)


# Every component is a closed enum. A repair can select an equivalent reviewed state.
PARTS = {
    "startup": Component(
        "runtime",
        "enabled",
        "manual",
        503,
        "Last boot started no application unit",
        "Restore activation and test the next start.",
    ),
    "profile": Component(
        "runtime",
        "production",
        "maintenance",
        503,
        "Runtime loaded a maintenance profile",
        "Select the serving profile and recheck writes.",
    ),
    "owner": Component(
        "storage",
        "worker",
        "archive",
        500,
        "Worker cannot create a receipt in its private directory",
        "Restore worker ownership without granting public write.",
    ),
    "environment": Component(
        "runtime",
        "injected",
        "absent",
        500,
        "Required endpoint variable was absent during initialization",
        "Restore the environment source and restart the application.",
    ),
    "backend": Component(
        "delivery",
        "orders",
        "retired",
        502,
        "Proxy selected a retired service alias",
        "Point the upstream alias to an active backend.",
        "orders-secondary",
    ),
    "app_port": Component(
        "runtime",
        "9000",
        "9001",
        502,
        "Application endpoint expects local port 9000 but the worker listens on 9001",
        "Align the worker port with its local service endpoint.",
    ),
    "library": Component(
        "runtime",
        "installed",
        "missing",
        503,
        "Loader cannot locate the required application library",
        "Restore the pinned dependency from the reviewed image.",
    ),
    "schedule": Component(
        "jobs",
        "daily",
        "paused",
        503,
        "Import watermark predates the scheduled refresh",
        "Enable the daily import and verify the next report.",
    ),
    "logging": Component(
        "jobs",
        "journal",
        "unwritable",
        500,
        "Required audit receipt failed to persist",
        "Select the journal or the approved private collector.",
        "collector",
    ),
    "container": Component(
        "runtime",
        "ready",
        "restarting",
        503,
        "Container exited repeatedly before the readiness probe",
        "Restore the reviewed entrypoint and check stable readiness.",
    ),
    "volume": Component(
        "storage",
        "ledger",
        "scratch",
        409,
        "Expected ledger generation absent after recreation",
        "Attach the persistent ledger and verify the original records.",
    ),
    "database": Component(
        "storage",
        "primary",
        "replica",
        503,
        "Write rejected by a read-only database endpoint",
        "Use the verified writable endpoint.",
        "writer-alias",
    ),
    "network": Component(
        "delivery",
        "private",
        "detached",
        503,
        "Application cannot reach the database network",
        "Reconnect the private application network.",
    ),
    "dns": Component(
        "delivery",
        "current",
        "stale",
        502,
        "Private resolver returns a retired address",
        "Correct the isolated record and confirm the current answer.",
    ),
    "tls": Component(
        "delivery",
        "valid",
        "expired",
        502,
        "Upstream certificate validity window has ended",
        "Select a trusted certificate covering the active name.",
        "renewed",
    ),
    "capacity": Component(
        "storage",
        "128",
        "0",
        507,
        "Receipt write needs four free fixture blocks",
        "Restore bounded headroom without deleting pending records.",
        "64",
    ),
    "dependency": Component(
        "runtime",
        "requires",
        "after-only",
        503,
        "Activation order exists but the required worker never starts",
        "Restore the activation dependency before cold startup.",
    ),
    "archive": Component(
        "jobs",
        "verified",
        "empty",
        503,
        "Backup job exited zero but the restore produced zero records",
        "Produce a complete archive and verify a fresh restore.",
    ),
    "quota": Component(
        "runtime",
        "500",
        "50",
        504,
        "Observed CPU budget misses the request deadline",
        "Use a reviewed CPU budget that meets the deadline.",
        "750",
    ),
    "generation": Component(
        "storage",
        "current",
        "previous",
        409,
        "Application and data generations disagree",
        "Align the application configuration with the restored generation.",
    ),
    "image": Component(
        "runtime",
        "stable",
        "obsolete",
        409,
        "Deployed build lacks the required transaction API",
        "Promote the tested image or compatible hotfix.",
        "hotfix",
    ),
    "pool": Component(
        "storage",
        "8",
        "1",
        504,
        "Pool cannot serve four simultaneous application workers",
        "Provide capacity for four workers within the reserved budget.",
        "4",
    ),
    "references": Component(
        "storage",
        "complete",
        "orphaned",
        409,
        "Migrated orders refer to absent parent rows",
        "Restore missing synthetic parents and recheck integrity.",
    ),
    "queue": Component(
        "jobs",
        "consuming",
        "blocked",
        503,
        "Downstream acknowledgements stopped at the queue",
        "Restore the consumer before replaying pending messages.",
    ),
}
PROBES = {
    "runtime": "Read unit and process events",
    "storage": "Read data and filesystem checks",
    "delivery": "Trace internal delivery",
    "jobs": "Inspect scheduled and background work",
}
OPTIONS = {
    k: tuple(sorted({v.healthy, v.fault, v.alternate} - {""})) for k, v in PARTS.items()
}
BASE = {k: v.healthy for k, v in PARTS.items()}
EXTRA = {"service": "stopped", "monitor": "process"}
LEVELS = ("beginner", "intermediate", "advanced")


@dataclass(frozen=True)
class Scenario:
    title: str
    category: str
    skill: str
    followup: str
    fields: tuple[str, ...]

    @property
    def cause(self):
        return (
            ". ".join(
                PARTS[k].signal
                if k in PARTS
                else {
                    "service": "Application unit stopped",
                    "monitor": "Process-only monitoring missed the failed write",
                }[k]
                for k in self.fields
            )
            + "."
        )

    @property
    def explanation(self):
        return " ".join(
            PARTS[k].repair
            if k in PARTS
            else {
                "service": "Start and enable the unit.",
                "monitor": "Restore a transaction probe.",
            }[k]
            for k in self.fields
        )

    @property
    def hints(self):
        field = next(k for k in self.fields if k in PARTS)
        part = PARTS[field]
        return (
            "Compare the read path with a new client transaction.",
            f"Investigate {part.probe} evidence. Preserve the original timeline.",
            PROBES[part.probe] + ". Compare the live result with the startup profile.",
            part.signal + ". Check for another failure after each change.",
            self.explanation
            + " Save the repair and verify transaction readback and visitor denial.",
        )


def scenario(title, category, skill, route, *fields):
    return Scenario(title, category, skill, route, fields)


# The original three cases keep their existing definitions, IDs and saved attempt format.
CASES = {
    "B02": scenario(
        "Missing startup activation", "systems", "linux.services", "linux/14", "startup"
    ),
    "B03": scenario(
        "Incorrect application configuration",
        "systems",
        "ops.config",
        "linux/7",
        "profile",
    ),
    "B04": scenario(
        "Wrong application directory ownership",
        "systems",
        "linux.access.effective",
        "linux/10",
        "owner",
    ),
    "B05": scenario(
        "Missing environment variable",
        "systems",
        "linux.shell",
        "linux/3",
        "environment",
    ),
    "B06": scenario(
        "Retired proxy upstream", "delivery", "web.proxy", "linux/28", "backend"
    ),
    "B07": scenario(
        "Incorrect application port",
        "delivery",
        "net.ip",
        "linux/25",
        "app_port",
    ),
    "B08": scenario(
        "Missing application dependency",
        "systems",
        "linux.packages",
        "linux/12",
        "library",
    ),
    "B09": scenario(
        "Paused scheduled import", "data", "linux.schedule", "linux/16", "schedule"
    ),
    "B10": scenario(
        "Incorrect application log destination",
        "data",
        "ops.logs",
        "linux/15",
        "logging",
    ),
    "I11": scenario(
        "Container restart loop", "systems", "app.containers", "linux/45", "container"
    ),
    "I12": scenario(
        "Ephemeral ledger", "data", "app.containers", "placements/compose", "volume"
    ),
    "I13": scenario(
        "Read-only database endpoint", "data", "db.diagnosis", "sql/34", "database"
    ),
    "I14": scenario(
        "Detached database network",
        "delivery",
        "app.containers",
        "network/46",
        "network",
    ),
    "I16": scenario("Stale private DNS", "delivery", "net.dns", "network/12", "dns"),
    "I17": scenario(
        "Expired internal TLS certificate", "delivery", "web.proxy", "linux/28", "tls"
    ),
    "I18": scenario(
        "Bounded filesystem full", "data", "storage.capacity", "linux/17", "capacity"
    ),
    "I19": scenario(
        "Missing activation dependency",
        "systems",
        "linux.services",
        "linux/14",
        "dependency",
    ),
    "I20": scenario(
        "False positive backup job",
        "data",
        "storage.restore",
        "placements/restore",
        "archive",
    ),
    "A21": scenario(
        "Configuration and environment drift",
        "systems",
        "ops.config",
        "linux/51",
        "profile",
        "environment",
    ),
    "A22": scenario(
        "CPU throttling", "systems", "linux.resources", "linux/39", "quota"
    ),
    "A23": scenario(
        "Recovery lost after restart",
        "systems",
        "linux.boot",
        "linux/37",
        "startup",
        "dependency",
    ),
    "A24": scenario(
        "False green monitor",
        "systems",
        "ops.monitor",
        "linux/35",
        "container",
        "monitor",
    ),
    "A25": scenario(
        "Inconsistent restore",
        "data",
        "db.restore",
        "placements/replay",
        "generation",
        "database",
    ),
    "A27": scenario(
        "Incompatible release", "delivery", "app.release", "linux/53", "image"
    ),
    "A28": scenario(
        "Exhausted connection pool", "data", "db.diagnosis", "placements/pool", "pool"
    ),
    "A29": scenario(
        "Orphaned migration rows", "data", "db.restore", "sql/45", "references"
    ),
    "A30": scenario(
        "Multi-service dependency outage",
        "delivery",
        "ops.incident",
        "linux/55",
        "network",
        "queue",
    ),
}
ROTATIONS = ("rotation", "systems", "delivery", "data")


def eligible(level, category):
    prefix = level[0].upper()
    return [
        k
        for k, spec in CASES.items()
        if k.startswith(prefix) and category in ("rotation", spec.category)
    ]


def choose(level, category, seed):
    choices = eligible(level, category)
    if category == "rotation":
        choices.append(None)
    return random.Random(seed + "-catalog").choice(choices)


def delta(code):
    return {k: PARTS[k].fault if k in PARTS else EXTRA[k] for k in CASES[code].fields}


def inspect(config, group):
    return " · ".join(
        f"{k}={config[k]}" + ("" if part.accepts(config[k]) else f" ({part.signal})")
        for k, part in PARTS.items()
        if part.probe == group
    )


def failure(config):
    for key, part in PARTS.items():
        if not part.accepts(config.get(key)):
            return part.status
    return None
