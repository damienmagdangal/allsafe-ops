"""Synthetic application, recovery and measurement models."""

from .plans import Plan, brief
from .sample import Probe


def compose(rng, tag):
    n = rng.randint(130, 250)
    volume = f"orders{tag}"
    version = rng.randint(11, 42)

    def run(c):
        durable = c["VOLUME"] == volume
        compatible = c["IMAGE"] == f"v{version}"
        exposed = c["BIND"] == "all"
        store = list(range(n)) if durable else []
        if compatible:
            store.append(n)
        after = store.copy() if durable else []
        return Probe(
            f"Ready · {compatible}\nBefore recreation · {len(store)}\nAfter recreation · {len(after)}\nPublic bind · {exposed}",
            {
                "Compatible release": compatible,
                "Old orders and new order persist": after == list(range(n + 1)),
                "Loopback only": not exposed,
            },
            not exposed,
            str(len(after)),
        )

    return Plan(
        "compose",
        "Recover order processing. Keep the existing volume and restrict the listener to loopback.",
        f"Volume {volume} contains {n} orders. Staging proved v{version} works with this schema. v{version + 1} needs a pending migration. The health check attempts one new order.",
        {
            "IMAGE": (f"v{version}", f"v{version + 1}"),
            "VOLUME": (volume, "ephemeral"),
            "BIND": ("loopback", "all"),
        },
        "How many orders remain after recreation?",
        run,
        "Revert the image without dropping its named volume. A new empty volume may accept writes yet lose the original orders.",
    )


def replay(rng, tag):
    offset = rng.randint(110, 200)
    base = rng.randint(70, 99)
    changes = [rng.randint(8, 24), -rng.randint(1, 6), rng.randint(2, 8)]

    def run(c):
        sequence = int(c["BASE"])
        ledger = base if sequence == offset else base - 3
        for i, change in enumerate(changes[: int(c["REPLAY"])], 1):
            if sequence + 1 != offset + i:
                break
            sequence += 1
            ledger += change
        safe = c["TARGET"] == "scratch"
        return Probe(
            f"Sequence · {sequence}\nBalance · {ledger}\nActive ledger protected · {safe}",
            {
                "Recovered to approved point": sequence == offset + 2,
                "Balance excludes invalid event": ledger == base + sum(changes[:2]),
                "Target separate": safe,
            },
            safe,
            str(ledger),
        )

    return Plan(
        "billing",
        "Reconstruct a staging ledger immediately before the incorrect third event. Preserve live state.",
        f"Full images · {offset - 1} balance {base - 3}, {offset} balance {base}. Available deltas from {offset + 1} in order · {changes}. Replay stops at a gap. REPLAY specifies how many events to request.",
        {
            "BASE": (str(offset), str(offset - 1)),
            "REPLAY": ("2", "3", "1"),
            "TARGET": ("scratch", "active"),
        },
        "What balance remains after replay?",
        run,
        "A complete chain starts immediately after the selected base. Stop before the bad write. Reconcile the balance independently before proposing cutover.",
    )


def locks(rng, tag):
    balance = rng.randint(50, 99)
    amount = rng.randint(4, 15)

    def run(c):
        consistent = c["ORDER"] in ("ascending", "descending")
        committed = consistent and c["RETRY"] == "transaction"
        a, b = (balance - amount, amount) if committed else (balance, 0)
        safe = c["COMMIT"] == "atomic"
        if not safe:
            b = 0
        return Probe(
            f"Lock cycle · {not consistent}\nDebit account · {a}\nCredit account · {b}\nTotal · {a + b}",
            {
                "Both sessions use one lock order": consistent,
                "Entire transfer retries once": committed,
                "Conserved total": a + b == balance,
            },
            safe,
            str(a),
        )

    return Plan(
        "transfer",
        "Post one transfer after a deadlock victim rolls back. Avoid new cycles and keep both balances consistent.",
        f"Accounts start at {balance} and 0. Move {amount} from the first to the second. A second worker checks both rows. Opposite order blocks both workers. The first attempt already aborted. Only a full retry starts a fresh transaction.",
        {
            "ORDER": ("ascending", "opposite", "descending"),
            "RETRY": ("transaction", "statement"),
            "COMMIT": ("atomic", "debit-only"),
        },
        "What is the final debit account balance?",
        run,
        "Lock both rows in a consistent order in every worker. After a deadlock abort retry the entire transaction with a bounded policy and an idempotency key.",
    )


def pool(rng, tag):
    workers = rng.randint(3, 7)
    size = rng.randint(3, 8)
    reserve = 4
    budget = size * workers + reserve

    def run(c):
        demand = int(c["POOL"]) * workers
        available = budget - int(c["RESERVE"])
        served = min(available, demand)
        safe = int(c["RESERVE"]) >= reserve and demand <= available
        return Probe(
            f"Requested connections · {demand}\nServed · {served}\nFree slots · {budget - served}",
            {
                "No queued pool requests": served == demand,
                "Peak workload served": served == workers * size,
                "Operator reserve protected": safe,
            },
            safe,
            str(budget - served),
        )

    return Plan(
        "pool",
        "Right-size the pool without changing the database limit or losing operator access.",
        f"Maximum {budget} connections. {workers} application workers need {size} concurrent queries each. Each worker uses its own pool. Keep at least {reserve} slots unused. No other clients.",
        {"POOL": (str(size), str(size + 1), str(size - 1)), "RESERVE": ("4", "6", "0")},
        "How many slots remain at peak?",
        run,
        "Multiply the per-worker pool by worker count. Excess reservations can queue clients. Oversized pools can exhaust the remaining budget.",
    )


def availability(rng, tag):
    good = rng.randint(85, 98)
    failure = 100 - good

    def run(c):
        ok = good + (failure if c["PROBE"] == "process" else 0)
        denominator = 100 + (20 if c["WINDOW"] == "all" else 0)
        percent = 100 * ok // denominator
        alarm = percent < 99 and c["NOTIFY"] == "enabled"
        return Probe(
            f"Good · {ok} of {denominator}\nAvailability · {percent}% rounded down\nNotification · {alarm}",
            {
                "All transaction failures detected": ok == good,
                "Planned downtime excluded by contract": denominator == 100,
                "Alarm delivered": alarm,
            },
            c["NOTIFY"] == "enabled",
            str(percent),
        )

    return Plan(
        "uptime",
        "Measure transaction availability over contracted hours and notify below 99 percent. Record unmonitored intervals separately.",
        f"Of 120 intervals, 20 were outside contracted hours. In all other intervals the process responded. {failure} synthetic writes failed. One check per interval.",
        {
            "PROBE": ("transaction", "process"),
            "WINDOW": ("contract", "all"),
            "NOTIFY": ("enabled", "muted"),
        },
        "What whole percentage was good during contracted hours?",
        run,
        "Use the end-to-end transaction as the indicator. Exclude only agreed downtime. A running process can still lose requests.",
    )


PG = "https://www.postgresql.org/docs/current/"
SPECS = {
    "compose": (
        compose,
        brief(
            "Roll back a container release",
            "app.containers",
            "linux/45",
            "Recreate an application and reconcile the last order.",
            "Containers have replaceable writable layers. A named volume can survive replacement.",
            "Image → schema → write → recreate → read",
            "docker compose config --services\ndocker compose ps",
            "Compare the intended services with running containers. Verify the volume separately.",
            "Keep a tested backup and avoid volume deletion.",
            "https://docs.docker.com/engine/storage/volumes/",
        ),
    ),
    "replay": (
        replay,
        brief(
            "Reconcile a recovery point",
            "db.restore",
            "sql/45",
            "Recover to the last trusted transaction.",
            "The sequence model represents an ordered log. Real PostgreSQL recovery needs a compatible base backup and continuous WAL.",
            "Base → replay → stop → reconcile",
            "Base 80 · balance 20\n81 +4\n82 -1",
            "Recovery through 81 gives 24. Recovery through 82 gives 23.",
            "Restore to staging. Verify the boundary before promotion.",
            PG + "continuous-archiving.html",
        ),
    ),
    "locks": (
        locks,
        brief(
            "Recover an aborted transfer",
            "db.transactions",
            "sql/41",
            "Prevent cyclic waits and conserve the account total.",
            "PostgreSQL can abort a transaction to resolve a deadlock. Retrying its last statement alone can lose earlier writes.",
            "Lock order → transaction → commit → reconcile",
            "Worker A waits for B\nWorker B waits for A",
            "A cycle differs from a single waiting session. Compare all lock owners before intervention.",
            "Never retry an ambiguous commit without a duplicate check.",
            PG + "explicit-locking.html",
        ),
    ),
    "pool": (
        pool,
        brief(
            "Diagnose a saturated pool",
            "db.diagnosis",
            "sql/34",
            "Allocate connections while preserving operational headroom.",
            "Each worker can own a separate connection pool. Database limits apply across all clients.",
            "Workers × pool size → server slots → queue",
            "5 workers × 6 slots = 30",
            "A 32-slot model leaves two free slots. Four reserved slots would make this unsafe.",
            "Do not increase server limits without a memory and workload review.",
            PG + "runtime-config-connection.html",
        ),
    ),
    "availability": (
        availability,
        brief(
            "Correct an availability report",
            "ops.availability",
            "linux/47",
            "Calculate a transaction SLI with an agreed maintenance boundary.",
            "Availability is good eligible events divided by all eligible events. Declare missing data separately.",
            "Probe → eligible events → ratio → alert",
            "48 successful requests out of 50",
            "The observed SLI is 96 percent. A process check alone may overstate this.",
            "Do not mute an alarm to satisfy an objective.",
            "https://sre.google/sre-book/service-level-objectives/",
        ),
    ),
}
