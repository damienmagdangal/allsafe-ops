"""Independent homelab grades and optional exercises for existing tracks."""

from pathlib import Path

from .knowledge import Article, create_article
from .pathway import STAGES, question
from .pathway.author import choice

MODULES = (
    "Proxmox and recovery",
    "NAS and storage health",
    "VLANs and pfSense",
    "Private service delivery",
    "Containers and orchestration",
    "Recovery and observability",
    "Secure remote access",
    "Enterprise identity",
    "Infrastructure automation",
)
REFERENCES = [
    "https://pve.proxmox.com/pve-docs/chapter-vzdump.html",
    "https://openzfs.github.io/openzfs-docs/man/master/8/zpool-status.8.html",
    "https://docs.netgate.com/pfsense/en/latest/vlan/configuration.html",
    "https://docs.docker.com/compose/",
    "https://kubernetes.io/docs/concepts/services-networking/service/",
    "https://docs.pi-hole.net/",
    "https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/",
    "https://documentation.ubuntu.com/server/how-to/security/openssh-server/",
    "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview",
    "https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html",
    "https://developer.hashicorp.com/terraform/cli/commands/plan",
    "https://www.postgresql.org/docs/current/app-pgdump.html",
    "https://docs.nextcloud.com/server/latest/admin_manual/maintenance/backup.html",
    "https://nginxproxymanager.com/guide/",
    "https://docs.netgate.com/pfsense/en/latest/vpn/wireguard/index.html",
    "https://pve.proxmox.com/pve-docs/chapter-sysadmin.html#sysadmin_network_configuration",
    "https://www.postgresql.org/docs/current/auth-ldap.html",
    "https://www.smartmontools.org/",
    "https://docs.netgate.com/pfsense/en/latest/firewall/rule-methodology.html",
]
ORDER = (*range(1, 7), 55, *range(7, 13), 56, *range(13, 19), 57)
COURSE, HINTS, PROJECTS = {}, {}, []
TOOLS = {"lab": "Incident simulation and optional guest lab"}


def assessment(line, hint):
    prompt, key, why = line.split("~")
    if "::" in key:
        answer, others = key.split("::")
        return choice(prompt, answer, others, why, hint)
    return question(prompt, key, why, hint, kind="number" if key.isdigit() else "text")


def read(block):
    (
        header,
        mission,
        theory,
        diagram,
        evidence,
        guide,
        end,
        extra,
        simulation,
        *questions,
    ) = block.splitlines()
    meta, title = header.split(" ", 1)
    num, track, parent, ref = meta.split("/")
    n = int(num)
    stage = ORDER.index(n) // 7
    challenge = n > 54
    verify, rollback = end.split("|")
    steps = guide.split("|")
    ticket = (
        ["INC-HL-001", "INC-HL-002", "PRJ-HL-001"][stage]
        if challenge
        else f"LAB-HL-{n:03d}"
    )
    module = "Practical challenge" if challenge else MODULES[(n - 1) // 2]
    scenario = {
        "title": title,
        "source": track,
        "parent": int(parent),
        "diagram": diagram,
        "evidence": evidence,
        "extra": extra,
        "simulation": simulation.split("|"),
        "reference": REFERENCES[int(ref)],
    }
    if not challenge:
        PROJECTS.append(dict(**scenario, id=n))
    HINTS[n] = [theory.split(". ")[0] + ".", verify]
    clues = [evidence, steps[1], theory, verify, steps[-1]]
    quiz = [assessment(line, clues[i]) for i, line in enumerate(questions)]
    COURSE[n] = dict(
        **scenario,
        id=n,
        stage=stage + 1,
        difficulty=STAGES[stage],
        module=module,
        minutes=75 if challenge else 40 + 10 * stage,
        challenge=challenge,
        tool="lab",
        equipment="Browser or disposable guests",
        ticket=ticket,
        objectives=[steps[0], verify],
        mission=mission,
        theory=theory,
        steps=steps,
        checklist=steps + [verify],
        verify=verify,
        rollback=rollback,
        questions=quiz,
        case={
            "priority": "P2" if challenge else "P3",
            "impact": mission,
            "symptom": title,
            "details": diagram,
            "timeline": "Capture the initial state, test time and handover time.",
            "escalate": "Stop if the change affects management, household access or original data. Contact the service owner.",
        },
    )


for block in (
    Path(__file__)
    .with_suffix(".lesson")
    .read_text(encoding="utf8")
    .strip()
    .split("\n\n")
):
    read(block)


def sections(u):
    return {
        "Mission": u["mission"],
        "Service path": u["diagram"],
        "Sample evidence": u["evidence"],
        "Procedure": "\n".join("- " + x for x in u["steps"]),
        "Verification": u["verify"],
        "Rollback": u["rollback"],
        "Reference": u["reference"],
    }


def draft(db, uid, u):
    return create_article(
        db,
        uid,
        Article(
            title=u["ticket"] + " · " + u["title"],
            category="Homelab / " + str(u["id"]),
            kind="Runbook",
            tags="homelab " + u["ticket"],
            body="\n\n".join("## " + k + "\n\n" + v for k, v in sections(u).items()),
        ),
    )
