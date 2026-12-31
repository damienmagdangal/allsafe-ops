"""Fictional client briefs. Version changes keep previous workbooks separate."""

from dataclasses import dataclass

from .skills import SKILLS


@dataclass(frozen=True)
class Brief:
    title: str
    client: str
    hours: tuple[int, int]
    skills: tuple[str, ...]
    goal: str
    constraint: str
    design: str
    build: str
    challenge: str
    checks: tuple[str, str, str]
    handover: str
    version: int = 1


BRIEFS = {
    "server": Brief(
        "Linux server deployment",
        "Isla Books",
        (6, 8),
        ("linux.services", "linux.identity", "linux.schedule"),
        "Deliver a daily inventory summary that survives a restart.",
        "Keep console recovery available. The operator may read reports but cannot edit the job.",
        "Ubuntu guest → systemd timer → restricted report directory",
        "Create separate operator and service accounts. Install a timer and record the initial output timestamp.",
        "Use a staging copy with a wrong output path. Compare the unit journal with the directory state.",
        (
            "A scheduled run produces a fresh report.",
            "The operator can read the report but cannot change the unit.",
            "A reboot preserves the timer and the next run succeeds.",
        ),
        "Show the operator how to verify the last run and request a rerun.",
    ),
    "docker": Brief(
        "Docker application hosting",
        "Kite Orders",
        (6, 9),
        ("app.containers", "app.release", "storage.restore"),
        "Release a new order service without losing accepted orders.",
        "Use approved local images. Keep the database private and separate data from image layers.",
        "Client → Compose application → private database → named volume",
        "Pin the image versions, define readiness checks and save one test order. Back up the volume consistently.",
        "Rehearse an unhealthy application release. Restore the previous image without replacing the volume.",
        (
            "The client creates and reads an order.",
            "The database has no published host port.",
            "The order survives rollback and container recreation.",
        ),
        "Give support the image inventory, restore procedure and a repeatable order test.",
    ),
    "https": Brief(
        "Reverse proxy and HTTPS",
        "Pearl Desk",
        (4, 6),
        ("web.proxy", "web.server", "net.dns"),
        "Serve the help desk and status page through one encrypted entry point.",
        "Use two private test names and a lab trust store. Never change public DNS or system trust.",
        "Test resolver → TLS proxy → two private upstreams",
        "Configure both names, issue test certificates and route by host. Document the renewal owner.",
        "Rehearse a certificate mismatch on a copy. Separate the TLS handshake from upstream routing.",
        (
            "Both names pass chain and hostname validation with SNI.",
            "Each host returns its own content.",
            "A replacement certificate takes effect after a safe reload.",
        ),
        "Deliver the route map, renewal calendar and certificate rollback steps.",
    ),
    "backup": Brief(
        "Backup and disaster recovery",
        "Harbor Archive",
        (6, 9),
        ("storage.restore", "storage.capacity", "ops.incident"),
        "Recover a complete archive within 30 minutes. Lose at most one hour of updates.",
        "Keep the source read-only during recovery. Use an empty destination and a separate backup copy.",
        "Hourly source snapshot → backup store → clean recovery guest",
        "Create timestamped synthetic changes. Save a manifest with checksums, ownership and permissions.",
        "Supply a corrupt duplicate to the restore check. Select a known good recovery point.",
        (
            "The corrupt copy fails verification.",
            "Restored checksums and permissions match the manifest.",
            "Recovery takes at most 30 minutes and the last record is within one hour of failure.",
        ),
        "Record the measured recovery time, lost interval and next restore drill.",
    ),
    "monitoring": Brief(
        "Infrastructure monitoring",
        "Loom Dispatch",
        (5, 8),
        ("ops.monitor", "ops.availability", "ops.logs"),
        "Notify the shift lead when dispatch transactions stop and when they recover.",
        "Use an isolated alert receiver. Send no messages to real people or webhooks.",
        "Synthetic probe and exporter → Prometheus → Grafana and Alertmanager → local receiver",
        "Chart the transaction success rate and host capacity. Define a sustained failure threshold and a clear condition.",
        "Stop the synthetic endpoint while the host stays healthy. Compare host and service signals.",
        (
            "A sustained service failure raises one grouped alert.",
            "Recovery clears the alert after a valid transaction.",
            "A scoped maintenance silence expires and unrelated alerts still arrive.",
        ),
        "Demonstrate alert ownership, the dashboard and escalation after a missed recovery.",
    ),
    "hardening": Brief(
        "Linux server hardening",
        "Beacon Finance",
        (5, 8),
        ("linux.hardening", "linux.ssh", "net.firewall"),
        "Restrict maintenance access while retaining a working recovery path.",
        "Use synthetic accounts on a disposable guest. Keep a verified local console session during changes.",
        "Isolated management client → guest firewall → SSH → restricted operator",
        "Review pending security updates, limit operator permissions and baseline a test configuration file.",
        "Compare a staged change with the approved access policy. Reject a lockout before activation.",
        (
            "An authorized login works in a fresh session.",
            "An unapproved test account lacks maintenance access.",
            "Integrity monitoring detects a changed fixture and the approved state is restored.",
        ),
        "Provide the patch record, account review date and console recovery procedure.",
    ),
    "sftp": Brief(
        "SFTP file service",
        "Bay Print",
        (4, 6),
        ("linux.access.effective", "linux.ssh", "storage.shared"),
        "Accept print files from two independent tenants.",
        "Use separate test keys. Keep chroot roots owned by root and limit writes to upload directories.",
        "Two test clients → OpenSSH internal SFTP → separate tenant directories",
        "Create restricted transfer accounts, disable shell access for them and record a transfer audit.",
        "Resolve a failed upload without broadening permissions on the chroot root.",
        (
            "A transferred file matches its source checksum.",
            "Each account is confined to its own files without a shell.",
            "Revoking a test key blocks a fresh login and leaves an audit event.",
        ),
        "Explain onboarding, emergency revocation and file retention to the print operator.",
    ),
    "bash": Brief(
        "Bash administration toolkit",
        "Ridge Support",
        (4, 7),
        ("ops.bash", "linux.shell", "ops.logs"),
        "Give on-call staff a predictable health summary for three services.",
        "Read only bounded synthetic inputs. Use a temporary output directory and no elevated privileges.",
        "Fixture reader → Bash checks → timestamped summary and exit status",
        "Define an exit contract for healthy, degraded and unknown states. Validate inputs and publish results atomically.",
        "Supply a missing file and a delayed mock probe. Prevent a stale success from replacing a failure.",
        (
            "Valid input produces a current summary and zero exit.",
            "Missing input reports unknown with a distinct nonzero exit.",
            "A delayed probe ends within the deadline without stale success.",
        ),
        "Provide usage examples, expected exit codes and a fixture test command.",
    ),
    "pipeline": Brief(
        "CI/CD deployment",
        "Light Retail",
        (6, 9),
        ("app.release", "ops.change", "ops.bash"),
        "Make each staging deployment traceable to one tested build.",
        "Use an offline runner fixture and synthetic secrets. Exclude public runners and production deployments.",
        "Local Git commit → build → tests → artifact store → isolated staging",
        "Package one build, record its digest and promote the same artifact after checks.",
        "Rehearse a failed smoke test. Block promotion and restore the previous known good artifact.",
        (
            "Failed tests block deployment.",
            "The deployed digest matches the tested build.",
            "A failed release returns to the prior version and passes a client test.",
        ),
        "Provide the release checklist, approval boundary and rollback decision log.",
    ),
    "ansible": Brief(
        "Ansible provisioning",
        "Campo Services",
        (5, 8),
        ("ops.config", "linux.packages", "ops.change"),
        "Maintain the same web service configuration on two staging nodes.",
        "Use an explicit two-node lab inventory and offline package sources. Exclude all other hosts.",
        "Local control guest → staging inventory → two disposable web nodes",
        "Write a role with variables, template validation and a change handler. Review the target list before applying.",
        "Introduce drift in one synthetic file. Repair only the affected node and compare service state.",
        (
            "Only the two approved targets appear.",
            "A second clean run reports zero changes.",
            "The drifted node returns to the baseline without restarting its peer.",
        ),
        "Explain variable precedence, dry-run limits and recovery of the previous template.",
    ),
    "proxmox": Brief(
        "Proxmox infrastructure administration",
        "Pine Studio",
        (5, 8),
        ("infra.virtual", "infra.network", "infra.backup"),
        "Plan a disposable training guest and prove recovery without affecting other workloads.",
        "Use a paper model or the local rehearsal only. Never contact a hypervisor. Budget 2 vCPU, 2 GiB RAM and 16 GiB disk.",
        "Mock template → isolated virtual network → disposable guest → separate backup",
        "Document template identity, guest identity, resource limits, network isolation and a recovery checkpoint.",
        "Model a reused guest number with a different identity. Stop the operation and reconcile the inventory.",
        (
            "A reused number alone cannot authorize a change.",
            "The diagram has no route to family services.",
            "A clean recovery restores the test record within the resource budget.",
        ),
        "Deliver the inventory, capacity calculation and a simulated recovery walkthrough.",
    ),
    "migration": Brief(
        "Website migration",
        "Mira Travel",
        (6, 10),
        ("web.server", "net.dns", "web.proxy", "ops.change"),
        "Move the booking site with a reversible cutover and no missing test bookings.",
        "Use private DNS and two isolated site copies. Freeze writes during the final synchronization.",
        "Test resolver → proxy → old or new application → copied database",
        "Inventory content, redirects and records. Stage the new site and reconcile bookings before changing the route.",
        "Rehearse a broken booking path. Reverse the cutover before reopening writes.",
        (
            "Content and redirects match the source.",
            "The private record and certificate select the expected site.",
            "The last test booking is present after reverse cutover.",
        ),
        "Give the client a cutover timeline, approval point and instructions for reopening writes.",
    ),
    "database": Brief(
        "Database backup and recovery",
        "Nova Billing",
        (5, 8),
        ("db.restore", "db.query", "db.access"),
        "Restore a PostgreSQL billing cycle without changing the source.",
        "Use only synthetic invoices. Restore into an empty, isolated database with disposable roles.",
        "Billing fixture → consistent logical backup → clean database → reconciliation report",
        "Capture an invoice count, total and last committed identifier. Back up the schema and data. Recreate least privilege.",
        "Compare an older backup with the expected closing balance. Diagnose the missing transaction before acceptance.",
        (
            "Row count and invoice total match the closing manifest.",
            "The final committed invoice is present exactly once.",
            "The reporting role can read but cannot change invoices.",
        ),
        "Deliver the reconciliation queries, recovery point and permission checks.",
    ),
    "performance": Brief(
        "Application performance triage",
        "River Tickets",
        (5, 8),
        ("linux.resources", "ops.logs", "db.performance"),
        "Reduce the 95th percentile response time below 500 ms while preserving correct results.",
        "Replay a fixed local trace with a bounded request count. Never load test a shared service.",
        "Local replay fixture → application trace → query timings and resource samples",
        "Capture a baseline, correlate slow requests with resource samples and propose one reversible change.",
        "Separate queuing delay from query time. Repeat the same workload and compare errors and latency.",
        (
            "Both runs use the same request mix and count.",
            "The final 95th percentile is below 500 ms.",
            "Response totals match and the error count does not increase.",
        ),
        "Explain the bottleneck, measurement limits and rollback threshold.",
    ),
    "stack": Brief(
        "Multi-service infrastructure deployment",
        "Southline",
        (10, 16),
        ("ops.availability", "app.containers", "storage.restore", "ops.monitor"),
        "Recover order processing from a clean deployment and demonstrate it to a second operator.",
        "Use a private, resource-limited stack with disposable data. Exclude public routes and real payment systems.",
        "Proxy → order service → database → backup store, with separate transaction monitoring",
        "Map dependencies and startup order. Deploy the stack, create a test order and capture a consistent backup.",
        "Rebuild a clean copy with a delayed database start. Verify readiness before accepting writes.",
        (
            "Readiness stays false until the database is available.",
            "The recovered order matches the backup and a new write succeeds.",
            "Monitoring detects and clears a failed transaction during the walkthrough.",
        ),
        "Provide the dependency diagram, recovery runbook, maintenance owner and unresolved risks.",
    ),
}

for brief in BRIEFS.values():
    if not brief.skills or not set(brief.skills) <= SKILLS.keys():
        raise ValueError("Unknown project skill")
