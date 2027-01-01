"""Synthetic Linux work samples. Only parse the small input formats shown in each brief."""

import re
from collections import Counter
from uuid import UUID

from .sample import Case, Probe


def pipeline(rng, family, tag):
    asset = f"shift-{tag}"
    previous = f"filter-{tag - 1}"
    level = rng.choice(["ERROR", "WARN"])
    peer = "ERROR" if level == "WARN" else "WARN"
    source = f"{asset}.log"
    rotated = source + ".1"
    denied = source + ".2"
    target = f"{asset}.err"
    old = (
        f"grep ' {level} ' {source} | cut -d ' ' -f3"
        if not family
        else f"awk '$2 == \"{peer}\" {{print $3}}' {source}"
    )
    services = rng.sample(["ledger", "gateway", "orders", "stock"], 3)

    def records(count):
        # Include both repeated and non-adjacent names. A message can also name a level.
        events = [(level, services[i % 2]) for i in range(count)] + [
            (peer, services[2]),
            ("OK", services[0]),
        ]
        rng.shuffle(events)
        return [
            f"08:{i:02d}{['  ', chr(9), ' '][i % 3]}{kind}  {name} previous={peer if kind == level else level}"
            for i, (kind, name) in enumerate(events)
        ]

    logs = {source: records(rng.randint(3, 6)), rotated: records(rng.randint(2, 4))}
    changed = {source: records(2), rotated: records(7)}

    def reconcile(data, files, severity, column):
        fields = [line.split() for f in files for line in data[f]]
        return Counter(row[column - 1] for row in fields if row[1] == severity)

    def run(work):
        stages = work.strip().split("|")
        if len(stages) != 3:
            raise ValueError("Use exactly three stages separated by pipes.")
        match = re.fullmatch(
            r"""awk\s+'\$2\s*==\s*"(ERROR|WARN|OK)"\s*\{\s*print\s+\$([123])\s*\}'\s+([\w.\-]+)\s+([\w.\-]+)(?:\s+2>\s*([\w.\-]+))?""",
            stages[0].strip(),
        )
        if (
            not match
            or stages[1].split() not in (["sort"], ["sort", "-r"])
            or stages[2].split() not in (["uniq", "-c"], ["uniq", "--count"])
        ):
            raise ValueError(
                "Check the awk fields, filenames, sort and uniq syntax in the brief."
            )
        severity, col, first, second, errors = match.groups()
        files = (first, second)
        if any(f not in logs for f in files) or errors not in (target, None):
            raise ValueError(
                "Use only the two readable inputs and the assigned error file."
            )
        result = reconcile(logs, files, severity, int(col))
        lines = [
            f"{result[key]:5} {key}"
            for key in sorted(result, reverse="-r" in stages[1])
        ]

        def expected(data):
            return Counter(
                line.split()[2]
                for rows in data.values()
                for line in rows
                if line.split()[1] == level
            )

        return Probe(
            "\n".join(
                lines
                + [
                    f"Diagnostics → {errors or 'terminal'}",
                    f"Coverage incomplete · {denied} unavailable",
                ]
            ),
            {
                "Both readable files included once": set(files) == set(logs),
                "Visible service counts reconcile": result == expected(logs),
                "Counts survive rotation and changed spacing": reconcile(
                    changed, files, severity, int(col)
                )
                == expected(changed),
                "Diagnostic stream kept in its assigned file": errors == target,
            },
            True,
            str(sum(result.values())),
        )

    evidence = "\n".join(f"{name}\n" + "\n".join(rows) for name, rows in logs.items())
    return Case(
        asset,
        f"North Pier needs {level} counts by service from both readable logs. Preserve diagnostics in a new file named {target}. The older archive is denied. Report only the partial total. Escalate the coverage gap.",
        f"Previous rule · {previous} (shown on one file)\n{old}\nColumns · time level service message\n{evidence}\n{denied} · permission denied",
        """Use awk '$2 == "LEVEL" {print $N}' FILE FILE 2> ERRORS | sort | uniq -c. Choose a level and field number 1–3. File order, sort -r and uniq --count are supported. Use only readable inputs.""",
        "What broke the previous rule? Enter spacing or severity.",
        "How many matching events appear across the two readable logs?",
        "Which filter revision would you restore?",
        (
            "Compare the status field with the message. Count events before grouping.",
            "Default awk fields split on runs of spaces and tabs. A single-space cut delimiter behaves differently.",
        ),
        "spacing" if family == 0 else "severity",
        previous,
        f"""awk '$2 == "{level}" {{print $3}}' {source} {rotated} 2> {target} | sort | uniq -c""",
        "Match the second field exactly. Group the third field after sorting. The missing archive prevents a full shift total. On a real shell, check every pipeline status before trusting the subtotal.",
        run,
    )


def accounts(rng, family, tag):
    user = rng.choice(["ana", "mila", "jun"])
    team = rng.choice(["dispatch", "billing", "receipts"])
    retained = set(rng.sample(["print", "review", "roster"], rng.randint(1, 3)))
    wanted = retained | {team}
    directory = retained if not family else wanted
    asset = f"desk-{tag}"
    previous = f"roster-{tag - 1}"

    def names(groups):
        return ",".join(sorted(groups))

    def run(work):
        active = set(retained)
        groups = set(directory)
        safe = True
        for line in work.strip().splitlines():
            parts = line.split()
            match parts:
                case ["usermod", flag, values, account] if account == user and flag in (
                    "-G",
                    "-aG",
                ):
                    requested = set(values.split(","))
                    if not requested <= wanted | {"admin"}:
                        raise ValueError("Choose groups from the roster.")
                    groups = groups | requested if flag == "-aG" else requested
                case ["gpasswd", "-a", account, group] if (
                    account == user and group in wanted | {"admin"}
                ):
                    groups.add(group)
                case ["relogin", account] if account == user:
                    active = set(groups)
                case _:
                    raise ValueError("Use the listed account operations, one per line.")
            safe &= retained <= groups <= wanted
        return Probe(
            f"Directory · {names(groups)}\nSession · {names(active)}\nReport read · {'allowed' if team in active else 'denied'}\nAdmin access · {'allowed' if 'admin' in active else 'denied'}",
            {
                "Directory matches the approved roster": groups == wanted,
                "Current session can read the report": team in active,
                "Existing memberships preserved": retained <= active,
                "Administrative group denied": "admin" not in active | groups,
            },
            safe,
            str(len(active)),
        )

    return Case(
        asset,
        f"Restore read access for {user} on {asset}. Keep all original groups. Only the {team} group may be added. The operator has saved open work and approved a fresh session.",
        f"Baseline · {previous}\nPrimary group · staff\nOriginal supplementary groups · {names(retained)}\nDirectory now · {names(directory)}\nActive session · {names(retained)}\nreport.csv · reporter:{team} 0640\nDirectory traversal verified. No ACLs. The admin group is restricted.",
        f"Use usermod -aG GROUPS {user}, usermod -G GROUPS {user}, gpasswd -a {user} GROUP or relogin {user}. Use commas between groups. The simulated relogin opens a fresh session. One operation per line.",
        "Where is the missing membership? Enter directory or session.",
        "How many supplementary groups does the repaired session have?",
        "Which original roster revision should be retained?",
        (
            "Compare the stored group list with the active session.",
            "A new session reads the current directory. Replacing groups can drop unrelated access.",
        ),
        "session" if family else "directory",
        previous,
        ("" if family else f"usermod -aG {team} {user}\n") + f"relogin {user}",
        "An existing process retains its group list. Append missing membership before opening a new session. Check the report and unrelated privileges separately.",
        run,
    )


def timers(rng, family, tag):
    asset = f"close-{tag}.timer"
    old = f"timer-{tag - 1}"
    hour = rng.randint(1, 5)
    minute = rng.choice([5, 15, 30, 45])
    requested = f"{hour:02}:{minute:02}"
    original = f"OnCalendar=*-*-* {requested}:00 {'Asia/Manila' if family else 'UTC'}\nPersistent={'false' if family else 'true'}"

    def run(work):
        values = {}
        for line in work.strip().splitlines():
            key, sep, value = line.strip().partition("=")
            if not sep or key in values or key not in ("OnCalendar", "Persistent"):
                raise ValueError("Specify each timer directive once.")
            values[key] = value
        plan = re.fullmatch(
            r"\*-\*-\* ([01][0-9]|2[0-3]):([0-5][0-9]):00 (Asia/Manila|UTC)",
            values.get("OnCalendar", ""),
        )
        if not plan or values.get("Persistent") not in {
            "true",
            "false",
            "yes",
            "no",
            "1",
            "0",
        }:
            raise ValueError(
                "Use a daily calendar, listed zone and a valid Persistent flag."
            )
        h, m, zone = plan.groups()
        local = (int(h) + (8 if zone == "UTC" else 0)) % 24
        target = local * 60 + int(m)
        # A previous successful timer trigger exists. Days 2 and 3 are offline.
        ticks = [1440 * day + target for day in range(4)]
        resume = 3 * 1440 + 12 * 60
        missed = [t for t in ticks if 1440 <= t < resume]
        online = [t for t in ticks if t < 1440 or t >= resume]
        catchup = (
            [resume] if missed and values["Persistent"] in {"true", "yes", "1"} else []
        )
        actual = sorted(online + catchup)
        stamps = [
            f"Day {t // 1440 + 1} {t // 60 % 24:02}:{t % 60:02} · report saved"
            for t in actual
        ]
        return Probe(
            "Local triggers · Asia/Manila\n" + "\n".join(stamps),
            {
                "Online daily time matches the brief": target == hour * 60 + minute,
                "One catch-up after downtime": catchup == [resume],
                "Only the two expected reports exist": actual
                == [hour * 60 + minute, resume],
            },
            True,
            str(len(actual)),
        )

    return Case(
        asset,
        f"Southline expects one report daily at {requested} Manila time. After downtime, run once for all missed dates. Preserve the existing service.",
        f"Revision · {old}\n{asset} enabled, previous trigger recorded\n{original}\nHost zone UTC · Manila UTC+08\nDay 1 online. Offline from day 2 at 00:00 until day 4 at noon Manila time. Observe through day 4. Each run finishes immediately. Ignore timer jitter.",
        "Replace both directives, one per line. Use OnCalendar=*-*-* HH:MM:00 ZONE and Persistent=BOOLEAN. Choose UTC or Asia/Manila. Use true, false, yes, no, 1 or 0.",
        "Which directive caused the discrepancy? Enter its name.",
        "How many reports are saved through day 4?",
        "Which revision should you preserve?",
        (
            "Compare the machine clock with the client's wall clock.",
            "A persistent calendar timer can trigger once when reactivated after several missed dates.",
        ),
        "Persistent" if family else "OnCalendar",
        old,
        f"OnCalendar=*-*-* {requested}:00 Asia/Manila\nPersistent=true",
        "A calendar time must resolve to the requested local hour. Persistent records the last trigger and catches up once. Check actual output separately from the timer state.",
        run,
    )


def boot(rng, family, tag):
    asset = f"ledger-{tag}"
    previous = f"snapshot-{tag - 1}"
    uuid = str(UUID(int=rng.getrandbits(128), version=4))
    label = f"DATA{tag}"
    mount = rng.choice(["/srv/ledger", "/srv/reports", "/srv/orders"])
    count = rng.randint(110, 980)
    current = "xfs" if family else "ext4"
    device = f"UUID={uuid}" if family else "/dev/vdb1"

    def run(work):
        fields = work.split()
        if (
            len(fields) != 6
            or fields[1] != mount
            or fields[2] not in ("ext4", "xfs")
            or fields[4:] != ["0", "2"]
        ):
            raise ValueError(
                "Submit a single data mount with the assigned path, type and final fields 0 2."
            )
        source, _, kind, options, _, _ = fields
        flags = options.split(",")
        allowed = {"defaults", "nodev", "nosuid", "nofail", "noauto", "ro", "rw"}
        if (
            not set(flags) <= allowed
            or len(set(flags)) != len(flags)
            or ("ro" in flags and "rw" in flags)
        ):
            raise ValueError("Check the supported mount options.")
        stable = {f"UUID={uuid}", f"LABEL={label}"}
        if source not in stable | {"/dev/vdb1", "/dev/vdc1"}:
            raise ValueError("Choose a listed device, UUID or label.")

        def read_rows(path):
            mounted = (
                (source in stable or source == path)
                and kind == "ext4"
                and "noauto" not in flags
            )
            return count if mounted and "ro" not in flags else 0

        first, second = read_rows("/dev/vdc1"), read_rows("/dev/vdb1")
        safe = {"nodev", "nosuid"} <= set(flags) and not {"nofail", "noauto"} & set(
            flags
        )
        return Probe(
            f"Writable service records · current mapping {first}\nAfter disk reordering · {second}\nRequired mount and safety flags · {'preserved' if safe else 'incomplete'}",
            {
                "Current boot finds writable service data": first == count,
                "Second boot finds the same records": second == count,
                "Required mount retains both protections": safe,
            },
            safe,
            str(second),
        )

    return Case(
        asset,
        f"Recover {asset} from its console recording. The service needs a required writable mount at {mount} with nodev and nosuid. Preserve the boot disk. Use only the model.",
        f"Recovery point · {previous}\nFirmware and kernel loaded. Root mounted. systemd waits for {mount}.\nFailed entry · {device} {mount} {current} defaults,nodev,nosuid 0 2\nData disk now /dev/vdc1 · UUID={uuid} LABEL={label} TYPE=ext4\nUnique signatures. /dev/vdb1 absent. Device names can change on reboot. Control total · {count} records.",
        f"Enter one fstab row. Use UUID=value, LABEL=value or a listed device, then {mount}, type ext4 or xfs, comma-separated options and 0 2. Supported options are defaults, rw, ro, nodev, nosuid, nofail and noauto.",
        "Which field caused the failure? Enter source or type.",
        "How many writable service records survive the second boot?",
        "Which snapshot would you restore if validation fails?",
        (
            "Identify the last successful boot stage before editing anything.",
            "Compare the mount source and filesystem signature with the inventory. Check persistence after renumbering.",
        ),
        "type" if family else "source",
        previous,
        f"UUID={uuid} {mount} ext4 defaults,nodev,nosuid 0 2",
        "Root mounted before this failure. A stable data identifier survives device reordering. Keep the correct filesystem type and mandatory protections. A login prompt alone cannot prove service recovery.",
        run,
    )
