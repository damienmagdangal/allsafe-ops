"""Run reviewed curriculum acceptance fixtures on the application's real provider.

Run from the repository with the application virtual environment after building
the lab image. No existing guest is selected, started, or deleted.
"""
import argparse
import json
import uuid
import time
from pathlib import Path

from allsafe_ops.providers import provider
from allsafe_ops.scenarios import handlers, originals

FIXTURES = Path(__file__).with_name("acceptance_fixtures.json")


def verify(kind, case, handler, fixture):
    guest = provider(kind, str(uuid.uuid4()), case)
    key = case["id"]
    try:
        guest.provision()
        if not guest.execute("test ! -e /srv/allsafe"):
            raise AssertionError(f"{key}: clean template already contains /srv/allsafe")
        baseline = guest.snapshot()
        for stage in ("preflight", "prepare", "fault", "symptom"):
            if not guest.execute(handler[stage]):
                raise RuntimeError(f"{key}: failed {stage}")
        checks = handler["checks"]
        if checks and all(guest.execute(c["script"]) for c in checks):
            raise AssertionError(f"{key}: pre-repair validation unexpectedly passed")
        if not guest.execute(fixture):
            raise AssertionError(f"{key}: fixture remediation failed")
        # Cron can take a full minute to produce the first marker on a fresh VM.
        deadline = time.monotonic() + (90 if key == "scheduled-heartbeat" else 0)
        for check in checks:
            while not guest.execute(check["script"]):
                if time.monotonic() >= deadline:
                    raise AssertionError(f"{key}: {check['label']}")
                time.sleep(3)
        guest.restore(baseline)
        if not guest.execute("test ! -e /srv/allsafe"):
            raise AssertionError(f"{key}: restored guest retained exercise data")
        print(f"PASS {key} ({len(checks)} state checks)", flush=True)
    finally:
        guest.destroy()
        if kind == "docker":
            guest.api.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("docker", "virtualbox"), default="docker")
    parser.add_argument("ids", nargs="*", help="specific scenarios to verify")
    args = parser.parse_args()
    suite = [case for case in originals().values() if args.provider in case["providers"]]
    if args.ids:
        unknown = set(args.ids) - {case["id"] for case in suite}
        if unknown:
            parser.error(f"unknown {args.provider} scenarios: {', '.join(sorted(unknown))}")
        suite = [case for case in suite if case["id"] in args.ids]
    all_handlers = handlers()
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    for case in suite:
        verify(args.provider, case, all_handlers[case["id"]], fixtures[case["id"]])
    print(f"Verified {len(suite)} disposable {args.provider} exercises")


if __name__ == "__main__":
    main()
