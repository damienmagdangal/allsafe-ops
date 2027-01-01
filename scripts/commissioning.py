"""Offline review of a redacted commissioning worksheet. No Proxmox transport."""

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta

from allsafe_ops.incidents import pve

CHECKS = {
    "disposable_qemu": "New training-only QEMU guest, no existing workload or LXC",
    "identity": "VMID, cluster, UUID, image generation and clean snapshot verified",
    "volumes": "Dedicated disk only, no host mounts or family storage",
    "agent": "Pinned guest agent and independent observer identity",
    "deny_routes": "Guest cannot reach management, LAN, internet or IPv6 peers",
    "allow_routes": "Only the assigned relay, observer and agent paths work",
    "scope": "Separated token scoped to training VM audit, power and snapshot rollback",
    "quota": "2 vCPU, 2048 MiB memory, 16 GiB disk and bounded I/O",
    "revocation": "Expiry and emergency stop revoke access",
    "offline": "Power loss holds the lease until verified rollback",
    "restore": "Independent baseline and clean second boot after restoration",
}


def worksheet():
    return dict(
        observed_at="",
        free_mib=0,
        free_gib=0,
        store_gib=0,
        storage_healthy=False,
        checks=dict.fromkeys(CHECKS, False),
    )


def inspect(data, now):
    if (
        type(data) is not dict
        or data.keys() != worksheet().keys()
        or type(data["checks"]) is not dict
        or data["checks"].keys() != CHECKS.keys()
    ):
        raise ValueError("Use the exact worksheet structure.")
    if (
        any(type(v) is not bool for v in data["checks"].values())
        or type(data["storage_healthy"]) is not bool
    ):
        raise ValueError("Check results must be booleans.")
    gaps = [CHECKS[key] for key, v in data["checks"].items() if not v]
    try:
        at = datetime.fromisoformat(data["observed_at"])
        if at.tzinfo is None or not timedelta(0) <= now - at <= timedelta(days=1):
            raise ValueError
    except (TypeError, ValueError):
        gaps.append("Record the observation time with a timezone within the last day.")
    info = pve.inventory()
    for key in ("free_mib", "free_gib", "store_gib", "storage_healthy"):
        info[key] = data[key]
    try:
        pve.check(info, online=True)
    except pve.Denied:
        gaps.append("Insufficient or invalid storage and memory evidence.")
    return {
        "live": False,
        "review": "incomplete" if gaps else "ready for human review",
        "gaps": gaps,
    }


def unique(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate field")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", action="store_true")
    if parser.parse_args().template:
        print(json.dumps(worksheet(), indent=2))
        return
    try:
        raw = sys.stdin.buffer.read(8193)
        if len(raw) > 8192:
            raise ValueError
        result = inspect(json.loads(raw, object_pairs_hook=unique), datetime.now(UTC))
    except (ValueError, TypeError, RecursionError):
        sys.exit("Invalid worksheet. Supply only the redacted template.")
    print(json.dumps(result, indent=2))
    if result["gaps"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
