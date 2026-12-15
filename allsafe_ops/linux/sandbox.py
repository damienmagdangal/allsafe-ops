"""A small deterministic machine. All paths and processes are data in the learner's row."""

import json
import posixpath
import re
import shlex
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import HTTPException
from pydantic import Field

from ..security import Input

HELP = {
    "pwd": "Print the working directory.",
    "ls": "List names. Use -l for metadata, -i for inodes and -a for hidden files.",
    "cd": "Change directory.",
    "mkdir": "Create a directory. -p creates parents.",
    "touch": "Create an empty file.",
    "cat": "Read a file.",
    "cp": "Copy a file to a new path.",
    "mv": "Rename a file or directory.",
    "rm": "Remove a file. -r includes a directory tree.",
    "find": "Search a directory tree. Use -name with a quoted pattern.",
    "grep": "Search text. -i ignores case and -n prints line numbers.",
    "chmod": "Set octal access bits or add one symbolic class, such as g+r.",
    "chown": "Set user:group.",
    "id": "Show IDs and groups.",
    "groups": "List group memberships.",
    "ps": "Show PID, parent, state, CPU and memory.",
    "kill": "Send TERM to a simulated PID.",
    "systemctl": "Use status, start, stop or restart with ledger or postgresql.",
    "journalctl": "Read simulated journal events. -u filters by unit.",
    "df": "Show filesystem capacity. -i selects inodes.",
    "du": "Estimate space under a path.",
    "free": "Show memory in MiB.",
    "lsblk": "Show block devices.",
    "mount": "Mount /dev/vdb1 at /srv/data.",
    "findmnt": "List active mounts.",
    "ip": "Show address or route.",
    "ss": "Show listening services.",
    "dig": "Resolve a lab name. +short gives only the answer.",
    "crontab": "Use -l to list the schedule.",
    "hostname": "Identify this host.",
    "uname": "Use -r for kernel release and -m for machine.",
    "uptime": "Show operating time.",
    "echo": "Print words or redirect them to a file.",
    "ln": "Link two names. -s creates a symbolic link.",
    "history": "List previous commands.",
    "man": "Read command help.",
    "usermod": "Use -aG finance ana to append a group.",
    "repair": "Use repair cron to replace a relative command or repair config to restore the saved settings.",
    "check": "Verify service, permissions and schedule.",
    "evidence": "Read the lesson fixture.",
    "help": "Show commands. Use help followed by a name.",
}


class Entry(Input):
    command: str = Field(default="", max_length=512)
    reset: bool = False


def fresh(n):
    s = {
        "cwd": "/home/ana",
        "history": [],
        "files": {},
        "next": 100,
        "groups": ["staff"],
        "mount": n in (56, 57),
        "config": n not in (14, 30, 56, 57),
        "cron": "15 2 * * * report",
        "services": {"ledger": False, "postgresql": n != 55},
        "log": ["ledger: startup failed", "cron: report: not found"],
    }
    for name in [
        "/",
        "/home",
        "/home/ana",
        "/srv",
        "/srv/data",
        "/srv/finance",
        "/tmp",
        "/var",
        "/var/log",
        "/etc",
        "/etc/systemd",
        "/etc/systemd/system",
        "/proc",
        "/run",
        "/usr",
        "/usr/bin",
        "/opt",
        "/dev",
        "/sys",
    ]:
        add(s, name, "d")
    s["files"]["/srv/finance"].update(group="finance", owner="root", mode="700")
    for name, text in {
        "/etc/os-release": 'NAME="Ubuntu"\nVERSION_ID="24.04"',
        "/etc/fstab": "UUID=LAB-42 /srv/data ext4 defaults 0 2",
        "/etc/ledger.conf": "PORT=8080" if s["config"] else "PORT=bad",
        "/etc/systemd/system/ledger.service": "[Service]\nExecStart=/opt/ledger",
        "/var/log/app.log": "09:01 ERROR db\n09:02 OK api\n09:03 ERROR db",
        "/home/ana/note": "Review the Finance report.",
        "/etc/group": "staff:x:1000:ana\nfinance:x:1100:",
        "/usr/bin/report": "Lab report job",
    }.items():
        add(s, name, "-", text)
    add(s, "/home/ana/app.log", "l", "/var/log/app.log")
    return s


def add(s, name, kind, text=""):
    s["next"] += 1
    s["files"][name] = {
        "type": kind,
        "body": text,
        "mode": "755" if kind == "d" else "644",
        "owner": "ana",
        "group": "staff",
        "inode": s["next"],
    }


def run(s, cmd, unit=None):
    import fnmatch

    f = s["files"]

    def path(name):
        return "/" + posixpath.normpath(posixpath.join(s["cwd"], name)).lstrip("/")

    def read(name):
        obj = f[path(name)]
        if obj["type"] == "l":
            obj = f[path(obj["body"])]
        if obj["type"] != "-":
            raise ValueError("Is a directory")
        return obj["body"]

    if cmd in ("evidence", "example") and unit:
        return unit["evidence"]
    if unit and cmd in unit["command"].splitlines() and cmd.split()[0] not in HELP:
        return "Recorded example\n" + unit["evidence"]
    words = shlex.split(cmd)
    if not words:
        return ""
    op, *args = words
    if op == "sudo" and args:
        op, *args = args
    if op in ("help", "man"):
        return HELP.get(args[0], "No manual entry") if args else "  ".join(sorted(HELP))
    if op == "history":
        return "\n".join(x[0] for x in s["history"])
    if op == "pwd":
        return s["cwd"]
    if op == "hostname":
        return unit["ci"] if unit else "fin01"
    if op == "uname":
        return (
            "6.8.0-52-generic"
            if "-r" in args
            else "x86_64"
            if "-m" in args
            else "Linux"
        )
    if op == "uptime":
        return "09:10:00 up 12 days, 3:04, 1 user, load average: 0.18, 0.24, 0.21"
    flags = "".join(x[1:] for x in args if x.startswith("-"))
    names = [x for x in args if not x.startswith("-")]
    a = path(names[0] if names else ".")
    if op == "cd":
        a = a if names else "/home/ana"
        if f[a]["type"] != "d":
            raise ValueError("Not a directory")
        s["cwd"] = a
    elif op in ("ls", "find", "du"):
        if a not in f:
            raise KeyError
        items = sorted(k for k in f if k == a or k.startswith(a.rstrip("/") + "/"))
        if op == "du":
            return f"{sum(4 + len(f[k]['body']) // 1024 for k in items)}K\t{a}"
        if op == "find":
            pattern = args[args.index("-name") + 1] if "-name" in args else "*"
            return "\n".join(
                k for k in items if fnmatch.fnmatchcase(posixpath.basename(k), pattern)
            )

        def show(k):
            x = f[k]
            bits = "".join(
                c if int(x["mode"], 8) & (256 >> i) else "-"
                for i, c in enumerate("rwx" * 3)
            )
            return (
                (str(x["inode"]) + " " if "i" in flags else "")
                + (
                    f"{x['type']}{bits} {x['owner']} {x['group']} "
                    if "l" in flags
                    else ""
                )
                + posixpath.basename(k)
                + (" -> " + x["body"] if x["type"] == "l" else "")
            )

        if "d" in flags:
            return show(a)
        return "\n".join(
            show(k)
            for k in items
            if (k == a and f[k]["type"] != "d" or k != a and posixpath.dirname(k) == a)
            and ("a" in flags or not posixpath.basename(k).startswith("."))
        )
    elif op in ("touch", "mkdir", "echo", "cp", "mv", "ln"):
        if op == "echo" and ">" not in args:
            return " ".join(args)
        if op in ("cp", "mv", "ln") and len(names) != 2:
            raise ValueError("Expected a source and a destination")
        dest = path(names[-1])
        if op in ("cp", "mv", "ln") and dest in f and f[dest]["type"] == "d":
            dest = path(dest + "/" + posixpath.basename(a))
        if op == "mkdir" and "p" in flags:
            prefix = ""
            for part in dest.strip("/").split("/"):
                prefix += "/" + part
                if prefix not in f:
                    add(s, prefix, "d")
                if f[prefix]["type"] != "d":
                    raise ValueError("Not a directory")
            return ""
        if f[posixpath.dirname(dest)]["type"] != "d":
            raise ValueError("Not a directory")
        if dest in f and not (op == "touch" and f[dest]["type"] == "-"):
            raise ValueError("File exists. Choose a new path.")
        if op == "mkdir":
            add(s, dest, "d")
        elif op == "touch":
            if dest not in f:
                add(s, dest, "-")
        elif op == "echo":
            add(s, dest, "-", " ".join(args[: args.index(">")]))
        elif op == "mv":
            if a not in f:
                raise KeyError
            if (
                dest.startswith(a + "/")
                or s["cwd"] == a
                or s["cwd"].startswith(a + "/")
            ):
                raise ValueError("Directory busy")
            for k in list(f):
                if k == a or k.startswith(a + "/"):
                    f[dest + k[len(a) :]] = f.pop(k)
        elif op == "ln" and "s" in flags:
            add(s, dest, "l", a)
        elif op == "ln":
            if f[a]["type"] != "-":
                raise ValueError("Operation not permitted")
            f[dest] = f[a].copy()
        else:
            add(s, dest, "-", read(a))
    elif op == "rm":
        if (
            not names
            or a
            in (
                "/",
                "/etc",
                "/srv",
                "/srv/finance",
                "/etc/ledger.conf",
                "/etc/group",
                s["cwd"],
            )
            or s["cwd"].startswith(a + "/")
        ):
            raise ValueError("Protected lab path")
        if f[a]["type"] == "d" and "r" not in flags:
            raise ValueError("Is a directory")
        for k in list(f):
            if k == a or k.startswith(a + "/"):
                del f[k]
    elif op == "cat":
        return read(a)
    elif op == "grep":
        pattern, file = names
        return "\n".join(
            (str(i) + ":" if "n" in flags else "") + v
            for i, v in enumerate(read(file).splitlines(), 1)
            if (pattern.lower() in v.lower() if "i" in flags else pattern in v)
        )
    elif op in ("chmod", "chown"):
        spec, target = names
        obj = f[path(target)]
        for x in f.values():
            if x["inode"] != obj["inode"]:
                continue
            if op == "chown":
                owner, _, group = spec.partition(":")
                x.update(owner=owner or x["owner"], group=group or x["group"])
            elif re.fullmatch("[0-7]{3,4}", spec):
                x["mode"] = spec
            elif re.fullmatch("[ugo][+-][rwx]+", spec):
                val = int(x["mode"], 8)
                mask = sum({"r": 4, "w": 2, "x": 1}[c] for c in set(spec[2:])) << (
                    "ogu".index(spec[0]) * 3
                )
                x["mode"] = format(val | mask if spec[1] == "+" else val & ~mask, "03o")
            else:
                raise ValueError("Invalid mode")
    elif op == "usermod" and args == ["-aG", "finance", "ana"]:
        if "finance" not in s["groups"]:
            s["groups"].append("finance")
            f["/etc/group"]["body"] += "ana"
    elif op in ("id", "groups"):
        if args and args[0] != "ana":
            return "No such user"
        return (
            "uid=1000(ana) gid=1000(staff) groups=" if op == "id" else "ana : "
        ) + ",".join(s["groups"])
    elif op == "ps":
        return "PID PPID STAT %CPU RSS COMMAND\n1 0 S 0.1 9040 systemd\n" + "".join(
            f"{pid} 1 S 1.2 28672 {name}\n"
            for pid, name in enumerate(s["services"], 210)
            if s["services"][name]
        )
    elif op == "kill":
        pid = int(names[0])
        if pid not in (210, 211) or not s["services"][list(s["services"])[pid - 210]]:
            raise ValueError("No such process")
        return run(s, "systemctl stop " + list(s["services"])[pid - 210])
    elif op == "systemctl":
        action, name = names
        name = name.removesuffix(".service")
        svc = s["services"]
        if name not in svc:
            return "Unit not found."
        if action in ("start", "restart", "stop"):
            svc[name] = action != "stop" and (
                name == "postgresql" or svc["postgresql"] and s["config"]
            )
            if not svc["postgresql"]:
                svc["ledger"] = False
            s["log"].append(
                name
                + ": "
                + (
                    "stopped"
                    if action == "stop"
                    else "started"
                    if svc[name]
                    else "failed · check database and PORT"
                )
            )
        elif action != "status":
            raise ValueError("Unsupported action")
        return (
            name
            + ".service · Active: "
            + ("active (running)" if svc[name] else "inactive or failed")
        )
    elif op == "journalctl":
        return "\n".join(
            v for v in s["log"] if "-u" not in args or names[0].split(".")[0] in v
        )
    elif op == "mount":
        if names != ["/dev/vdb1", "/srv/data"]:
            raise ValueError("Unknown lab device or mount point")
        s["mount"] = True
    elif op == "findmnt":
        return "/ /dev/vda1 ext4 rw" + (
            "\n/srv/data /dev/vdb1 ext4 rw" if s["mount"] else ""
        )
    elif op == "lsblk":
        return "vda 20G\n└─vda1 20G /\nvdb 8G\n└─vdb1 8G " + (
            "/srv/data" if s["mount"] else ""
        )
    elif op == "df":
        return (
            "Inodes IUsed IFree IUse%\n/dev/vda1 1000 1000 0 100% /"
            if "i" in flags
            else "Size Used Avail Use%\n/dev/vda1 20G 8G 12G 40% /"
        ) + (
            "\n/dev/vdb1 8G 1G 7G 13% /srv/data"
            if s["mount"] and "i" not in flags
            else ""
        )
    elif op == "free":
        return "      total used free shared buff/cache available\nMem:   2048 1024  256     16        768       880"
    elif op == "ip":
        return (
            "default via 10.10.30.1 dev ens18"
            if "route" in args
            else "ens18 UP 10.10.30.25/24"
        )
    elif op == "ss":
        return "LISTEN 0 128 127.0.0.1:22" + (
            "\nLISTEN 0 128 127.0.0.1:8080" if s["services"]["ledger"] else ""
        )
    elif op == "dig":
        if "files.test" in args:
            return (
                "10.10.30.8"
                if "@10.10.30.53" in args
                else "no servers could be reached"
            )
        return "10.10.30.25" if "ledger.test" in args else "status: NXDOMAIN"
    elif op == "crontab":
        return s["cron"]
    elif op == "repair" and args == ["cron"]:
        s["cron"] = "15 2 * * * /usr/bin/report"
    elif op == "repair" and args == ["config"]:
        s["config"] = True
        f["/etc/ledger.conf"]["body"] = "PORT=8080"
    elif op == "check":
        if unit and unit["id"] in (56, 57):
            mounted = s["mount"]
            database = s["services"]["postgresql"]
            healthy = mounted and database and s["services"]["ledger"]
            return " · ".join(
                [
                    "mount OK" if mounted else "mount FAIL",
                    "database OK" if database else "database FAIL",
                    "HTTP 200" if healthy else "HTTP 502",
                ]
            )
        tests = {
            "ledger": s["services"]["ledger"],
            "group": "finance" in s["groups"],
            "directory": f["/srv/finance"]["mode"].lstrip("0") == "770"
            and f["/srv/finance"]["group"] == "finance",
            "job": "/" in s["cron"],
        }
        return "\n".join(k + (" OK" if v else " FAIL") for k, v in tests.items())
    else:
        return op + ": command not found in simulation. Try help."
    return ""


def session(db, uid, n, data, unit):
    row = db.execute(
        "SELECT state FROM linux_labs WHERE uid=? AND unit=?", (uid, n)
    ).fetchone()
    s = fresh(n) if data.reset or not row else json.loads(row[0])
    cmd = data.command.strip()
    if cmd:
        try:
            out = run(s, cmd, unit)
        except KeyError:
            out = "No such file or directory"
        except (ValueError, IndexError) as err:
            out = (
                str(err)
                if isinstance(err, ValueError) and "unpack" not in str(err)
                else "Check arguments. Use help."
            )
        s["history"] = (s["history"] + [[cmd, out[:4096]]])[-60:]
        s["log"] = s["log"][-80:]
    raw = json.dumps(s)
    if len(raw) > 300000:
        raise HTTPException(422, "Lab capacity reached. Reset this exercise.")
    db.execute("INSERT OR REPLACE INTO linux_labs VALUES(?,?,?)", (uid, n, raw))
    return {
        "cwd": s["cwd"],
        "history": s["history"],
        "files": s["files"],
        "mounted": s["mount"],
        "commands": HELP,
    }


class Schedule(Input):
    expression: str = Field(max_length=100)
    zone: str = Field(max_length=80)


def preview(data, start=None):
    try:
        zone = ZoneInfo(data.zone)
        fields = data.expression.split()
        if len(fields) != 5:
            raise ValueError

        def values(field, low, high):
            vals = set()
            for part in field.split(","):
                if not re.fullmatch(r"(\*|\d+(-\d+)?)(/\d+)?", part):
                    raise ValueError
                span, _, step = part.partition("/")
                if step and span.isdigit():
                    raise ValueError
                a, b = (
                    (low, high)
                    if span == "*"
                    else (int(span.split("-")[0]), int(span.split("-")[-1]))
                )
                if not low <= a <= b <= high:
                    raise ValueError
                vals.update(range(a, b + 1, int(step or 1)))
            return sorted(vals)

        minutes, hours, days, months, week = [
            values(f, *limit)
            for f, limit in zip(fields, [(0, 59), (0, 23), (1, 31), (1, 12), (0, 7)])
        ]
        week = {d % 7 for d in week}
        start = start or datetime.now(UTC)
        day = start.astimezone(zone).date()
        result = []
        for delta in range(366 * 16):
            date = day + timedelta(days=delta)
            dom, dow = date.day in days, date.isoweekday() % 7 in week
            both = fields[2].startswith("*") or fields[4].startswith("*")
            if date.month not in months or not (dom and dow if both else dom or dow):
                continue
            for h in hours:
                for m in minutes:
                    dt = datetime(date.year, date.month, date.day, h, m, tzinfo=zone)
                    utc = dt.astimezone(UTC)
                    if utc > start and utc.astimezone(zone) == dt:
                        result.append(dt.isoformat(timespec="minutes"))
                    if len(result) == 3:
                        return {
                            "next": result,
                            "meaning": f"Minute {fields[0]} of hour {fields[1]} · day {fields[2]} {'and' if both else 'or'} weekday {fields[4]} · month {fields[3]} · Sunday is 0 or 7.",
                        }
        raise ValueError
    except (ValueError, ZoneInfoNotFoundError, OverflowError):
        raise HTTPException(
            422,
            "Use five numeric cron fields, a possible date and a valid IANA time zone.",
        )
