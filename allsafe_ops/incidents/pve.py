"""Proxmox lifecycle contract and local API double. No network transport or credentials."""

import json
import os
import re
import secrets
from dataclasses import dataclass
from datetime import datetime
from time import monotonic

from . import fixture

NODE = "training-node"
VMID = 910001
ROOT = f"/nodes/{NODE}/qemu/{VMID}"
TASKS = f"/nodes/{NODE}/tasks"
PATHS = {
    "rollback": ROOT + "/snapshot/clean/rollback",
    "start": ROOT + "/status/start",
    "stop": ROOT + "/status/stop",
}
TIMEOUT = {"rollback": 300, "start": 180, "stop": 30}
# A reviewed, synthetic enrollment. No values come from the browser or Inventory.
ENROLLED = {
    "cluster": "training-only",
    "node": NODE,
    "pool": "disposable",
    "type": "qemu",
    "vmid": VMID,
    "uuid": "b425218a-f444-4938-b780-a77152b6fe12",
    "generation": 1,
    "purpose": "disposable-training",
    "image": "offline-v1",
    "snapshot": {"name": "clean", "revision": 1, "memory": False},
    "disks": ["training-store:vm-910001-disk-0"],
    "devices": [],
    "networks": [{"mac": "02:00:00:09:10:01", "bridge": "isolated", "firewall": True}],
    "uplinks": [],
    "host_addresses": [],
    "routes": [],
    "forwarding": False,
    "outbound": {"ipv4": "deny", "ipv6": "deny"},
    "inbound": ["gateway:ssh", "observer:service", "worker:agent"],
    "agent": "disposable-agent-v1",
    "api_scope": f"/vms/{VMID}",
    "rights": ["VM.Audit", "VM.PowerMgmt", "VM.Snapshot.Rollback"],
    "privilege_separation": True,
    "cpu": 2,
    "memory_mib": 2048,
    "disk_gib": 16,
    "io_mib_s": 20,
}


class Denied(Exception):
    """Only fixed reason codes may enter the audit log."""


def enabled():
    return os.getenv("ALLSAFE_OPS_PVE_MOCK") == "1"


def inventory():
    # Independent synthetic observations. Unknown or additional fields fail closed.
    return {
        "identity": json.loads(json.dumps(ENROLLED)),
        "token_valid": True,
        "policy_verified": True,
        "agent_ready": True,
        "canaries": {
            "gateway": True,
            "observer": True,
            "worker": True,
            "management": False,
            "lan": False,
            "internet": False,
            "ipv6": False,
        },
        "free_mib": 16384,
        "store_gib": 256,
        "free_gib": 160,
        "storage_healthy": True,
    }


def require(condition, reason):
    if not condition:
        raise Denied(reason)


def exact(left, right):
    # Reject type substitutions such as True for enrollment generation 1.
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def check(info, online=False):
    template = inventory()
    require(isinstance(info, dict) and info.keys() == template.keys(), "inventory")
    require(exact(info["identity"], ENROLLED), "identity")
    require(
        info["token_valid"] is True and info["policy_verified"] is True, "authorization"
    )
    require(exact(info["canaries"], template["canaries"]), "isolation")
    if online:
        require(info["agent_ready"] is True, "agent")
    require(
        all(
            type(info[k]) is int and info[k] > 0
            for k in ("free_mib", "free_gib", "store_gib")
        ),
        "capacity",
    )
    # One guest, additional control services, template and rollback growth.
    require(
        info["storage_healthy"] is True
        and info["free_mib"] >= 8192 + 2048 + 2048
        and info["free_gib"] <= info["store_gib"]
        and 5 * (info["free_gib"] - (3 * 16 + 8)) >= info["store_gib"],
        "capacity",
    )


@dataclass(frozen=True)
class Fence:
    incident: str
    generation: int


class MockAPI:
    """In-process responses for a fixed subset of the PVE JSON API."""

    def __init__(self, db):
        self.db = db
        self.tasks = {}

    def get(self, path):
        row = self.db.execute("SELECT * FROM lab_device WHERE slot=1").fetchone()
        require(row and row["online"], "offline")
        if path == ROOT + "/config":
            try:
                return {"data": json.loads(row["inventory"])}
            except ValueError as exc:
                raise Denied("inventory") from exc
        if path == ROOT + "/status/current":
            return {"data": {"status": row["power"]}}
        require(path in self.tasks, "route")
        return {"data": self.tasks.pop(path)}

    def attest(self, nonce):
        # Model an agent reply bound to the current lease. No real certificates.
        row = self.db.execute(
            "SELECT generation FROM lab_leases WHERE released IS NULL"
        ).fetchone()
        info = self.get(ROOT + "/config")["data"]
        require(info["agent_ready"] is True and row, "agent")
        return {
            "data": {
                "challenge": nonce,
                "generation": row["generation"],
                "agent": info["identity"]["agent"],
                "uuid": info["identity"]["uuid"],
            }
        }

    def post(self, path):
        require(path in PATHS.values(), "route")
        power = self.get(ROOT + "/status/current")["data"]["status"]
        if path == PATHS["rollback"]:
            require(power == "stopped", "power")
        else:
            target = "running" if path == PATHS["start"] else "stopped"
            require(power != target, "power")
            self.db.execute("UPDATE lab_device SET power=? WHERE slot=1", (target,))
        task = "UPID:" + NODE + ":" + secrets.token_hex(16)
        self.tasks[f"{TASKS}/{task}/status"] = {
            "upid": task,
            "status": "stopped",
            "exitstatus": "OK",
        }
        return {"data": task}


class Adapter:
    def __init__(self, db, fence, stamp):
        self.db = db
        self.fence = fence
        self.stamp = stamp
        self.api = MockAPI(db)

    def log(self, operation, result="verified", task=None):
        self.db.execute(
            "INSERT INTO lab_actions(generation,at,operation,result,task) VALUES(?,?,?,?,?)",
            (self.fence.generation, self.stamp, operation, result, task),
        )

    def request(self, method, value):
        try:
            reply = method(value)
            return reply["data"]
        except (TimeoutError, OSError, TypeError, ValueError, KeyError) as exc:
            raise Denied("unconfirmed") from exc

    def guard(self, *, cleanup=False, agent=False):
        start = monotonic()
        require(enabled(), "disabled")
        row = self.db.execute(
            """SELECT * FROM lab_leases WHERE incident=? AND generation=?
                            AND released IS NULL""",
            (self.fence.incident, self.fence.generation),
        ).fetchone()
        require(row is not None, "fence")
        require(
            not self.db.execute("SELECT killed FROM settings").fetchone()[0], "stopped"
        )
        if not cleanup:
            require(row["state"] in ("PREPARING", "ACTIVE"), "fence")
            require(
                datetime.fromisoformat(self.stamp)
                < datetime.fromisoformat(row["expires"]),
                "expired",
            )
        info = self.request(self.api.get, ROOT + "/config")
        check(info, agent)
        status = self.request(self.api.get, ROOT + "/status/current")
        require(isinstance(status, dict), "power")
        power = status.get("status")
        require(
            power in ("running", "stopped") and (not agent or power == "running"),
            "power",
        )
        if agent:
            nonce = secrets.token_hex(16)
            proof = self.request(self.api.attest, nonce)
            require(
                exact(
                    proof,
                    {
                        "challenge": nonce,
                        "generation": self.fence.generation,
                        "agent": ENROLLED["agent"],
                        "uuid": ENROLLED["uuid"],
                    },
                ),
                "agent",
            )
        require(monotonic() - start <= 5, "timeout")
        return power

    def lifecycle(self, operation, *, cleanup=False):
        require(operation in PATHS, "route")
        power = self.guard(cleanup=cleanup)
        require(power == ("running" if operation == "stop" else "stopped"), "power")
        start = monotonic()
        task = self.request(self.api.post, PATHS[operation])
        require(
            isinstance(task, str)
            and re.fullmatch(rf"UPID:{NODE}:[0-9a-f]{{32}}", task)
            and not self.db.execute(
                "SELECT 1 FROM lab_actions WHERE task=?", (task,)
            ).fetchone(),
            "task",
        )
        self.log(operation, "dispatched", task)
        result = self.request(self.api.get, f"{TASKS}/{task}/status")
        require(monotonic() - start <= TIMEOUT[operation], "timeout")
        require(
            result == {"upid": task, "status": "stopped", "exitstatus": "OK"}, "task"
        )
        expected = "running" if operation == "start" else "stopped"
        require(
            self.guard(cleanup=cleanup, agent=expected == "running") == expected,
            "power",
        )
        self.log(operation)

    def fault(self, env, difficulty, plan):
        # The only fault protocol. No text, paths, generic exec or learner-chosen IDs.
        start = monotonic()
        self.guard(agent=True)
        require(fixture.approved(env, difficulty, plan), "plan")
        require(
            env["running"] == env["saved"] == env["baseline"] and "plan" not in env,
            "precondition",
        )
        fixture.apply(env, plan)
        require(monotonic() - start <= 30, "timeout")
        self.guard(agent=True)
        self.log("apply")
