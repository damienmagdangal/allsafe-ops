# Learning Pathways 2.0

**Phase 9 is available in Operations Center → Explore pathways.**
The [current catalog](unit-audit.md#pathway-coverage) lists the primary units and shared references.
The [handbook](../USER_GUIDE.md#choose-a-work-goal) explains filters and prerequisite links.
Practical placements and all 15 project briefs have links from relevant pathways.
The AI course stays optional. The [review](../roadmap/curriculum-review.md) separates existing evidence from planned assessments.

## Original design and target coverage

[Phase 0](../roadmap/allsafe-ops-career-readiness.md) · [All current modules](module-inventory.md) · [Evidence rules](competency-framework.md) · [Market mapping](job-market-gap-analysis.md)

Start with Linux administration and application support. Use data reconciliation as an early advantage.
Add hosting and freelance delivery after the learner can preserve data through an outage.
Keep cloud operations, DevOps and defensive security as selectable branches.

### Original proposal for shared pathways

Keep all six current dashboards and the Analyst Development Program. Add role views that point to stable units and evidence.
L = Linux, N = Network, S = SQL, H = Homelab, P = Proxmox, A = AI.
A reference names source material for reuse. It does not change the existing linear unlocks.
For example, L55 follows L18 in [the current order](../../allsafe_ops/pathway/__init__.py).
A new role view can offer a separate practical assessment before L55. It cannot silently unlock L55.

The following numbers identify pathways. They do not prescribe a fifteen-step sequence.
An entry requirement names a skill, not a whole previous course. A placement demonstration can meet it.
The table specifies target coverage, including additions. Proposed demonstrations require new assessment work.

| Pathway | Entry skill and existing sources | Scope to retain or add | Independent exit demonstration |
|---|---|---|---|
| 01 Linux Fundamentals | Start here. L1–7, L12, L37 | Kernel, userspace, boot overview, hierarchy, navigation, file operations, shell, environment, pipes, streams, redirection, text filters, package sources, manuals | Identify a new guest and summarize two logs. Preserve original data and report errors separately. |
| 02 Linux System Administration | Shell and files. L8–18, L31, L37–39, L55 | Accounts, groups, ownership, ACLs, sudo, processes, systemd dependencies, cron, timers, maintenance, journals, resource controls and recovery | Restore a scheduled service with least privilege. Verify output after a restart and deny an unrelated user. |
| 03 Storage Administration | Identity and safe change. L17, L19–26, L40, H3–4, P19–24 | Devices, partitioning, filesystem UUIDs, fstab, mounts, LVM, software RAID, SMART, capacity, inodes, NFS, SMB, migration and backup | Reject the wrong disk. Restore a file tree and permissions onto a fresh fixture. Prove persistent access and recovery time. |
| 04 Networking | Shell and address basics. N1–36, N43–48, L18, L25, P25–29 | TCP/IP, IPv4/6, subnets, ARP, DHCP, DNS, NAT, routes, sockets, Linux configuration, VLANs, segmentation, VPNs, firewalls, proxies and TLS | Trace a client request both ways. Restore name resolution and prove a guest network stays blocked. |
| 05 Web Hosting and Application Support | Service, network and restore basics. L27–30, N34, H7–8, S34–36 | Nginx, Apache, virtual hosts, upstreams, PHP-FPM, logs, performance, HTTP, DNS, certificates, panels, deployment, migration, email, SPF, DKIM and DMARC | Migrate a synthetic site and reverse a failed cutover. Verify TLS identity, transaction data and mail records in a private zone. |
| 06 Docker and Containers | Service, volume and port basics. L44–45, N46, H9 | Image layers, Dockerfile, Compose, environment and secrets, network, resource limits, health, logs, updates, rollback and backup | Replace a failed release. Confirm the original data survives and a late dependency recovers. |
| 07 Database Administration | Reading tables needs no Linux pass. S1–57, L29 | Filters, ordering, aggregates, GROUP BY, HAVING, joins, subqueries, duplicates, transactions, installation, PostgreSQL, MySQL, roles, connections, logs, tuning, backup and incidents | Reconcile a failed batch. Restore into a clean database and verify read and write rights through the application. |
| 08 Monitoring and Observability | Process and HTTP basics. L17, L35, L54, N31–33, S35, H12 | Metrics, logs, health, Node Exporter, Prometheus, Grafana, Alertmanager, Uptime Kuma, capacity, availability, detection, SLIs and SLOs | Detect a false green. Demonstrate alert receipt, deduplication, recovery and an honest coverage gap during shutdown. |
| 09 Linux Security Administration | Accounts, sockets and recovery. L11, L31–33, L41–42, H13–16, P30 | Least privilege, SSH, firewall, updates, authentication logs, configuration and integrity audits, security monitoring, defensive response, protected backups | Harden a disposable server without losing approved access. Prove negative controls, patch state and recovery. Document escalation. |
| 10 Automation and Scripting | Start after shell basics. L34, L49–51, N52–53, S49–50, H17 | Bash variables, conditions, loops, functions, exit status, validation, errors, logs, JSON, REST, Python, Git, Ansible, idempotence and optional n8n | Ship a health tool with test fixtures. Handle malformed data and timeouts. Demonstrate a second automation run with no unintended changes. |
| 11 Virtualization and Infrastructure | Basic inventory and networking. P1–57, H1–6, L43–44, L48 | Hypervisors, KVM, LXC concepts, Proxmox, templates, cloud-init, sizing, networks, disks, snapshots, backups, inventory, HA limits and disaster recovery | Review a clone and restore plan. Refuse an ambiguous identity and demonstrate an isolated recovery with synthetic metadata. |
| 12 Cloud Operations | Networking, security and monitoring. L52, N49–51, S52, H18 | Service models, shared responsibility, AWS and Azure compute, networks, identity, storage, security groups, load balancing, monitoring, backup, budgets, Terraform and drift | Explain a private access failure. Assess an IAM change, cost, restore and teardown in a model. Label simulated evidence explicitly. |
| 13 DevOps Fundamentals | Git, scripts, containers and recovery. L46–47, L50–54, H10, N46 | Git review, build and packaging, GitHub Actions, CI/CD, configuration, staging, rollout, verification, rollback, Kubernetes probes and documentation | Promote the same artifact through staging. Stop on a failed canary and prove rollback. Keep cluster work optional. |
| 14 Troubleshooting and Incident Management | Start in week one. L15, L36, N17, S36, Night Shift and guest tickets | Impact, priority, evidence, hypotheses, log correlation, change, recovery, communication, escalation, RCA, verification, post-incident review, prevention and runbooks | Resolve an unfamiliar incident without hints. Submit a concise user update and a technical review with an alternative hypothesis. |
| 15 Professional and Freelance Readiness | Start with first handover. SQL interview course, Workboard, KMS, dispatch-change | Interviews, assessments, discovery, scope, proposal, estimates, status updates, acceptance, maintenance terms, handover, portfolio, GitHub and incident reporting | Quote a bounded job, handle a scope change, deliver a tested rollback and explain the work in a mock interview. |

Keep [Artificial Intelligence](../AI_INVENTORY.md) as an optional sixth legacy track with its existing four branches.
A44, A47, A49–50 and A59–60 offer useful safety and observability extensions.
Keep its branch gates separate. Do not require model training for an L1 role.
Keep enterprise switching, Oracle recordings and cluster simulations available as electives.

## First twelve weeks at 7–10 hours per week

This is a recommended pilot for the future role view. It allocates 84–120 hours, including retests.
Today the existing pathway gates still apply. Use already unlocked lessons and the guest roadmap when eligible.
The entire existing catalog lists 19,325 minutes, or 322 hours and 5 minutes. At this pace that is 33–47 whole weeks.
That estimate excludes extra guest runs, portfolio editing, interviews and review. Avoid requiring the whole catalog before a first application.

| Weeks | Focus | Evidence required before increasing complexity |
|---|---|---|
| 1–2 | Take a blind file, shell, SQL and Git placement. Read manuals. Practice incident intake and redaction. | Explain host identity, parse two logs and rule out one hypothesis. Keep a decision log. |
| 3–4 | Accounts, permissions, systemd, jobs, SSH and a small Bash checker | Denied and allowed reads, a fresh job result and a script failure test |
| 5–6 | DNS, routing, HTTP, TLS, application logs and monitoring | One client trace, one rejected path and a delivered recovery notice |
| 7–8 | Filesystem pressure, PostgreSQL and restoration | Restore matching files and rows. Report duration, data loss and checksums. |
| 9–10 | Compose hosting, patching, staged change and rollback | Demonstrate a failed deployment followed by a clean rollback with intact data. |
| 11–12 | Unfamiliar shift, independent retest, interview and mock freelance handover | Submit two redacted case studies and one fixed-scope proposal. Record remaining evidence gaps. |

A seven-hour week can include one hour of reading, three hours of lab work, two hours of independent diagnosis and one hour of writing.
Use up to three extra hours for application support interviews or the selected specialization.
Reserve a single powered-on window for the lab. Spend other sessions on recorded evidence, scripts and reports.
During independent attempts, allow manuals and prior notes. Record external help honestly. Ask for hints after documenting a hypothesis.
If the server is off, rehearse the case locally. Resume practical verification when the assigned guest passes identity checks.

## Portfolio backlog

Start with the [Bayline Billing recovery assignment](practical-placements.md#client-assignment--bayline-billing) in Phase 2.
Phase 7 added these [client workbooks](career-portfolio.md#prepare-a-client-deliverable).
They are self-reviewed exercises. They cannot change verified skill levels.
Each client is fictional. Use synthetic records and protect the management path. Include rollback and costs in the estimate.

| Project and client | Hours | Proposed architecture and independent acceptance |
|---|---:|---|
| 1 Server deployment · Isla Books | 6–8 | Single Ubuntu guest with operator accounts and a timer. Reboot and prove least privilege and fresh output. |
| 2 Docker hosting · Kite Orders | 6–9 | Compose app, private DB and named volume. Recover a bad image without losing an order. |
| 3 Reverse proxy and HTTPS · Pearl Desk | 4–6 | Two private names and a proxy. Verify SNI, renewal and the correct response on each route. |
| 4 Backup and DR · Harbor Archive | 6–9 | Isolated source and clean restore target. Time recovery, compare hashes and reject a corrupt copy. |
| 5 Monitoring · Loom Dispatch | 5–8 | Exporter, Prometheus, Grafana and private receiver. Prove alert, clear and planned downtime behavior. |
| 6 Linux hardening · Beacon Finance | 5–8 | Least privilege, SSH, patch evidence and integrity check. Prove access survives and unauthorized paths fail. |
| 7 SFTP server · Bay Print | 4–6 | Two restricted synthetic tenants. Prove transfer, isolation, revocation and auditability. |
| 8 Bash toolkit · Ridge Support | 4–7 | Local scripts, fixtures and exit contract. Reproduce missing input, stale output and timeout. |
| 9 CI/CD deployment · Light Retail | 6–9 | Offline pipeline fixture or approved private staging. Validate artifact identity and rollback. |
| 10 Ansible provisioning · Campo Services | 5–8 | Two disposable inventory targets in a model or lab. Verify scope, a second clean run and drift repair. |
| 11 Proxmox administration · Pine Studio | 5–8 | Mock template, network and capacity model. Reject a reused guest number and document recovery. |
| 12 Website migration · Mira Travel | 6–10 | Two private site versions. Verify content, redirects, records and reverse cutover. |
| 13 Database recovery · Nova Billing | 5–8 | Restore PostgreSQL to a clean target. Reconcile counts, totals, role access and last transaction. |
| 14 Performance triage · River Tickets | 5–8 | Bounded load fixture with metrics and logs. Compare tail latency and data correctness before and after. |
| 15 Multi-service deployment · Southline | 10–16 | Proxy, app, database, backups and monitoring. Restore from clean state and demonstrate acceptance to a second reader. |

Each project definition should include a problem, exclusions, constraints, effort, architecture diagram, independent tasks and acceptance tests.
Require a sanitized README, validation log, rollback instructions, client walkthrough, open risks and maintenance boundary.
Use the competency weights and safety veto. Require all mandatory acceptance tests and an assessed handover.
A suggested GitHub README sequence is brief → design → reproduction → verification → recovery → limitations.
For Zchown Labs, use symptom → hypothesis → evidence → correction → proof → lesson.
Generate a private Markdown preview. Exclude attachments, raw logs, secrets, personal data, actual addresses and hidden checks.
The learner reviews and downloads the result. No automatic publication.
