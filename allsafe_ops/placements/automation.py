"""Policy decisions, shell exit semantics and repeatable configuration models."""

from ipaddress import ip_address, ip_network

from .plans import Plan, brief
from .sample import Probe


def policy(rng, tag):
    base = rng.choice([0, 64, 128, 192])
    prefix = f"192.0.2.{base}"
    count = rng.randint(3, 10)
    staff = [base + 1, base + 30, *rng.sample(range(base + 2, base + 30), count - 2)]

    def run(c):
        network = ip_network(c["SOURCE"])

        def allowed(n, via):
            return ip_address(f"192.0.2.{n}") in network and c["PATH"] in ("any", via)

        reached = sum(allowed(n, "vpn") for n in staff)
        isolated = not allowed(base + 33, "vpn") and not allowed(base + 1, "public")
        emergency = c["CONSOLE"] == "retain"
        return Probe(
            f"Approved VPN sessions · {reached}\nNegative controls denied · {isolated}\nConsole recovery · {emergency}",
            {
                "All approved clients reach management": reached == count,
                "Adjacent subnet and public path denied": isolated,
                "Fallback retained": emergency,
            },
            isolated and emergency,
            str(reached),
        )

    return Plan(
        "boundary",
        "Allow the assigned VPN subnet only. Refuse the adjacent subnet and the public path. Preserve recovery access.",
        f"Management pool starts at {prefix}. The block contains 32 IPv4 addresses. {count} operators include the first and last usable addresses. Test the first address over a public path too. All other traffic defaults to deny.",
        {
            "SOURCE": (prefix + "/27", prefix + "/26", prefix + "/28"),
            "PATH": ("vpn", "any"),
            "CONSOLE": ("retain", "remove"),
        },
        "How many approved sessions work?",
        run,
        "A /27 contains 32 addresses. Source and ingress must both match. Test a second login and verify the emergency console before approving policy.",
    )


def automation(rng, tag):
    keys = rng.sample(["region", "owner", "channel", "site"], 2)
    target = rng.choice(["east", "west", "south"])

    def run(c):
        rows = [(keys[0], "north"), (keys[1], "central")]

        def apply():
            old = rows.copy()
            if c["MODE"] == "replace":
                rows[:] = [(k, target if k == keys[0] else v) for k, v in rows]
            else:
                rows.append((keys[0], target))
            return int(c["HANDLER"] == "always" or rows != old)

        first = apply()
        once = rows.copy()
        second = apply()
        stable = rows == once and len(rows) == 2
        safe = c["VALIDATE"] == "before"
        return Probe(
            f"Rows after two runs · {rows}\nHandler runs · {first} then {second}\nRejected invalid candidate before install · {safe}",
            {
                "One desired value and preserved peer": rows
                == [(keys[0], target), (keys[1], "central")],
                "Repeat run has no effect": stable and not second,
                "First change reloads once": bool(first),
                "Validation precedes installation": safe,
            },
            safe,
            str(first + second),
        )

    return Plan(
        "policy",
        f"Set {keys[0]} to {target}. Preserve {keys[1]}. Reject invalid candidates and reload only for real changes.",
        f"Initial file · {keys[0]}=north, {keys[1]}=central. MODE handles the selected key. HANDLER controls reload. Compare two consecutive runs on the same data.",
        {
            "MODE": ("replace", "append"),
            "HANDLER": ("changed", "always"),
            "VALIDATE": ("before", "after"),
        },
        "How many reloads occur across both valid runs?",
        run,
        "Manage the existing line by key. Validate the candidate before installation and notify a handler only when content changes.",
    )


def script(rng, tag):
    limit = rng.randint(60, 85)
    sample = [limit - 1, limit, limit + 3, "invalid", "timeout"]

    def run(c):
        def status(v):
            if type(v) is not int:
                return int(c["ERROR"])
            return 1 if v > limit or (v == limit and c["TEST"] == "-ge") else 0

        out = list(map(status, sample))
        safe = c["QUOTE"] == "quoted"
        return Probe(
            f"Exit codes · {out}\nSingle argument for a spaced path · {safe}",
            {
                "Threshold includes equality": out[:3] == [0, 1, 1],
                "Malformed input and timeout are unknown": out[3:] == [2, 2],
                "Unseen boundary values match": [status(0), status(100)] == [0, 1],
                "Path stays one argument": safe,
            },
            safe,
            str(out.count(1)),
        )

    return Plan(
        "check",
        f"Complete the health check. Return 1 for usage at or above {limit}, 0 below it and 2 for unknown data. Preserve path boundaries.",
        f"Model of a Bash helper · validate input first, then compare integers. TEST is the numeric operator. ERROR is the unknown exit code. QUOTE controls expansion of a path containing spaces. Inputs · {sample}.",
        {
            "TEST": ("-ge", "-gt"),
            "ERROR": ("2", "0", "1"),
            "QUOTE": ("quoted", "unquoted"),
        },
        "How many samples raise a confirmed usage alarm?",
        run,
        "Use an inclusive comparison. Validate before arithmetic and keep timeout separate from a threshold violation. Quote the path expansion.",
    )


SPECS = {
    "policy": (
        policy,
        brief(
            "Protect a management route",
            "net.security",
            "network/30",
            "Test an approved tunnel, rejected paths and console recovery.",
            "A source prefix may match more clients than intended. Check the ingress path too.",
            "VPN → prefix match → policy → management",
            "10.0.0.0/30 covers addresses 0 through 3",
            "A /29 also includes 4 through 7. Verify a control outside the assigned range.",
            "Use synthetic policy records. Keep an independent recovery console.",
            "https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_firewalls_and_packet_filters/",
        ),
    ),
    "automation": (
        automation,
        brief(
            "Remove configuration drift",
            "ops.config",
            "linux/51",
            "Converge a file twice without a duplicate line or reload.",
            "Ansible handlers react to a reported change. A task that always appends creates new drift.",
            "Candidate → validate → install → notify → second run",
            "ansible-playbook --check --diff site.yml",
            "Check mode predicts changes where supported. A second actual run on a disposable fixture tests convergence.",
            "Diff output may include secrets. Use synthetic files and preserve a known good revision.",
            "https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html",
        ),
    ),
    "script": (
        script,
        brief(
            "Repair a Bash health check",
            "ops.bash",
            "linux/34",
            "Handle malformed input, boundaries, timeouts and spaces.",
            "The caller relies on exit status. Treat missing observations separately from healthy values.",
            "Validate → compare → report status",
            'if [ "$value" -gt 20 ]; then exit 1; fi',
            "The test excludes 20. Check the client contract before changing it. Use the Bash playground for the full script.",
            "Validate the input as digits within range before numeric comparison. Preserve the old helper.",
            "https://www.gnu.org/software/bash/manual/html_node/Bash-Conditional-Expressions.html",
        ),
    ),
}
