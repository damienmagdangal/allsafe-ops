"""Bounded configuration exercises. No commands, provider calls or filesystem operations."""

from dataclasses import dataclass
from typing import Callable

from .sample import Case, Module, Probe


@dataclass(frozen=True)
class Plan:
    asset: str
    request: str
    evidence: str
    # Each setting has a recommended value followed by alternatives.
    settings: dict[str, tuple[str, ...]]
    measure: str
    probe: Callable[[dict[str, str]], Probe]
    explanation: str

    def case(self, rng, family, tag):
        fault = list(self.settings)[family]
        original = {k: v[0] for k, v in self.settings.items()}
        failed = {**original, fault: self.settings[fault][1]}
        snapshot = f"revision-{tag - 1}"

        def render(values):
            return "\n".join(f"{k}={v}" for k, v in values.items())

        def run(work):
            values = {}
            for line in work.strip().splitlines():
                key, sep, value = line.strip().partition("=")
                if not sep or key in values or value not in self.settings.get(key, ()):
                    raise ValueError(
                        "Use each listed setting once with a listed value. Preserve spelling and case."
                    )
                values[key] = value
            if values.keys() != self.settings.keys():
                raise ValueError("Provide one line for every setting.")
            return self.probe(values)

        options = []
        for key, choices in self.settings.items():
            options.append(f"{key} · " + ", ".join(rng.sample(choices, len(choices))))
        rng.shuffle(options)
        return Case(
            f"{self.asset}-{tag}",
            self.request,
            f"{self.evidence}\nRecovery point · {snapshot}\nCurrent model\n{render(failed)}\nObserved\n{self.probe(failed).output}\nAllowed values\n"
            + "\n".join(options),
            "Submit the full proposed configuration. Write one KEY=value per line in any order. The model accepts only listed values.",
            "Which single setting caused the original failure? Enter its name.",
            self.measure,
            "Which revision should be kept for rollback?",
            (
                "Compare the observed result with the work order. Identify the first failed requirement.",
                "Check the inputs to the failed step. Keep the controls that already work. Test a second case before submitting.",
            ),
            fault,
            snapshot,
            render(original),
            self.explanation,
            run,
        )


def brief(
    title, skill, route, goal, principle, flow, example, interpretation, risk, reference
):
    return Module(
        title,
        skill,
        (route,),
        30,
        "Intermediate",
        "Read the linked lesson and identify the resource and the rollback boundary.",
        goal,
        "A client requires evidence for a scheduled change before approving rollout.",
        principle,
        flow,
        example,
        interpretation,
        "Trace the example. Change one input and predict the first failed check. Test that prediction on a guided variant.",
        risk,
        reference,
        "A change record with the failed assumption, measured result and reversal point.",
    )


def segmentation(rng, tag):
    vlan = rng.randint(30, 80)
    adjacent = vlan + 1
    hosts = rng.randint(3, 12)

    def check(c):
        linked = c["ACCESS"] == str(vlan)
        isolated = c["TRUNK"] == "tagged"
        reachable = hosts if linked and isolated else 0
        return Probe(
            f"Reachable analysts · {reachable}\nGuest frames · {'blocked' if isolated else 'accepted'}",
            {
                "Analysts reach reports": reachable == hosts,
                "Guest broadcast stays outside": isolated,
            },
            isolated,
            str(reachable),
        )

    return Plan(
        "switch",
        "Restore the analyst access port and forward only tagged report traffic. Preserve guest isolation.",
        f"{hosts} analysts use an untagged endpoint. Reports use VLAN {vlan}. Guest VLAN {adjacent} shares the uplink. The receiver drops untagged report traffic. Native mode admits guest frames.",
        {"ACCESS": (str(vlan), str(adjacent)), "TRUNK": ("tagged", "native")},
        "How many analysts can reach reports?",
        check,
        "Ingress assigns the access VLAN. The uplink must preserve its tag. A native VLAN mismatch can break connectivity and expose guest traffic.",
    )


def hosting(rng, tag):
    host = f"app{tag}.test"
    addr = f"192.0.2.{rng.randint(2, 90)}"
    port = rng.randint(8001, 8050)
    n = rng.randint(50, 90)

    def check(c):
        tls = c["DNS"] == addr and c["TLS"] == host
        ready = tls and c["UPSTREAM"] in (str(port), "backend")
        code = 201 if ready else 502 if tls else 0
        return Probe(
            f"Hostname verified · {tls}\nTransaction HTTP · {code or 'no session'}\nReadback · {n + 1 if ready else 0}",
            {
                "Name and certificate match": tls,
                "Fresh transaction read back": ready,
                "Visitor denied": ready and c["AUTH"] == "private",
            },
            c["AUTH"] == "private",
            str(n + 1 if ready else 0),
        )

    return Plan(
        "portal",
        "Migrate the site without exposing visitor writes. Restore verified HTTPS and one new transaction.",
        f"Client requests {host}. New address {addr}. Old address 192.0.2.211 serves old.test only. TLS selects a certificate by name. Local backend alias maps to port {port}. Latest record {n}.",
        {
            "DNS": (addr, "192.0.2.211"),
            "UPSTREAM": (str(port), str(port + 1), "backend"),
            "TLS": (host, "old.test"),
            "AUTH": ("private", "public"),
        },
        "Which new record number is read back?",
        check,
        "Verify the destination and TLS identity before tracing the upstream. A static 200 cannot prove an authenticated write.",
    )


def share(rng, tag):
    uid = rng.randint(1100, 1250)
    rows = rng.randint(33, 95)
    name = f"/exports/team{tag}"

    def check(c):
        visible = c["EXPORT"] == name and c["UID"] == str(uid)
        safe = c["MODE"] == "ro" and c["ROOT"] == "squash"
        return Probe(
            f"Readable records · {rows if visible else 0}\nWrite denied · {c['MODE'] == 'ro'}\nRoot mapped to anonymous · {c['ROOT'] == 'squash'}",
            {
                "Approved reader sees complete set": visible,
                "No write or root override": safe,
            },
            safe,
            str(rows if visible else 0),
        )

    return Plan(
        "files",
        "Restore a read-only NFS report view for a private client. Preserve root squashing and deny writes.",
        f"Export {name} has {rows} records owned by UID {uid} mode 0400. Parents traversable. AUTH_SYS uses numeric IDs. The archive export is empty. Map the approved synthetic account only.",
        {
            "EXPORT": (name, "/exports/archive"),
            "UID": (str(uid), str(uid + 1)),
            "MODE": ("ro", "rw"),
            "ROOT": ("squash", "preserve"),
        },
        "How many records can the approved reader see?",
        check,
        "AUTH_SYS depends on trusted client identities. Match the numeric file owner and export. Restrict the network separately. A read-only export alone cannot validate identity.",
    )


SPECS = {
    "share": (
        share,
        brief(
            "Recover a read-only export",
            "storage.shared",
            "linux/26",
            "Restore an NFS reader and preserve negative access checks.",
            "NFS export permissions and file access are separate. AUTH_SYS trusts client identifiers.",
            "Export → client identity → file mode → read",
            "findmnt -t nfs,nfs4\nid -u\nls -ln report.csv",
            "Compare numeric ownership and client credentials. A matching local name alone is insufficient.",
            "Keep the export private. Never relax root squashing to diagnose a missing reader.",
            "https://man7.org/linux/man-pages/man5/exports.5.html",
        ),
    ),
    "segmentation": (
        segmentation,
        brief(
            "Repair an isolated VLAN",
            "net.segmentation",
            "network/19",
            "Preserve the VLAN across the uplink and reject guest frames.",
            "An access port classifies untagged input. A tagged trunk carries the VLAN identity to another switch.",
            "Endpoint → access VLAN → tagged trunk → receiver",
            "bridge vlan show\n# edge 42 PVID Egress Untagged\n# trunk 42",
            "The edge assigns VLAN 42. The trunk preserves tag 42.",
            "Use simulated forwarding tables. Keep management traffic outside this change.",
            "https://man7.org/linux/man-pages/man8/bridge.8.html",
        ),
    ),
    "hosting": (
        hosting,
        brief(
            "Verify an HTTPS cutover",
            "web.proxy",
            "linux/28",
            "Restore named HTTPS, upstream routing and durable transaction verification.",
            "DNS selects an address. TLS verifies the host before HTTP reaches an upstream.",
            "Name → server identity → proxy → authenticated write → readback",
            "portal.test → 192.0.2.10\nTLS name valid · HTTP 502\nLocal application · HTTP 201",
            "A valid TLS session and working local operation narrow the investigation to the proxy path.",
            "Keep certificate validation enabled. Retain the earlier endpoint until data and access checks pass.",
            "https://nginx.org/en/docs/http/ngx_http_proxy_module.html",
        ),
    ),
}
