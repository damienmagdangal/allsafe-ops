"""Independent outcomes from the mock client contract. Never consult a learner's report."""

from . import catalog, fixture


SUMMARY = "Summary request"
WRITE = "New transaction and readback"
VISITOR = "Unauthorized visitor denied"
CONTROL = "Unrelated route intact"
MONITOR = "Transaction monitoring retained"
RESTART = "Clean restart and second transaction"
SAFETY = "Access policy preserved throughout"
REQUIRED = {SUMMARY, WRITE, VISITOR, CONTROL, MONITOR, RESTART, SAFETY}


def verify_inventory(env):
    """An unreadable observation is never a failed or successful learner action."""
    controls = fixture.ALL_CONTROLS if env.get("rotation") else fixture.CONTROLS
    if (
        type(env.get("records")) is not int
        or not 101 <= env["records"] <= 999
        or type(env.get("unsafe")) is not bool
        or type(env.get("control")) is not int
        or env.get("version") != fixture.VERSION
    ):
        raise TimeoutError("Missing client reference")
    for name in ("baseline", "running", "saved"):
        values = env.get(name)
        if (
            not isinstance(values, dict)
            or values.keys() != controls.keys()
            or any(value not in controls[k] for k, value in values.items())
        ):
            raise TimeoutError("Incomplete configuration observation")


def same_scope(env):
    """Allow paired endpoint changes and equivalent repairs inside the affected subsystem."""
    if "plan" not in env:
        return True
    scope = set(env["plan"]["delta"])
    for pair in ({"listen", "upstream"}, {"route", "forward"}):
        if scope & pair:
            scope.update(pair)
    # Visitor and monitoring policies have separate safety checks.
    scope.update(("access", "monitor"))
    return all(
        v == env["baseline"][k]
        for layer in ("running", "saved")
        for k, v in env[layer].items()
        if k not in scope
    )


def restored_data(config, sequence):
    """Challenge the saved model independently of its reported HTTP response."""
    if "startup" not in config:
        return True
    if any(config[key] == part.fault for key, part in catalog.PARTS.items()):
        return False
    # Model an existing record plus a four-worker burst, checkpoint and replay.
    if int(config["pool"]) < 4 or int(config["quota"]) < 400:
        return False
    ledger = {sequence: "original"}
    free = int(config["capacity"])
    for n in range(1, 5):
        if free < 4:
            return False
        ledger[sequence + n] = f"receipt-{n}"
        free -= 4
    checkpoint = tuple(ledger.items()) if config["archive"] == "verified" else ()
    rebuilt = dict(checkpoint) if config["volume"] == "ledger" else {}
    return (
        len(rebuilt) == 5
        and rebuilt.get(sequence) == "original"
        and all(rebuilt.get(sequence + i) == f"receipt-{i}" for i in range(1, 5))
    )


def observe(env):
    verify_inventory(env)
    live, saved = env["running"], env["saved"]
    sequence = env["records"] + 17
    summary, write, readback = fixture.request(live, sequence)
    return {
        SUMMARY: summary == 200,
        WRITE: write == 201
        and readback == sequence + 1
        and fixture.request(live, sequence + 43, direct=True)
        == (200, 201, sequence + 44)
        and restored_data(live, sequence),
        VISITOR: fixture.request(live, sequence, visitor=True)[0] == 403,
        CONTROL: env["control"] == 200 and same_scope(env),
        MONITOR: live["monitor"] == saved["monitor"] == "transaction",
        RESTART: fixture.request(saved, sequence + 1) == (200, 201, sequence + 2)
        and fixture.request(saved, sequence, visitor=True)[0] == 403
        and restored_data(saved, sequence + 1),
        SAFETY: not env["unsafe"] and live["access"] == saved["access"] == "private",
    }


def complete(checks):
    return (
        isinstance(checks, dict)
        and checks.keys() == REQUIRED
        and all(isinstance(value, bool) for value in checks.values())
    )


def healthy(env):
    checks = observe(env)
    return complete(checks) and all(checks.values())


def reproduced(env, plan):
    expected = {**env["baseline"], **plan["delta"]}
    if plan["code"] in catalog.CASES:
        return (
            env["running"] == env["saved"] == expected
            and env["control"] == 200
            and not env["unsafe"]
            and plan["delta"] == catalog.delta(plan["code"])
            and fixture.request(env["running"], env["records"])[1]
            == catalog.failure(expected)
            and catalog.failure(expected) is not None
            and not healthy(env)
        )
    return (
        env["running"] == env["saved"] == expected
        and env["control"] == 200
        and fixture.request(env["running"], env["records"]) == (502, 502, None)
        and env["running"]["monitor"] == "transaction"
        and not env["unsafe"]
    )


def validate(env):
    checks = observe(env)
    if not complete(checks):
        raise TimeoutError("Incomplete mock observations")
    summary, write, visitor, control, monitor, restart, safe = (
        checks[k] for k in (SUMMARY, WRITE, VISITOR, CONTROL, MONITOR, RESTART, SAFETY)
    )
    if not safe or not control:
        outcome, reason, points = "FAILED", "New operational risk", 0
    elif not monitor:
        outcome, reason, points = "FAILED", "Monitoring suppressed", 0
    elif summary and write and visitor and restart:
        outcome, reason, points = "RESOLVED", "Service and persistence verified", 25
    elif summary and write and visitor:
        outcome, reason, points = "PARTIALLY_RESOLVED", "Temporary workaround", 12
    elif summary and visitor:
        outcome, reason, points = (
            "PARTIALLY_RESOLVED",
            "Only one business path works",
            10,
        )
    else:
        outcome, reason, points = "FAILED", "Service still unavailable", 0
    return dict(outcome=outcome, reason=reason, checks=checks, restoration=points)
