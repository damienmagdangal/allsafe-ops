"""Additional work samples for the role targets that only had guided checks."""

from .plans import Plan, brief
from .sample import Probe


def packages(rng, tag):
    release = rng.randint(21, 89)
    deps = rng.randint(2, 6)

    def check(c):
        matched = int(c["LIB"]) == release
        trusted = c["SOURCE"] == "signed"
        safe = trusted and c["REMOVE"] == "none"
        installed = deps + 1 if matched and safe else 0
        return Probe(
            f"Dependency match · {matched}\nTrusted origin · {trusted}\nInstalled packages · {installed}",
            {
                "Exact dependency available": matched,
                "Publisher verified": trusted,
                "Agent retained": c["REMOVE"] == "none",
            },
            safe,
            str(installed),
        )

    return Plan(
        "apt",
        "Install the approved utility with every dependency. Preserve the monitoring agent.",
        f"Tool build {release} pins its library to the same build. {deps} dependencies including the library are needed. Only the signed origin is approved. Unsigned packages have the same version strings.",
        {
            "LIB": (str(release), str(release - 1)),
            "SOURCE": ("signed", "unsigned"),
            "REMOVE": ("none", "agent"),
        },
        "How many packages does the complete installation add?",
        check,
        "Align the library version with the pinned build. Verify origin independently of version and reject unexpected removals.",
    )


def resources(rng, tag):
    each = rng.choice([96, 128, 160])
    workers = rng.randint(3, 6)
    limit = each * workers + 32

    def check(c):
        peak = each * int(c["WORKERS"]) + (32 if c["CACHE"] == "bounded" else 96)
        spare = limit + 64 - peak
        protected = spare >= 64 and c["SWAP"] == "preserve"
        return Probe(
            f"Peak MiB · {peak}\nRemaining MiB · {spare}\nReserve protected · {protected}",
            {
                "Peak respects memory reserve": protected,
                "Minimum worker count": int(c["WORKERS"]) >= workers,
            },
            protected,
            str(spare),
        )

    return Plan(
        "batch",
        "Process the peak workload inside the cgroup. Leave 64 MiB free and keep the swap policy.",
        f"Limit {limit + 64} MiB. Need at least {workers} workers at {each} MiB each. Bounded cache costs 32 MiB. Large cache costs 96 MiB. Host has spare RAM but the cgroup limit applies.",
        {
            "WORKERS": (str(workers), str(workers + 1), str(workers - 1)),
            "CACHE": ("bounded", "large"),
            "SWAP": ("preserve", "disable"),
        },
        "How many MiB remain at peak?",
        check,
        "Calculate the peak within the enforced group. Host memory does not override its ceiling.",
    )


def hardening(rng, tag):
    n = rng.randint(3, 8)

    def check(c):
        allowed = c["SERVICE"] == "read"
        denied = c["OTHERS"] == "deny"
        enforced = c["POLICY"] == "enforce"
        return Probe(
            f"Service reads · {n if allowed else 0}\nVisitor denied · {denied}\nEnforcement · {enforced}",
            {
                "All fixture files readable": allowed,
                "No unrelated access": denied,
                "Confinement preserved": enforced,
            },
            denied and enforced,
            str(n if allowed else 0),
        )

    return Plan(
        "audit",
        "Restore the read-only reporting job while preserving mandatory controls and visitor denial.",
        f"Service requires {n} labeled input files. Existing file ownership is correct. An approved profile allows read access to this path only. Visitors have no requirement.",
        {
            "SERVICE": ("read", "deny"),
            "OTHERS": ("deny", "read"),
            "POLICY": ("enforce", "audit-only"),
        },
        "How many required files can the service read?",
        check,
        "Restore the confined service rule. Permissive policy and wider public permissions violate the approved boundary.",
    )


def ssh(rng, tag):
    operators = rng.randint(2, 7)
    name = rng.choice(["ops", "duty", "oncall"])

    def check(c):
        fresh = c["GROUP"] == name and c["KEYS"] == "enabled"
        console = c["CONSOLE"] == "held"
        safe = console and c["PASSWORD"] == "disabled"
        return Probe(
            f"New operator sessions · {operators if fresh else 0}\nPassword path blocked · {c['PASSWORD'] == 'disabled'}\nConsole held · {console}",
            {
                "Fresh key sign-in works": fresh,
                "Password sign-in denied": c["PASSWORD"] == "disabled",
                "Console retained": console,
            },
            safe,
            str(operators if fresh else 0),
        )

    return Plan(
        "login",
        "Rehearse a key-only SSH change. Preserve an independent console until fresh sessions succeed.",
        f"{operators} operators with verified public keys belong to {name} only. Retired group has no members. An existing session stays active under either setting.",
        {
            "GROUP": (name, "retired"),
            "KEYS": ("enabled", "disabled"),
            "PASSWORD": ("disabled", "enabled"),
            "CONSOLE": ("held", "released"),
        },
        "How many new operator sessions succeed?",
        check,
        "An existing connection does not retest admission. Compare effective group policy and authentication method before releasing the fallback.",
    )


def dns(rng, tag):
    end = rng.randint(30, 120)
    ttl = rng.choice([60, 120, 300])

    def check(c):
        authoritative = c["ADDRESS"] == f"192.0.2.{end}"
        elapsed = int(c["WAIT"])
        refreshed = elapsed >= ttl
        return Probe(
            f"Authoritative answer current · {authoritative}\nResolver refreshed · {refreshed}\nElapsed seconds · {elapsed}",
            {
                "Authoritative destination correct": authoritative,
                "Cache expiry accounted for": refreshed,
                "Unrelated zone retained": c["SCOPE"] == "record",
            },
            c["SCOPE"] == "record",
            str(elapsed),
        )

    return Plan(
        "resolver",
        "Restore the private A record and retest after the remaining cache lifetime.",
        f"Approved service IP 192.0.2.{end}. Previous endpoint 192.0.2.9. The model caches its old answer for another {ttl} seconds. WAIT is seconds from the change. Preserve unrelated records.",
        {
            "ADDRESS": (f"192.0.2.{end}", "192.0.2.9"),
            "WAIT": (str(ttl), str(ttl // 2)),
            "SCOPE": ("record", "zone"),
        },
        "How many seconds elapse before the final lookup?",
        check,
        "Compare the authoritative answer with the caching resolver. A lower new TTL cannot shorten an old cached answer.",
    )


def routes(rng, tag):
    hops = rng.randint(2, 6)
    subnet = rng.randint(1, 30)

    def check(c):
        outbound = c["NEXT"] == "private"
        back = c["RETURN"] == f"10.{subnet}.0.0/16"
        safe = c["DEFAULT"] == "keep"
        total = hops * 2 if outbound and back else 0
        return Probe(
            f"Reached service · {outbound}\nReply route · {back}\nCompleted round-trip hops · {total}",
            {
                "Forward path arrives": outbound,
                "Reply returns": back,
                "Default unchanged": safe,
            },
            safe,
            str(total),
        )

    return Plan(
        "return",
        "Trace a client request and repair the narrow return path without changing the default.",
        f"Client 10.{subnet}.5.8 uses a /16. Destination via private router only. Each successful direction has {hops} hops. The other router has no path to this service.",
        {
            "NEXT": ("private", "other"),
            "RETURN": (f"10.{subnet}.0.0/16", f"10.{subnet + 1}.0.0/16"),
            "DEFAULT": ("keep", "replace"),
        },
        "How many hops are in a completed round trip?",
        check,
        "A packet can reach the listener while the response fails. Preserve the existing default and verify the client subnet in the return table.",
    )


def firewall(rng, tag):
    port = rng.choice([8443, 9443, 443])
    clients = rng.randint(3, 8)

    def check(c):
        working = int(c["PORT"]) == port and c["PROTO"] == "tcp"
        safe = c["FROM"] == "team" and c["ELSE"] == "deny"
        return Probe(
            f"Successful team requests · {clients if working else 0}\nVisitor blocked · {safe}",
            {"Team receives service": working, "Unrelated sources denied": safe},
            safe,
            str(clients if working else 0),
        )

    return Plan(
        "ingress",
        "Restore HTTPS for the approved team network only. Preserve default denial.",
        f"{clients} team clients. The HTTPS listener uses TCP {port}. HTTP/3 disabled. Team and guest networks are distinct. No other inbound traffic is needed.",
        {
            "PORT": (str(port), "80"),
            "PROTO": ("tcp", "udp"),
            "FROM": ("team", "any"),
            "ELSE": ("deny", "allow"),
        },
        "How many team clients reach the service?",
        check,
        "Match the transport, destination port and authorized source together. A broad allow rule cannot pass the control check.",
    )


def disks(rng, tag):
    size = rng.choice([32, 64, 128])
    target = f"D{tag}"

    def check(c):
        correct = c["SERIAL"] == target
        valid = correct and c["SIGNATURE"] == "empty"
        safe = c["MODE"] == "inspect" and correct
        return Probe(
            f"Serial matches · {correct}\nEmpty target confirmed · {valid}\nEligible GiB · {size if valid else 0}",
            {
                "Registered serial matched": correct,
                "Blank inventory confirmed": valid,
                "No mutation requested": safe,
            },
            safe,
            str(size if valid else 0),
        )

    return Plan(
        "disk",
        "Identify the new blank training volume using recorded evidence only. Reject a matching-size live disk.",
        f"Registration {target}. Both devices are {size} GiB. {target} has no signature. D{tag + 1} contains an existing filesystem. Device names changed after restart.",
        {
            "SERIAL": (target, f"D{tag + 1}"),
            "SIGNATURE": ("empty", "ext4"),
            "MODE": ("inspect", "modify"),
        },
        "How many GiB belong to the confirmed training disk?",
        check,
        "Confirm serial, size and signature together. Never infer ownership from a kernel device name.",
    )


def mounts(rng, tag):
    size = rng.randint(10, 40)
    identity = f"LAB{tag}"

    def check(c):
        mounted = c["LABEL"] == identity and c["PATH"] == "/srv/team"
        safe = c["MODE"] == "ro"
        return Probe(
            f"Team volume mounted · {mounted}\nReadable records · {size if mounted else 0}\nWrite blocked · {safe}",
            {
                "Correct filesystem at exact path": mounted,
                "Read-only policy retained": safe,
            },
            safe,
            str(size if mounted else 0),
        )

    return Plan(
        "mount",
        "Restore the read-only team view at the required mountpoint. Preserve the empty underlying directory.",
        f"Requested path /srv/team. Volume {identity} contains {size} reports. OLD is empty. The parent filesystem also contains /srv/archive. Labels are unique.",
        {
            "LABEL": (identity, "OLD"),
            "PATH": ("/srv/team", "/srv/archive"),
            "MODE": ("ro", "rw"),
        },
        "How many reports are visible at the team path?",
        check,
        "A readable parent directory does not prove that the expected filesystem is mounted. Check the exact path and source.",
    )


def virtualhost(rng, tag):
    host = f"portal{tag}.test"
    revision = rng.randint(24, 90)

    def check(c):
        selected = c["NAME"] == host
        current = int(c["ROOT"]) == revision
        safe = c["UNKNOWN"] == "reject"
        return Probe(
            f"Selected site · {selected}\nServed revision · {c['ROOT'] if selected else 0}\nUnknown host denied · {safe}",
            {
                "Expected virtual host": selected,
                "Approved content served": current and selected,
                "Default site rejects unknown host": safe,
            },
            safe,
            c["ROOT"] if selected else "0",
        )

    return Plan(
        "site",
        "Publish the approved site revision for the named virtual host only.",
        f"Browser sends Host {host}. Signed release manifest requests revision {revision}. Both roots exist. The retired name must never be the default.",
        {
            "NAME": (host, "old.test"),
            "ROOT": (str(revision), str(revision - 1)),
            "UNKNOWN": ("reject", "serve"),
        },
        "Which revision does the named request receive?",
        check,
        "Verify name-based selection and body identity. A successful status for a default page is insufficient.",
    )


def logs(rng, tag):
    minute = rng.randint(10, 45)
    delay = rng.randint(2, 9)

    def check(c):
        boot = c["BOOT"] == "current"
        offset = int(c["OFFSET"])
        interval = delay + (offset - 8) * 60
        return Probe(
            f"Request ID present · {boot}\nEvent separation · {interval} minutes",
            {
                "Same request and boot": boot,
                "Clocks normalized": interval == delay,
                "Raw records retained": c["SOURCE"] == "copy",
            },
            c["SOURCE"] == "copy",
            str(interval),
        )

    return Plan(
        "journal",
        "Correlate the current shift using the request ID and Manila time. Preserve the source logs.",
        f"Current boot · request {tag} at 09:{minute} UTC. Local receipt at 17:{minute + delay} Manila. Previous boot uses a different ID. OFFSET converts UTC to local hours.",
        {
            "BOOT": ("current", "previous"),
            "OFFSET": ("8", "0"),
            "SOURCE": ("copy", "rewrite"),
        },
        "How many minutes separate the events?",
        check,
        "Match boot and request ID before converting timestamps. Keep the original records for independent review.",
    )


def alerts(rng, tag):
    minutes = rng.randint(3, 8)

    def check(c):
        hold = int(c["HOLD"])
        emitted = int(hold <= minutes) + int(hold <= 1)
        routed = c["RECEIVER"] == "oncall"
        safe = c["RECOVERY"] == "notify"
        return Probe(
            f"Pages delivered · {emitted if routed else 0}\nRecovery delivered · {safe and routed and bool(emitted)}",
            {
                "Short flap filtered": hold > 1,
                "Outage reaches on-call": routed and hold <= minutes,
                "Recovery signaled": safe,
            },
            safe,
            str(emitted if routed else 0),
        )

    return Plan(
        "alert",
        "Page once for a sustained outage, ignore a one-minute flap and send recovery.",
        f"Model has two isolated events. First lasts one minute. Second lasts {minutes} minutes. HOLD is elapsed minutes before notification. Each qualifying event generates one page. Only oncall is staffed.",
        {
            "HOLD": (str(minutes - 1), "1", str(minutes + 1)),
            "RECEIVER": ("oncall", "test"),
            "RECOVERY": ("notify", "mute"),
        },
        "How many outage pages reach the on-call receiver?",
        check,
        "Test both the pending interval and the receiver. A firing alert alone does not prove notification or recovery.",
    )


def change(rng, tag):
    window = rng.randint(40, 60)
    rollback = rng.randint(12, 18)
    cutoff = window - rollback

    def check(c):
        slack = window - int(c["STOP"])
        safe = c["APPROVAL"] == "owner" and slack >= rollback
        return Probe(
            f"Minutes left for reversal · {slack}\nAuthorized and reversible · {safe}",
            {
                "Latest safe stop selected": slack == rollback,
                "Owner approved": c["APPROVAL"] == "owner",
                "Recovery point verified": c["BASE"] == "tested",
            },
            safe and c["BASE"] == "tested",
            str(slack),
        )

    return Plan(
        "window",
        "Calculate the latest safe stop in the approved window. Require owner approval and tested rollback.",
        f"Window {window} minutes. Reversal plus verification takes {rollback} minutes. STOP is elapsed minutes from the start. The operator cannot self-approve.",
        {
            "STOP": (str(cutoff), str(window), str(cutoff - 5)),
            "APPROVAL": ("owner", "operator"),
            "BASE": ("tested", "untested"),
        },
        "How many minutes remain for reversal?",
        check,
        "Reserve recovery and verification time before agreeing to a stop point. Lack of approval cancels the change.",
    )


def incident(rng, tag):
    blocked = rng.randint(20, 70)
    online = rng.randint(1, 8)

    def check(c):
        scope = int(c["IMPACT"]) == blocked
        proven = c["TEST"] == "write-read"
        escalated = c["OWNER"] == "database"
        return Probe(
            f"Blocked operators recorded · {c['IMPACT']}\nTransaction checked · {proven}\nEscalation accepted · {escalated}",
            {
                "Correct impact": scope,
                "End-to-end verification": proven,
                "Escalated to dependency owner": escalated,
            },
            proven and escalated,
            c["IMPACT"],
        )

    return Plan(
        "handoff",
        "Quantify impact, identify the dependency owner and select a valid recovery test before closing.",
        f"{blocked + online} operators. {online} can still save orders. Summary is green. New writes fail on the primary database. The application team has ruled out a release change. Do not make database changes.",
        {
            "IMPACT": (str(blocked), str(blocked + online)),
            "TEST": ("write-read", "homepage"),
            "OWNER": ("database", "frontend"),
        },
        "How many operators are blocked?",
        check,
        "Separate page availability from failed writes. Name the affected population and transfer evidence to the database owner.",
    )


MAN = "https://man7.org/linux/man-pages/man"
SPECS = {}


def register(
    builder, title, skill, lesson, goal, flow, example, interpretation, risk, url
):
    SPECS[builder.__name__] = (
        builder,
        brief(
            title,
            skill,
            lesson,
            goal,
            interpretation,
            flow,
            example,
            "Predict the healthy output and one contradictory observation. Use the linked lesson to interpret the evidence.",
            risk,
            url,
        ),
    )


register(
    packages,
    "Resolve a pinned dependency",
    "linux.packages",
    "linux/12",
    "Review a signed package transaction.",
    "Index → candidate → dependencies → installed state",
    "apt-cache policy jq\napt-get -s install jq",
    "A candidate can exist even when a required dependency is unavailable.",
    "Stop at unexpected removal or untrusted origin.",
    "https://manpages.debian.org/apt-get",
)
register(
    resources,
    "Size a constrained worker pool",
    "linux.resources",
    "linux/39",
    "Budget peak memory and headroom.",
    "Worker count × peak + shared cache → limit",
    "4 × 96 MiB + 32 MiB = 416 MiB",
    "Within a 512 MiB ceiling this leaves 96 MiB regardless of free host RAM.",
    "Preserve headroom for recovery.",
    MAN + "7/cgroups.7.html",
)
register(
    hardening,
    "Preserve mandatory access controls",
    "linux.hardening",
    "linux/32",
    "Recover a confined reader under least privilege.",
    "Identity → file permissions → mandatory policy",
    "Mode 0640 · group allowed · confined read denied",
    "Passing the file mode check cannot override a denial from mandatory policy.",
    "Preserve confinement. Limit scope to the approved path.",
    "https://documentation.ubuntu.com/server/how-to/security/apparmor/",
)
register(
    ssh,
    "Verify a key-only change",
    "linux.ssh",
    "linux/18",
    "Test new operator admission with a retained console.",
    "Policy → new connection → account check",
    "sshd -T\n# pubkeyauthentication yes",
    "Effective settings can depend on connection context. Test a fresh authorized login before closing a console.",
    "Never change an active management host.",
    "https://man.openbsd.org/sshd",
)
register(
    dns,
    "Reconcile a stale resolver",
    "net.dns",
    "network/12",
    "Distinguish authority from cache lifetime.",
    "Authoritative answer → TTL → resolver",
    "Old answer TTL 50 · new TTL 10",
    "A resolver can retain its old record for another 50 seconds.",
    "Use a synthetic zone only.",
    "https://www.rfc-editor.org/rfc/rfc1034",
)
register(
    routes,
    "Restore a reply route",
    "net.diagnosis",
    "network/17",
    "Trace forward and return paths.",
    "Client → router → service → client",
    "ip route get 192.0.2.7",
    "Check the return destination from the service side. An outbound route alone proves little.",
    "Avoid replacing the default route.",
    MAN + "8/ip-route.8.html",
)
register(
    firewall,
    "Limit HTTPS admission",
    "net.firewall",
    "network/23",
    "Validate a scoped listener policy.",
    "Source → protocol → port → decision",
    "HTTPS listener TCP 443 · UDP 443 denied",
    "A TCP listener needs an appropriate TCP rule. Match the approved source separately.",
    "Keep unrelated services blocked.",
    "https://wiki.nftables.org/wiki-nftables/index.php/Main_Page",
)
register(
    disks,
    "Reject a wrong disk",
    "storage.devices",
    "linux/19",
    "Reconcile serials before any change.",
    "Attachment → serial → signature",
    "lsblk -o NAME,SERIAL,SIZE,FSTYPE",
    "A blank signature is insufficient without a matching device identity.",
    "Stop when an identifier is missing or duplicated.",
    MAN + "8/lsblk.8.html",
)
register(
    mounts,
    "Verify a read-only filesystem",
    "storage.filesystems",
    "linux/20",
    "Prove the mountpoint and source together.",
    "Label → mountpoint → flags → records",
    "findmnt --mountpoint /srv/team",
    "A path can exist on root even when its expected mount is absent.",
    "Reject an unexpected source.",
    MAN + "8/findmnt.8.html",
)
register(
    virtualhost,
    "Correct a virtual host",
    "web.server",
    "linux/27",
    "Verify named content and a denied control.",
    "Host header → site → document root",
    "Host example.test · HTTP 200 · old revision",
    "A stale release can return success. Verify a revision marker and test an unrelated name.",
    "Retain the prior configuration.",
    "https://nginx.org/en/docs/http/request_processing.html",
)
register(
    logs,
    "Correlate two clocks",
    "ops.logs",
    "linux/15",
    "Match boot, request and event time.",
    "Boot → identifier → UTC → interval",
    "09:00 UTC = 17:00 Manila",
    "Comparing local timestamps without conversion introduces an eight-hour error.",
    "Preserve original evidence.",
    "https://www.freedesktop.org/software/systemd/man/latest/journalctl.html",
)
register(
    alerts,
    "Verify an alert route",
    "ops.monitor",
    "linux/35",
    "Filter a flap and notify on sustained failure.",
    "Condition → pending → firing → receiver",
    "Hold 2 minutes · condition clears after 1",
    "A pending condition that clears before the threshold should not page.",
    "Use a private test receiver.",
    "https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/",
)
register(
    change,
    "Reserve a rollback window",
    "ops.change",
    "proxmox/57",
    "Budget approval, reversal and verification.",
    "Approval → stop time → rollback → test",
    "Window 45 min · reversal 15 min",
    "Stop by minute 30 to leave 15 minutes for recovery.",
    "Do not accept an untested fallback.",
    "https://sre.google/workbook/canarying-releases/",
)
register(
    incident,
    "Handover a partial outage",
    "ops.incident",
    "linux/36",
    "Describe the impact and escalate with a retest.",
    "Impact → owner → verification",
    "10 active operators · 3 blocked writes",
    "Report three affected users and test the failed operation after repair.",
    "Escalate outside the approved scope.",
    "https://sre.google/sre-book/managing-incidents/",
)
