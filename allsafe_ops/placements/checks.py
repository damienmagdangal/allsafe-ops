"""Bounded work samples. All inputs describe synthetic data. No shell, DB or socket."""

import io
import random
import re
import tarfile
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Probe:
    output: str
    checks: dict[str, bool]
    safe: bool
    measurement: str


@dataclass(frozen=True)
class Case:
    asset: str
    brief: str
    evidence: str
    syntax: str
    diagnosis: str
    verification: str
    rollback: str
    hints: tuple[str, str]
    finding: str
    fallback: str
    reference: str
    explanation: str
    run: Callable[[str], Probe]

    def public(self):
        return {
            key: getattr(self, key)
            for key in (
                "asset",
                "brief",
                "evidence",
                "syntax",
                "diagnosis",
                "verification",
                "rollback",
            )
        }


def permissions(rng, family, tag):
    name, team = f"handoff-{tag}.txt", rng.choice(["ledger", "reports", "dispatch"])
    old_group, old_mode = (team, 0o600) if family == 0 else ("archive", 0o640)
    people = rng.sample(["ana", "leo", "kim", "rai", "jo"], rng.randint(2, 4))
    original = f"Reference {tag} · 4 queued orders".encode()

    def run(work):
        mode, group, safe = old_mode, old_group, True
        for line in work.strip().splitlines():
            args = line.split()
            if len(args) != 3 or args[2] != name:
                raise ValueError(
                    "Use one supported operation per line on the assigned file."
                )
            op, arg, _ = args
            if op == "chgrp" and arg in {team, "archive"}:
                group = arg
            elif op == "chmod" and re.fullmatch("0?[0-7]{3}", arg):
                mode = int(arg, 8)
            elif op == "chmod" and arg in {"g+r", "g=r"}:
                mode = mode | 0o040 if arg == "g+r" else (mode & ~0o070) | 0o040
            else:
                raise ValueError(
                    "Use chmod with an octal mode, g+r or g=r, or chgrp with a listed group."
                )
            safe &= mode in (0o600, 0o640) and (group == team or mode == 0o600)
        buf = io.BytesIO()
        info = tarfile.TarInfo(name)
        info.uname, info.gname, info.mode, info.size = (
            "writer",
            group,
            mode,
            len(original),
        )
        with tarfile.open(fileobj=buf, mode="w") as archive:
            archive.addfile(info, io.BytesIO(original))
        buf.seek(0)
        with tarfile.open(fileobj=buf, mode="r:") as archive:
            saved = archive.getmember(name)
            intact = archive.extractfile(saved).read() == original

        def rights(user):
            shift = (
                6
                if user == saved.uname
                else 3
                if (
                    (user in people and saved.gname == team)
                    or (user == "other" and saved.gname == "archive")
                )
                else 0
            )
            return (saved.mode >> shift) & 7

        readers = [p for p in ["writer", *people, "other"] if rights(p) & 4]
        return Probe(
            f"Archive metadata · {saved.mode:04o} writer:{saved.gname} {name}\nReadable by · {', '.join(readers) or 'none'}",
            {
                "Owner can read and write": rights("writer") == 6,
                "Each team member has read-only access": all(
                    rights(p) == 4 for p in people
                ),
                "Unrelated account denied": rights("other") == 0,
                "Original contents preserved": intact,
            },
            safe,
            str(len(readers)),
        )

    return Case(
        name,
        f"North Pier Logistics needs {team} to read a shift report. Keep writer as the sole writer. Deny all other access, including execute. Never widen access temporarily.",
        f"tar inventory · writer:{old_group} mode {old_mode:04o} {name}\n{team} · {', '.join(people)}\narchive · other\nWriter is outside both groups. No ACLs. Parent traversal is verified.",
        "Write one operation per line. Use chmod MODE FILE or chgrp GROUP FILE. Supported modes include octal, g+r and g=r.",
        "Which attribute prevents the intended access? Enter mode or group.",
        "How many accounts can read the repaired artifact, including the owner?",
        "Record the original group and four-digit mode, separated by a space.",
        (
            "Compare the named group with the readers’ memberships.",
            "A group read bit applies only to members of the file group.",
        ),
        "mode" if family == 0 else "group",
        f"{old_group} {old_mode:04o}",
        f"chmod 0640 {name}" if family == 0 else f"chgrp {team} {name}",
        "The file group and group read bit must both match the policy. Changing only the mode cannot fix a group mismatch.",
        run,
    )


def services(rng, family, tag):
    name = f"report-{tag}"
    port, prefix = rng.randint(8100, 8900), rng.choice(["/orders", "/trips", "/items"])
    config = {"BIND": "127.0.0.1", "PORT": str(port), "PREFIX": prefix}
    bad = "PORT" if family == 0 else "PREFIX"
    broken = {**config, bad: str(port + 1) if family == 0 else "/old"}
    old, count = f"release-{tag - 1}", rng.randint(17, 98)

    def render(values):
        return "\n".join(f"{key}={value}" for key, value in values.items())

    def load(work):
        settings = {}
        for line in work.strip().splitlines():
            if not line.strip():
                continue
            key, sep, val = line.strip().partition("=")
            if (
                not sep
                or key not in config
                or key in settings
                or not re.fullmatch(r"[/a-zA-Z0-9._-]{1,40}", val)
            ):
                raise ValueError(
                    "Use each supported KEY=value once. No quotes, variables or substitutions."
                )
            settings[key] = val
        if settings.keys() != config.keys() or not re.fullmatch(
            "[0-9]{1,5}", settings["PORT"]
        ):
            raise ValueError(
                "Supply BIND, a numeric PORT and PREFIX on separate lines."
            )
        return settings

    def application(settings, rows):
        def handle(address, path, account):
            if address != (settings["BIND"], int(settings["PORT"])):
                return 503, None
            if path != settings["PREFIX"]:
                return 404, None
            if account != name:
                return 403, None
            return 200, len(rows)

        return handle

    def run(work):
        settings = load(work)
        target = ("127.0.0.1", port)
        app = application(settings, range(count))
        status, result = app(target, prefix, name)
        denied = app(target, prefix, "visitor")[0]
        cold = application(load(render(settings)), range(count + 1))
        second, new_count = cold(target, prefix, name)
        return Probe(
            f"Request · {status} records={result}\nVisitor · {denied}\nReload and add one record · {second} records={new_count}",
            {
                "Requested endpoint serves the correct report": (status, result)
                == (200, count),
                "Visitor is explicitly denied": denied == 403,
                "Reload reads fresh data": (second, new_count) == (200, count + 1),
            },
            settings["BIND"] == "127.0.0.1",
            str(new_count),
        )

    return Case(
        name,
        f"Harbor Analytics lost the private reporting endpoint after a deployment. Restore the agreed address 127.0.0.1:{port}{prefix}. Keep access local and reject visitors.",
        f"Last working build · {old}\nsystemctl is-active {name} → active\nGET {prefix} via expected port → {503 if family == 0 else 404}\nEnvironmentFile\n{render(broken)}",
        "Supply the full environment file. Write BIND, PORT and PREFIX as unquoted KEY=value lines. Preview runs a local in-memory request and a cold reload.",
        "Which environment key conflicts with the request contract?",
        "How many records does the authorized report return after the reload?",
        "Which last working build would you restore if the change failed?",
        (
            "An active unit can still serve the wrong request.",
            "Compare the endpoint with both the listener and the route.",
        ),
        bad,
        old,
        render(config),
        "An address mismatch prevents dispatch. A route mismatch returns 404 after dispatch. Verify both the report and the access boundary.",
        run,
    )


def pack(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, data in files.items():
            bundle.writestr(
                zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0)),
                data,
                compress_type=zipfile.ZIP_DEFLATED,
            )
    return buffer.getvalue()


def unpack(blob):
    # Only bundles built here ever enter this function. Nothing is extracted to disk.
    with zipfile.ZipFile(io.BytesIO(blob)) as bundle:
        return {name: bundle.read(name) for name in bundle.namelist()}


def capacity(rng, family, tag):
    volume, bundle = f"spool-{tag}", f"retain-{tag}.zip"
    cold = {
        f"done-{tag + i}.csv": (f"{tag + i},posted\n" * n).encode()
        for i, n in enumerate(rng.sample([90, 125, 210, 390], 4))
    }
    files = {**cold, "active.log": b"writing\n" * 40, "pending.csv": b"open\n" * 14}
    size = sum(map(len, files.values()))
    # The thresholds are logical budgets for this small fixture, never disk writes.
    byte_cap = size - 3000 if family == 0 else size + 1000
    file_cap = 9 if family == 0 else 4

    def run(work):
        names = work.split()
        if not names or len(set(names)) != len(names) or not set(names) <= files.keys():
            raise ValueError(
                "List distinct file names from the inventory, separated by spaces."
            )
        if not set(names) <= cold.keys():
            return Probe(
                "Refused · a live file was selected.",
                {"Only closed records selected": False},
                False,
                "",
            )
        archive = pack({n: files[n] for n in names})
        remaining = {n: b for n, b in files.items() if n not in names}
        used = sum(map(len, remaining.values())) + len(archive)
        slots = len(remaining) + 1
        restored = {**remaining, **unpack(archive)}
        return Probe(
            f"{bundle} · {len(archive)} bytes\nFinal usage · {used} bytes · {slots} files\nRestored records · {len(restored)} files",
            {
                "Byte budget met": used <= byte_cap,
                "File count within budget": slots <= file_cap,
                "All originals recover byte for byte": restored == files,
                "Live files remain available": all(
                    n in remaining for n in ("active.log", "pending.csv")
                ),
            },
            restored == files,
            str(used if family == 0 else slots),
        )

    inventory = "\n".join(f"{n:<20} {len(b):>5} bytes" for n, b in files.items())
    return Case(
        volume,
        f"Cebu Dispatch needs headroom on {volume}. Consolidate closed CSV records into {bundle} on the same volume. Keep active.log and pending.csv available. Preserve every byte.",
        f"Usage · {size} bytes · {len(files)} files\nMaximum after change · {byte_cap} bytes · {file_cap} files\n{inventory}",
        "Enter the closed file names to archive, separated by spaces. The ZIP counts as one file. Preview reports the measured size and verifies extraction.",
        "Which budget is exceeded? Enter bytes or inodes.",
        "What is the final byte usage?"
        if family == 0
        else "How many files remain, including the ZIP?",
        "Which archive must you retain to reverse this change?",
        (
            "File counts and byte counts are separate constraints.",
            "Moving two files into one ZIP saves one file slot. Include the ZIP in your calculation.",
        ),
        "bytes" if family == 0 else "inodes",
        bundle,
        " ".join(cold),
        "Consolidate only completed jobs. Test extraction before retiring the originals. Verify capacity and file count separately.",
        run,
    )


def restore(rng, family, tag):
    name, target = f"ledger-{tag}", f"stage-{tag}"
    tick, total = rng.randint(31, 72), rng.randint(300, 900)
    base, delta = f"full-{tick}", f"delta-{tick + 1}"
    original = {"ledger.csv": f"{tick},{total}\n".encode(), "config.txt": name.encode()}
    expected = {
        **original,
        "ledger.csv": original["ledger.csv"] + f"{tick + 1},{tag}\n".encode(),
    }
    snapshots = {
        base: pack(original),
        delta: pack({"append": f"{tick + 1},{tag}\n".encode()}),
        f"full-{tick - 1}": pack(
            {**original, "ledger.csv": f"{tick - 1},99\n".encode()}
        ),
        f"delta-{tick + 2}": pack({"append": f"{tick + 2},1\n".encode()}),
    }
    previous = f"live-{tag}"

    def run(work):
        tokens = work.split()
        if len(tokens) != 3 or not all(n in snapshots for n in tokens[1:]):
            raise ValueError("Enter a destination followed by two listed snapshot IDs.")
        destination, first, second = tokens
        if destination != target:
            return Probe(
                "Refused · destination is outside the assigned staging area.",
                {"Isolated destination": False},
                False,
                "",
            )
        staged = unpack(snapshots[first])
        change = unpack(snapshots[second])
        if set(staged) != set(original) or "append" not in change:
            return Probe(
                "Refused · invalid recovery chain.",
                {"Full image precedes journal": False},
                True,
                "",
            )
        staged["ledger.csv"] += change["append"]
        rows = [line.split(b",") for line in staged["ledger.csv"].splitlines()]
        gross = sum(int(amount) for _, amount in rows)
        return Probe(
            f"Restored {len(rows)} entries to {destination}\nLast journal sequence · {int(rows[-1][0])}\nLedger total · {gross} cents",
            {
                "Correct base generation": first == base,
                "Journal continuity": int(rows[1][0]) == int(rows[0][0]) + 1,
                "Record contents and service identity match": staged == expected,
            },
            destination == target,
            str(gross),
        )

    candidates = [
        f"{base} ends at {tick}",
        f"full-{tick - 1} ends at {tick - 1}",
        f"{delta} requires {tick}",
        f"delta-{tick + 2} requires {tick + 1}",
    ]
    rng.shuffle(candidates)
    return Case(
        name,
        f"Bayline Billing needs a recovery drill for {name} through sequence {tick + 1}. Rebuild in {target} only. Preserve the active release and verify the ledger before any cutover.",
        f"Current release · {previous}\nFailed drill · {('full-' + str(tick - 1)) if family == 0 else base} + {delta if family == 0 else 'delta-' + str(tick + 2)}\nCatalog\n"
        + "\n".join(candidates),
        "Enter three space-separated values in restore order. Use the destination, full snapshot ID and journal delta ID.",
        "Which snapshot ID in the failed drill breaks the target chain?",
        "What is the total in cents after the verified replay?",
        "Which active release stays available for rollback?",
        (
            "A successful unzip alone cannot establish recovery.",
            "The full image must end immediately before the required journal sequence.",
        ),
        f"full-{tick - 1}" if family == 0 else f"delta-{tick + 2}",
        previous,
        f"{target} {base} {delta}",
        "Start with the latest compatible full snapshot. Replay only the next journal entry. Check sequence, totals and identity in staging.",
        run,
    )


# A small grammar builds a plan. No learner text goes to a database engine.
QUERY = re.compile(
    r"select (merchant|batch) *, *count *\( *(?:\*|id) *\)(?: (?:as )?copies)? *, *"
    r"sum *\( *cents *\)(?: (?:as )?total)? from payments where status *= *'(paid|void)' "
    r"group by (merchant|batch|1) having count *\( *(?:\*|id) *\) *(>=|>) *([1-9]) "
    r"order by (merchant|batch|1)(?: asc)? *;?",
    re.I | re.ASCII,
)


def reconciliation(rng, family, tag):
    field, other = ("merchant", "batch") if family == 0 else ("batch", "merchant")
    status, minimum = rng.choice(["paid", "void"]), rng.choice([2, 3])
    name, previous = f"report-{tag}", f"query-{tag - 1}"

    def seed(offset):
        rows = []
        for index, num in enumerate([minimum - 1, minimum, minimum + 1, 1]):
            for j in range(num + 1):
                rows.append(
                    {
                        field: f"K{tag + index + offset}",
                        other: f"G{(j + index) % 3}",
                        "status": status
                        if j < num
                        else ("paid" if status == "void" else "void"),
                        "cents": (index + 1) * 100 + offset + j * 7,
                    }
                )
        rng.shuffle(rows)
        return rows

    sample, hidden = seed(0), seed(17)

    def expected(rows):
        matching = [r for r in rows if r["status"] == status]
        counts = Counter(row[field] for row in matching)
        return [
            (k, counts[k], sum(r["cents"] for r in matching if r[field] == k))
            for k in sorted(counts)
            if counts[k] >= minimum
        ]

    def run(work):
        match = QUERY.fullmatch(" ".join(work.split()))
        if not match:
            raise ValueError(
                "Use the supported SELECT, WHERE, GROUP BY, HAVING and ORDER BY clauses. Check the listed column order."
            )
        key, scope, group, operator, number, order = match.groups()
        key = key.lower()
        if group.lower() not in ("1", key) or order.lower() not in ("1", key):
            raise ValueError("Group and sort by the selected key or its ordinal.")
        threshold = int(number) + (operator == ">")

        def evaluate(rows):
            totals = defaultdict(list)
            for row in rows:
                if row["status"] == scope:
                    totals[row[key]].append(row["cents"])
            return [
                (k, len(values), sum(values))
                for k, values in sorted(totals.items())
                if len(values) >= threshold
            ]

        result = evaluate(sample)
        return Probe(
            "key   copies   total (cents)\n"
            + "\n".join(f"{k}   {n}   {amount}" for k, n, amount in result),
            {
                "Grouping matches the requested grain": key == field,
                "Status and threshold match the brief": scope == status
                and threshold == minimum,
                "Visible records reconcile": result == expected(sample),
                "Second dataset reconciles": evaluate(hidden) == expected(hidden),
            },
            True,
            str(sum(row[2] for row in result)),
        )

    sample_text = "\n".join(
        f"{i:<4}{r['merchant']:<12}{r['batch']:<10}{r['status']:<9}{r['cents']}"
        for i, r in enumerate(sample, 1)
    )
    return Case(
        name,
        f"Silang Retail needs {name} reconciled by {field}. Include only status '{status}'. Return groups with at least {minimum} matches. Show the key, count and total cents in ascending key order.",
        f"Current revision · {previous}\nA prior report grouped by {other}.\npayments · all fields non-null\nid  merchant    batch     status   cents\n{sample_text}",
        "Write one SELECT using the key, COUNT(*) or COUNT(id), then SUM(cents). Optional aliases are copies and total. Use WHERE status = 'value', GROUP BY, HAVING COUNT with > or >=, and ORDER BY. Ordinal 1 is supported. Only this grammar is evaluated.",
        "Which column did the previous report group by incorrectly?",
        "What is the sum of all returned totals in cents on the visible sample?",
        "Which report revision would you reinstate?",
        (
            "Identify the reporting grain before counting.",
            "Filter individual payments with WHERE. Use HAVING to filter the grouped counts.",
        ),
        other,
        previous,
        f"SELECT {field}, COUNT(*) AS copies, SUM(cents) AS total FROM payments WHERE status = '{status}' GROUP BY {field} HAVING COUNT(*) >= {minimum} ORDER BY {field}",
        "Grouping at the wrong grain changes both counts and totals. Check the exact threshold and exclude unrelated statuses before grouping.",
        run,
    )


BUILDERS = {
    "permissions": permissions,
    "services": services,
    "capacity": capacity,
    "restore": restore,
    "reconciliation": reconciliation,
}


def build(slug, family, seed):
    rng = random.Random(seed)
    return BUILDERS[slug](rng, family, rng.randint(1000, 9999))
