"""Offline sizing, identity, recovery and rollout exercises."""

from .plans import Plan, brief
from .sample import Probe


def clone(rng, tag):
    memory = rng.choice([2, 3, 4])
    serial = f"VM-{tag}"

    def check(c):
        identity = c["SERIAL"] == serial
        free = 32 - 24 - int(c["RAM"])
        isolated = c["TYPE"] == "qemu"
        return Probe(
            f"Identity verified · {identity}\nFree GiB · {free}\nDisposable VM · {isolated}",
            {
                "Registered VM only": identity and isolated,
                "Reservation maintained": free >= 4,
                "Workload fits": int(c["RAM"]) >= memory,
            },
            identity and isolated and free >= 4,
            str(free),
        )

    return Plan(
        "clone",
        "Admit only the registered full VM. Leave four GiB free for the host.",
        f"Node · 32 GiB. Existing commitments · 24 GiB. Registration · {serial}, QEMU. A previous guest with serial VM-{tag - 1} used the same number. Workload needs {memory} GiB or more.",
        {
            "SERIAL": (serial, f"VM-{tag - 1}"),
            "RAM": (str(memory), "6", "1"),
            "TYPE": ("qemu", "lxc"),
        },
        "How many GiB remain after admission?",
        check,
        "A guest number alone is insufficient. Check identity and guest type before reserving capacity. Reject oversubscription.",
    )


def bridge(rng, tag):
    number = rng.randint(2, 9)
    net = f"vmbr{number}"
    tagid = rng.randint(110, 150)

    def check(c):
        local = c["BRIDGE"] == net
        good = local and c["TAG"] == str(tagid)
        safe = local and c["GATEWAY"] == "none"
        return Probe(
            f"Connected test endpoints · {2 if good else 0}\nIsolated · {safe}",
            {"Private pair connected": good, "No external uplink or gateway": safe},
            safe,
            str(2 if good else 0),
        )

    return Plan(
        "segment",
        "Recover connectivity to the paired validator without admitting an external path.",
        f"Private VLAN-aware bridge {net} has no uplink. The validator uses VLAN {tagid}. vmbr0 has a physical uplink. There is no approved gateway.",
        {
            "BRIDGE": (net, "vmbr0"),
            "TAG": (str(tagid), str(tagid + 1)),
            "GATEWAY": ("none", "default"),
        },
        "How many test endpoints share the isolated segment?",
        check,
        "A correct VLAN on an uplink bridge violates the boundary. A private bridge alone also needs matched tags and external policy verification.",
    )


def recovery(rng, tag):
    limit = rng.randint(20, 50)
    age = limit - 5

    def check(c):
        complete = c["DISKS"] == "both"
        delayed = int(c["AGE"])
        safe = c["TARGET"] == "quarantine"
        return Probe(
            f"Data loss window · {delayed} minutes\nVolumes verified · {2 if complete else 1}\nIsolated · {safe}",
            {
                "Within recovery point objective": delayed <= limit,
                "Both volumes present": complete,
                "No identity conflict": safe,
            },
            safe,
            str(delayed),
        )

    return Plan(
        "dr",
        "Choose a consistent two-disk restore. Preserve the source guest and prevent address conflicts.",
        f"Recovery point objective · {limit} min. Two verified image sets aged {age} and {limit + 10} minutes include system and ledger disks. Restoring on the original network creates a conflict.",
        {
            "AGE": (str(age), str(limit + 10)),
            "DISKS": ("both", "system"),
            "TARGET": ("quarantine", "original"),
        },
        "How many minutes of data are at risk?",
        check,
        "The recovery point is the age of the last usable set. Confirm all volumes, service identity and isolation before comparing elapsed recovery time.",
    )


def cloud(rng, tag):
    hours = rng.randint(4, 12)
    rate = rng.randint(5, 12)

    def check(c):
        cost = int(c["HOURS"]) * rate + (0 if c["VOLUME"] == "release" else 50)
        private = c["ROLE"] == "reader"
        return Probe(
            f"Forecast · {cost} credits\nResidual storage · {c['VOLUME'] == 'retain'}\nScoped read policy · {private}",
            {
                "Full test window only": int(c["HOURS"]) == hours,
                "Within budget": cost <= hours * rate,
                "No orphan storage": c["VOLUME"] == "release",
                "Read only": private,
            },
            private,
            str(cost),
        )

    return Plan(
        "budget",
        "Review an offline cloud plan. Grant only read access and release disposable scratch storage after the test.",
        f"Approved run · {hours} hours at {rate} synthetic credits per hour. Budget · {rate * hours}. Retaining scratch storage adds 50 credits. No persistent data.",
        {
            "HOURS": (str(hours), str(hours + 2)),
            "VOLUME": ("release", "retain"),
            "ROLE": ("reader", "administrator"),
        },
        "What is the forecast in synthetic credits?",
        check,
        "Review the planned lifespan, permissions and residual disks separately. Billing can continue after compute stops.",
    )


def release(rng, tag):
    build = f"build-{tag}"
    total = rng.randint(2, 9) * 10

    def check(c):
        same = c["ARTIFACT"] == build
        rolled = c["ON_ERROR"] == "rollback"
        exposed = total * int(c["PERCENT"]) // 100
        return Probe(
            f"Tested artifact · {same}\nAffected workers · {exposed}\nHealthy workers after response · {total if rolled else total - exposed}",
            {
                "Promoted the staged build": same,
                "Limited exposure": exposed == total // 10,
                "All workers restored": rolled,
            },
            rolled and exposed <= total // 10,
            str(exposed),
        )

    return Plan(
        "deploy",
        "Canary the approved build on ten percent of workers. A failed write must reverse the rollout.",
        f"Staging receipt · {build}. Rebuilding changes the digest. There are {total} workers. Health endpoint passes. First test transaction fails. Previous release available.",
        {
            "ARTIFACT": (build, "rebuild"),
            "ON_ERROR": ("rollback", "continue"),
            "PERCENT": ("10", "100"),
        },
        "How many workers received the canary?",
        check,
        "Use the staged artifact identity. Stop promotion on transaction failure and verify recovery across every worker.",
    )


def readiness(rng, tag):
    count = rng.randint(3, 8)
    port = rng.randint(8100, 8190)

    def check(c):
        routed = c["TARGET"] == str(port)
        protected = c["PROBE"] == "ready"
        serving = (count - int(protected)) if routed and c["SELECTOR"] == "app" else 0
        return Probe(
            f"Routable endpoints · {serving}\nUnready replica excluded · {protected}",
            {
                "Service reaches container port": routed,
                "Traffic excludes unready replica": protected,
                "Healthy replicas reachable": serving == count - 1
                and c["SELECTOR"] == "app",
            },
            protected,
            str(serving),
        )

    return Plan(
        "pods",
        "Route traffic only to ready replicas. Do not replace slow startup with repeated restarts.",
        f"{count} replicas labeled app. One is still warming up. All listen on {port}. Service port 80. The live endpoint checks only process health. The ready endpoint checks dependencies.",
        {
            "TARGET": (str(port), "80"),
            "PROBE": ("ready", "live"),
            "SELECTOR": ("app", "other"),
        },
        "How many endpoints should receive traffic?",
        check,
        "A Service routes to targetPort on selected endpoints. Readiness excludes unready replicas. Liveness answers a different question.",
    )


PVE = "https://pve.proxmox.com/pve-docs/"
SPECS = {
    "clone": (
        clone,
        brief(
            "Admit a disposable guest",
            "infra.virtual",
            "proxmox/1",
            "Reject a reused identity and preserve host headroom.",
            "A VM ID can be reused after removal. Bind approval to the full inventory record.",
            "Registration → identity → quota → admission",
            "32 GiB minus 26 committed leaves 6 GiB",
            "With a four GiB reserve only two GiB remain for new work.",
            "Use the inventory model only. Never target an existing guest.",
            PVE + "qm.1.html",
        ),
    ),
    "bridge": (
        bridge,
        brief(
            "Isolate a virtual bridge",
            "infra.network",
            "network/18",
            "Connect the validation pair without an uplink.",
            "A bridge forwards layer two frames. Removing an IP address alone does not disconnect an uplink.",
            "NIC → bridge → VLAN → peer",
            "bridge link\nbridge vlan show",
            "Compare the modeled ports and tags at both ends.",
            "Reject bridges with external ports or forwarding routes.",
            PVE + "chapter-sysadmin.html",
        ),
    ),
    "recovery": (
        recovery,
        brief(
            "Review a guest restore",
            "infra.backup",
            "homelab/2",
            "Select a recovery point and reject an incomplete disk set.",
            "Recovery point measures tolerable data loss. Recovery time measures the outage.",
            "Image set → isolated restore → consistency checks",
            "Last verified set 11:20 · failure noon",
            "The recovery point is forty minutes old. An unverified newer copy needs an independent test.",
            "Keep restored identities disconnected.",
            PVE + "vzdump.1.html",
        ),
    ),
    "cloud": (
        cloud,
        brief(
            "Bound a disposable cloud plan",
            "infra.cloud",
            "linux/52",
            "Reconcile a spending cap with permissions and cleanup.",
            "Compute and storage have different lifetimes. A plan can replace existing resources.",
            "Review scope → forecast → teardown inventory",
            "terraform plan",
            "Inspect additions, replacements and retained disks in a synthetic plan. No provider is needed here.",
            "Never apply a plan against a real subscription.",
            "https://developer.hashicorp.com/terraform/cli/commands/plan",
        ),
    ),
    "release": (
        release,
        brief(
            "Reverse a failed canary",
            "app.release",
            "linux/53",
            "Promote one immutable build and reverse a failed transaction.",
            "Rebuilding after acceptance creates an untested artifact. Canary size limits exposure.",
            "Stage → verify digest → canary → rollback",
            "40 workers × 10% = 4 workers",
            "If the business check fails, inspect those four workers after rollback.",
            "Keep a known good artifact and rehearse data compatibility.",
            "https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts",
        ),
    ),
    "readiness": (
        readiness,
        brief(
            "Recover ready endpoints",
            "app.orchestration",
            "linux/46",
            "Select healthy replicas and the correct target port.",
            "Readiness gates traffic. A failed liveness check can restart a container.",
            "Service → selected endpoints → target port",
            "kubectl get endpointslices",
            "Compare readiness conditions with the desired replica count.",
            "Do not remove probes to hide a failed dependency.",
            "https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/",
        ),
    ),
}
