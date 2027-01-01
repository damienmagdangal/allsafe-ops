# Learning module audit

[Phase 0 decision record](../roadmap/allsafe-ops-career-readiness.md) · [Proposed pathways](pathway-catalog.md) · [Market evidence](job-market-gap-analysis.md)

The [Phase 9 unit review](unit-audit.md) now gives each unit its own decision and extra practice task.
The original module assessments below explain the subject coverage and portfolio options.

This inventory covers commit `a504d16`. It follows the loaded course order, including the IDs that appear out of numeric sequence.
The six tracks contain 57 named teaching modules, 15 stage challenges and six AI projects.
The tables identify every one of the 315 units. Separate inventories below cover guest exercises and other learning activities.

[Linux](#linux-system-administration) · [Network](#network-administration) · [SQL](#sql-and-database-support) · [Homelab](#homelab-engineering) · [Proxmox](#proxmox-ve-administration) · [AI](#artificial-intelligence)

[Guest exercises](#analyst-development-program-and-infrastructure-lab) · [Night Shift](#night-shift-and-inventory) · [AdOps](#sql-interview-preparation-and-adops) · [n8n](#external-automation-course) · [Archive](#previous-network-course)

## How to read the evidence

Each unit ID links to the lesson source at the audited revision. These are author references. Keep them outside learner-facing assessments.
L, N, S, H, P and A indicate the track. In bold audience labels, L1 and L2 refer to support tiers.

Each heading gives the proposed disposition of the whole module or gate. Each unit inherits that disposition.
The first paragraph evaluates purpose and a technical example.
The second gives the audience, difficulty, prerequisite, theory length and assessment mix.
The final paragraph identifies the gap, recommended improvement and a potential portfolio artifact.
Role labels express a recommendation. They do not imply an observed vacancy or verified skill.

Each table lists the main exercise tool and question count. A ticket code denotes practice, separate from a guest run.
The module mix counts all question types from the server. “Choice” and “multi” require selection. “Command” matches text.
“SQL” compares client result evidence. The other types test values, relationships or order.
All units have checklists. The learner can pass without checking them. Gate titles do not change this rule.
The prerequisite is the immediate predecessor. All its ancestors are also required. Multiple predecessors mean all are required.
Theory length counts words in the theory field only. It excludes examples, guides, references and exercises.
Short fields help locate compressed explanations. They cannot establish quality by themselves.

This is a source review with targeted technical checks. It does not certify every command on every distribution.
Track references link to the longer subject inventories. They include additional exercises, sources or question detail.

## Linux System Administration

[Course loader](../../allsafe_ops/linux/__init__.py) · [Existing inventory](../LINUX_INVENTORY.md)

### L1–6 · Linux Foundations · Improve

Trace shell input to a file and interpret errors. L6 correctly sorts before uniq. The single-space delimiter is fragile.

**L1, all roles** · Easy · Requires none · 270 min · Theory 42–50 words per unit · 20 questions (5 choice, 4 exact, 4 number, 3 command, 2 match, 2 order)

Early commands expose answers in recordings. Add PATH, exports, quoting, stderr, pipeline status and variable whitespace. **Portfolio idea** — A log triage script with an empty-input test.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L1](../../allsafe_ops/linux/01.lesson#L1) | Introduction to Linux Administration | Terminal Playground | 5 | SR-LNX-201 |
| [L2](../../allsafe_ops/linux/01.lesson#L24) | Linux Laboratory Setup | Terminal Playground | 3 | CHG-LNX-202 |
| [L3](../../allsafe_ops/linux/01.lesson#L45) | Terminal and Shell Fundamentals | Terminal Playground | 3 | SR-LNX-203 |
| [L4](../../allsafe_ops/linux/01.lesson#L66) | Linux Filesystem Hierarchy | Filesystem Explorer | 3 | SR-LNX-204 |
| [L5](../../allsafe_ops/linux/01.lesson#L87) | File and Directory Management | Filesystem Explorer | 3 | CHG-LNX-205 |
| [L6](../../allsafe_ops/linux/01.lesson#L108) | File Searching and Text Processing | Log analysis | 3 | SR-LNX-206 |

### L7–12 · Identity and System Management · Expand

Provision identities and control package sources. L10 applies the creation mask to the requested mode. L11 scopes sudo.

**L1, security** · Easy · Requires L6 · 270 min · Theory 34–40 words per unit · 18 questions (4 exact, 4 command, 3 number, 2 mode, 2 choice, 1 multi, 1 text, 1 order)

Prove a new login inherits membership. Require allowed and denied actions, expiry and package rollback. **Portfolio idea** — Access request with before and after checks.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L7](../../allsafe_ops/linux/02.lesson#L1) | Linux Text Editors | Configuration workbench | 3 | CHG-LNX-207 |
| [L8](../../allsafe_ops/linux/02.lesson#L22) | User Account Management | Terminal Playground | 3 | CHG-LNX-208 |
| [L9](../../allsafe_ops/linux/02.lesson#L43) | Group Management | Terminal Playground | 3 | CHG-LNX-209 |
| [L10](../../allsafe_ops/linux/02.lesson#L64) | File Ownership and Permissions | Permission calculator | 3 | INC-LNX-101 |
| [L11](../../allsafe_ops/linux/02.lesson#L85) | Administrative Privileges | Terminal Playground | 3 | CHG-LNX-211 |
| [L12](../../allsafe_ops/linux/02.lesson#L106) | Package Management | Terminal Playground | 3 | CHG-LNX-212 |

### L13–18 · Daily Server Operations · Expand

Distinguish a process, service, socket and response. L17 separates inode and byte exhaustion.

**L1, support** · Easy · Requires L12 · 270 min · Theory 37–53 words per unit · 18 questions (7 number, 3 exact, 2 choice, 2 command, 2 ip, 1 text, 1 multi)

Ten-minute inspection tasks need a persistence test. Schedule a job across downtime. Correlate scheduler, unit and endpoint evidence. **Portfolio idea** — Failed-job runbook with a timed replay.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L13](../../allsafe_ops/linux/03.lesson#L1) | Process Management | Process and service simulator | 3 | CHG-LNX-213 |
| [L14](../../allsafe_ops/linux/03.lesson#L22) | Service Management with systemd | Process and service simulator | 3 | INC-LNX-102 |
| [L15](../../allsafe_ops/linux/03.lesson#L43) | Linux Logs and Journaling | Log analysis | 3 | SR-LNX-215 |
| [L16](../../allsafe_ops/linux/03.lesson#L64) | Task Scheduling | Cron expression trainer | 3 | INC-LNX-103 |
| [L17](../../allsafe_ops/linux/03.lesson#L85) | Disk and Resource Monitoring | Storage and LVM simulator | 3 | INC-LNX-104 |
| [L18](../../allsafe_ops/linux/03.lesson#L106) | Basic Linux Networking and SSH | Terminal Playground | 3 | INC-LNX-106 |

### L55 · Restore a Department Server · Improve

Recover a department service. The combined account, directory, schedule and port checks fit an L1 handover.

**L1, support** · Easy · Requires L18 · 120 min · Theory 34 words per unit · 8 questions (2 exact, 1 text, 1 mode, 1 choice, 1 command, 1 number, 1 multi)

Eight fixed answers can pass without a repaired machine. Require an unassisted state check and next-shift note. **Portfolio idea** — Department incident report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L55](../../allsafe_ops/linux/03.lesson#L127) | Restore a Department Server | Terminal Playground | 8 | INC-LNX-001 |

### L19–24 · Storage and Filesystem Administration · Improve

Choose safe disks and restore data. L19 checks serial and mount evidence. Its last hint conflates partition UUID and filesystem identity.

**Infrastructure, recovery** · Medium · Requires L55 · 450 min · Theory 43–53 words per unit · 20 questions (8 number, 7 exact, 2 multi, 1 command, 1 choice, 1 order)

Distinguish PARTUUID from filesystem UUID. Add inode alarms, persistent mounts after restart, degraded RAID and a timed restore on bounded images. **Portfolio idea** — Storage recovery log and checksums.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L19](../../allsafe_ops/linux/04.lesson#L1) | Disks, Partitions and Block Devices | Storage and LVM simulator | 3 | CHG-LNX-219 |
| [L20](../../allsafe_ops/linux/04.lesson#L22) | Filesystem Administration | Configuration workbench | 3 | CHG-LNX-220 |
| [L21](../../allsafe_ops/linux/04.lesson#L43) | Logical Volume Management | Storage and LVM simulator | 3 | CHG-LNX-221 |
| [L22](../../allsafe_ops/linux/04.lesson#L64) | RAID and Storage Redundancy | Storage and LVM simulator | 3 | CHG-LNX-222 |
| [L23](../../allsafe_ops/linux/04.lesson#L85) | Storage Diagnostics and Recovery | Log analysis | 5 | INC-LNX-111 |
| [L24](../../allsafe_ops/linux/04.lesson#L108) | Backup and Restore Administration | Terminal Playground | 3 | INC-LNX-115 |

### L25–30 · Linux Infrastructure Services · Expand

Trace web, file and DB requests. L27 distinguishes syntax from a reachable upstream. Its Python fixture serves a file.

**Hosting, application support** · Medium · Requires L24 · 450 min · Theory 36–45 words per unit · 18 questions (6 number, 4 exact, 3 choice, 2 ip, 1 order, 1 text, 1 multi)

Add a real dynamic response, PHP-FPM, Apache parity, migration, renewal, mail authentication and application-user restore tests. **Portfolio idea** — HTTPS migration acceptance record.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L25](../../allsafe_ops/linux/05.lesson#L1) | Persistent Network Configuration | Configuration workbench | 3 | CHG-LNX-225 |
| [L26](../../allsafe_ops/linux/05.lesson#L22) | Network File Services | Terminal Playground | 3 | INC-LNX-107 |
| [L27](../../allsafe_ops/linux/05.lesson#L43) | Web Server Administration | Configuration workbench | 3 | INC-LNX-109 |
| [L28](../../allsafe_ops/linux/05.lesson#L64) | Reverse Proxies and Certificate Management | Configuration workbench | 3 | INC-LNX-114 |
| [L29](../../allsafe_ops/linux/05.lesson#L85) | Database Administration Fundamentals | Terminal Playground | 3 | INC-LNX-110 |
| [L30](../../allsafe_ops/linux/05.lesson#L106) | Application Support and Deployment | Process and service simulator | 3 | INC-LNX-119 |

### L31–36 · Security, Monitoring and Automation · Reorganize

Apply ACLs, protect access and monitor a service. L34 warns that a function can mask failures. L35 tests a scrape gap.

**L1, security, DevOps** · Medium · Requires L30 · 450 min · Theory 35–52 words per unit · 18 questions (5 exact, 4 choice, 4 number, 2 command, 1 mode, 1 order, 1 cidr)

Move Bash and diagnostic reasoning before the first incident. Test every collector exit, monitoring delivery and lockout recovery. **Portfolio idea** — Health checker with a failure matrix.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L31](../../allsafe_ops/linux/06.lesson#L1) | Advanced Permissions and Access Control | Permission calculator | 3 | INC-LNX-108 |
| [L32](../../allsafe_ops/linux/06.lesson#L22) | Linux System Hardening | Configuration workbench | 3 | CHG-LNX-232 |
| [L33](../../allsafe_ops/linux/06.lesson#L43) | Linux Firewall Administration | Configuration workbench | 3 | CHG-LNX-233 |
| [L34](../../allsafe_ops/linux/06.lesson#L64) | Bash Scripting and Administrative Automation | Bash playground | 3 | CHG-LNX-234 |
| [L35](../../allsafe_ops/linux/06.lesson#L85) | Monitoring and Alerting | Performance dashboard | 3 | INC-LNX-118 |
| [L36](../../allsafe_ops/linux/06.lesson#L106) | Advanced Troubleshooting and Incident Management | Log analysis | 3 | INC-LNX-105 |

### L56 · Deploy and Recover an Application Server · Expand

Recover a deployed server. Checks include data count, trust, segmentation and monitoring.

**Hosting, infrastructure** · Medium · Requires L36 · 240 min · Theory 41 words per unit · 9 questions (3 number, 2 exact, 1 text, 1 choice, 1 order, 1 multi)

Verify a changing transaction, data integrity and denied access independently. An answer about 42 rows is insufficient. **Portfolio idea** — Release, restore and rollback pack.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L56](../../allsafe_ops/linux/06.lesson#L127) | Deploy and Recover an Application Server | Process and service simulator | 9 | CHG-LNX-001 |

### L37–42 · Advanced Linux Engineering and L2 Operations · Reorganize

Recover boot and reason about pressure. L38 compares paging and PSI. L40 separates data and metadata capacity.

**L2, security** · Hard · Requires L56 · 600 min · Theory 42–54 words per unit · 18 questions (6 number, 5 exact, 3 choice, 2 order, 2 multi)

Teach boot order before service diagnosis. Keep rescue, cgroups, identity and evidence correlation at L2. Add stale baseline variants. **Portfolio idea** — Recovery timeline with resource measurements.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L37](../../allsafe_ops/linux/07.lesson#L1) | Linux Boot Process and System Recovery | Configuration workbench | 3 | INC-LNX-116 |
| [L38](../../allsafe_ops/linux/07.lesson#L22) | Linux Performance Engineering | Performance dashboard | 3 | INC-LNX-117 |
| [L39](../../allsafe_ops/linux/07.lesson#L43) | Kernel and Resource Management | Process and service simulator | 3 | CHG-LNX-239 |
| [L40](../../allsafe_ops/linux/07.lesson#L64) | Advanced Storage Engineering | Storage and LVM simulator | 3 | INC-LNX-112 |
| [L41](../../allsafe_ops/linux/07.lesson#L85) | Enterprise Identity and Authentication | Log analysis | 3 | SR-LNX-241 |
| [L42](../../allsafe_ops/linux/07.lesson#L106) | Enterprise Logging and Security Operations | Log analysis | 3 | SR-LNX-242 |

### L43–48 · Virtualization, Containers and Reliability · Expand

Keep data through replacement and failover. L45 distinguishes volume lifetime from the container. L46 distinguishes readiness and restart.

**Cloud, DevOps** · Hard · Requires L42 · 600 min · Theory 37–50 words per unit · 18 questions (9 number, 3 exact, 2 order, 2 choice, 1 command, 1 text)

One Compose topic compresses build, data and rollback. Add image builds, dependency health, resource caps, data recovery and alert continuity. **Portfolio idea** — Compose service with rollback evidence.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L43](../../allsafe_ops/linux/08.lesson#L1) | Proxmox and KVM Administration | Terminal Playground | 3 | CHG-LNX-243 |
| [L44](../../allsafe_ops/linux/08.lesson#L22) | LXC and Container Administration | Filesystem Explorer | 3 | CHG-LNX-244 |
| [L45](../../allsafe_ops/linux/08.lesson#L43) | Docker and Docker Compose | Configuration workbench | 3 | INC-LNX-113 |
| [L46](../../allsafe_ops/linux/08.lesson#L64) | Kubernetes Fundamentals | Configuration workbench | 3 | CHG-LNX-246 |
| [L47](../../allsafe_ops/linux/08.lesson#L85) | High Availability and Load Balancing | Process and service simulator | 3 | CHG-LNX-247 |
| [L48](../../allsafe_ops/linux/08.lesson#L106) | Disaster Recovery and Business Continuity | Log analysis | 3 | CHG-LNX-248 |

### L49–54 · Cloud, DevOps and Infrastructure Automation · Reorganize

Review, automate and release. L51 checks the second run. L52 calculates an output without a provider. L53 rehearses a shell deployment.

**Cloud, DevOps** · Hard · Requires L48 · 600 min · Theory 47–52 words per unit · 19 questions (8 number, 3 choice, 2 exact, 2 command, 2 multi, 1 text, 1 order)

Move Git earlier. Split real workflow review, IAM, network, budget and drift tests. Avoid equating a plan with a deployed service. **Portfolio idea** — Reviewed pipeline and costed change plan.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L49](../../allsafe_ops/linux/09.lesson#L1) | Python for Linux Administration | Terminal Playground | 3 | CHG-LNX-249 |
| [L50](../../allsafe_ops/linux/09.lesson#L22) | Git and Configuration Management | Terminal Playground | 3 | CHG-LNX-250 |
| [L51](../../allsafe_ops/linux/09.lesson#L43) | Ansible and Fleet Administration | Configuration workbench | 3 | INC-LNX-120 |
| [L52](../../allsafe_ops/linux/09.lesson#L64) | Cloud Administration and Infrastructure as Code | Terminal Playground | 3 | CHG-LNX-252 |
| [L53](../../allsafe_ops/linux/09.lesson#L85) | CI/CD and Application Operations | Bash playground | 3 | CHG-LNX-253 |
| [L54](../../allsafe_ops/linux/09.lesson#L106) | Site Reliability Engineering and Automated Operations | Performance dashboard | 4 | INC-LNX-154 |

### L57 · Enterprise Linux Operations Platform · Expand

Accept a multi-service environment. Data, failover and policy criteria support a useful client brief.

**L2, freelance** · Hard · Requires L54 · 360 min · Theory 47 words per unit · 10 questions (5 number, 2 exact, 1 choice, 1 order, 1 multi)

Split the six-hour project into restartable milestones. Require an independent rebuild and acceptance by a second reader. **Portfolio idea** — Client architecture, service objectives and recovery dossier.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [L57](../../allsafe_ops/linux/09.lesson#L128) | Enterprise Linux Operations Platform | Log analysis | 10 | PRJ-LNX-001 |

## Network Administration

[Course loader](../../allsafe_ops/pathway/__init__.py) · [Existing inventory](../NETWORK_INVENTORY.md)

### N1–6 · Understanding networks · Retain

Locate a failing layer. N5 links MAC learning and ARP. A single capture cannot establish all paths.

**Infrastructure, L1** · Easy · Requires none · 270 min · Theory 50–71 words per unit · 20 questions (7 choice, 3 text, 3 number, 2 match, 1 exact, 1 multi, 1 order, 1 cidr, 1 ip)

Rotate the failing edge. Ask for one observation that rules out a cabling fault. **Portfolio idea** — Annotated packet path.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N1](../../allsafe_ops/pathway/easy.py#L10) | Introduction to Computer Networks | Troubleshooting terminal | 5 | SR-NET-101 |
| [N2](../../allsafe_ops/pathway/easy.py#L66) | Network Topologies | Troubleshooting terminal | 3 | — |
| [N3](../../allsafe_ops/pathway/easy.py#L106) | OSI and TCP/IP Models | Packet inspection | 3 | — |
| [N4](../../allsafe_ops/pathway/easy.py#L146) | Ethernet and Physical Connectivity | Troubleshooting terminal | 3 | INC-NET-104 |
| [N5](../../allsafe_ops/pathway/easy.py#L185) | MAC Addresses, ARP and Switching | Packet inspection | 3 | — |
| [N6](../../allsafe_ops/pathway/easy.py#L226) | IPv4 Addressing | CIDR trainer | 3 | — |

### N7–12 · Addressing and protocols · Improve

Explain addressing, leases and lookups. N8 uses a link-local next hop. N12 distinguishes an upstream answer from cache.

**L1, hosting** · Easy · Requires N6 · 270 min · Theory 51–65 words per unit · 20 questions (5 ip, 5 number, 3 choice, 2 text, 2 order, 2 match, 1 cidr)

Add dual-stack client failure, negative caching and renewal evidence. Grade a client lookup after repair. **Portfolio idea** — Dual-stack DNS and DHCP trace.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N7](../../allsafe_ops/pathway/easy.py#L266) | Subnetting and CIDR | CIDR trainer | 3 | — |
| [N8](../../allsafe_ops/pathway/easy.py#L305) | IPv6 Fundamentals | Troubleshooting terminal | 3 | — |
| [N9](../../allsafe_ops/pathway/easy.py#L343) | TCP, UDP and ICMP | Packet inspection | 3 | — |
| [N10](../../allsafe_ops/pathway/easy.py#L384) | Ports and Network Services | Troubleshooting terminal | 3 | — |
| [N11](../../allsafe_ops/pathway/easy.py#L423) | DHCP Fundamentals | Packet inspection | 3 | INC-NET-111 |
| [N12](../../allsafe_ops/pathway/easy.py#L464) | DNS Fundamentals | Packet inspection | 5 | INC-NET-112 |

### N13–18 · Practical network operations · Reorganize

Trace routes and listeners. N16 names the WSL NAT assumption. N17 combines lookup with HTTP.

**Support, infrastructure** · Easy · Requires N12 · 325 min · Theory 43–50 words per unit · 20 questions (5 ip, 5 text, 4 choice, 3 exact, 2 number, 1 cidr)

Teach the N17 method before subnet drills. Make WSL a platform option. Require return-path evidence. **Portfolio idea** — Connectivity triage checklist.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N13](../../allsafe_ops/pathway/easy.py#L518) | Routing Fundamentals | Routing simulator | 3 | — |
| [N14](../../allsafe_ops/pathway/easy.py#L559) | NAT and Internet Connectivity | Packet inspection | 3 | — |
| [N15](../../allsafe_ops/pathway/easy.py#L599) | Linux Network Administration | Troubleshooting terminal | 3 | — |
| [N16](../../allsafe_ops/pathway/easy.py#L639) | Windows and WSL Networking | Troubleshooting terminal | 3 | — |
| [N17](../../allsafe_ops/pathway/easy.py#L677) | Network Troubleshooting Fundamentals | Troubleshooting terminal | 3 | INC-NET-117 |
| [N18](../../allsafe_ops/pathway/easy.py#L717) | Proxmox Network Discovery and Virtual Networking | Troubleshooting terminal | 5 | CHG-NET-118 |

### N55 · Restore Network Connectivity · Improve

Restore a client request. Three stages separate reachability, naming and application health.

**Support** · Easy · Requires N18 · 120 min · Theory 38 words per unit · 5 questions (2 ip, 1 cidr, 1 multi, 1 number)

Require the three observed outcomes on a new topology. Do not rely on the five stored answers. **Portfolio idea** — Client restoration timeline.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N55](../../allsafe_ops/pathway/easy.py#L772) | Restore Network Connectivity | Troubleshooting terminal | 5 | INC-NET-001 |

### N19–24 · Switching and segmentation · Consolidate

Separate tags and routing. N21 distinguishes ingress PVID and egress tags. N23 covers a firewall restore.

**Infrastructure** · Medium · Requires N55 · 415 min · Theory 41–48 words per unit · 18 questions (6 number, 6 choice, 2 text, 2 exact, 1 cidr, 1 ip)

Share the VLAN model with H5 and P26. Require management isolation and two traffic directions after a change. **Portfolio idea** — Port plan and tested flow matrix.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N19](../../allsafe_ops/pathway/medium.py#L16) | Managed and Unmanaged Switches | VLAN simulator | 3 | — |
| [N20](../../allsafe_ops/pathway/medium.py#L56) | VLAN Fundamentals | VLAN simulator | 3 | — |
| [N21](../../allsafe_ops/pathway/medium.py#L96) | Access Ports, Trunks and PVIDs | VLAN simulator | 3 | — |
| [N22](../../allsafe_ops/pathway/medium.py#L137) | Proxmox VLAN-Aware Networking | VLAN simulator | 3 | — |
| [N23](../../allsafe_ops/pathway/medium.py#L181) | pfSense Administration | Troubleshooting terminal | 3 | — |
| [N24](../../allsafe_ops/pathway/medium.py#L221) | Inter-VLAN Routing | Routing simulator | 3 | — |

### N25–30 · Network security and services · Expand

Diagnose rules, split DNS and tunnels. N26 tests a denied flow. Rule interpretation depends on product and state.

**Security, hosting** · Medium · Requires N24 · 420 min · Theory 42–56 words per unit · 18 questions (4 number, 3 choice, 3 text, 3 ip, 2 exact, 2 cidr, 1 multi)

Compare pfSense with a Linux host firewall. Include existing connections, IPv6 and resolver leakage in a synthetic network. **Portfolio idea** — Access review with negative probes.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N25](../../allsafe_ops/pathway/medium.py#L263) | Firewall Fundamentals | Firewall simulator | 3 | SR-NET-125 |
| [N26](../../allsafe_ops/pathway/medium.py#L304) | pfSense Firewall Administration | Firewall simulator | 3 | CHG-NET-126 |
| [N27](../../allsafe_ops/pathway/medium.py#L348) | Advanced DHCP and DNS Administration | Packet inspection | 3 | — |
| [N28](../../allsafe_ops/pathway/medium.py#L387) | Wireless Networking | Troubleshooting terminal | 3 | — |
| [N29](../../allsafe_ops/pathway/medium.py#L426) | Wireless VLAN Segmentation | VLAN simulator | 3 | — |
| [N30](../../allsafe_ops/pathway/medium.py#L468) | VPN Administration | Routing simulator | 3 | — |

### N31–36 · Monitoring and service delivery · Expand

Use packet evidence, rates, logs and TLS. N31 avoids assuming an unseen reply never existed.

**Support, hosting** · Medium · Requires N30 · 390 min · Theory 43–52 words per unit · 20 questions (10 number, 5 choice, 4 text, 1 exact)

Handoff to a common monitoring exercise. Require a probe, alert receipt, stale-data detection and resolution event. **Portfolio idea** — Correlated request trace and dashboard.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N31](../../allsafe_ops/pathway/medium.py#L509) | Packet Analysis | Packet inspection | 3 | — |
| [N32](../../allsafe_ops/pathway/medium.py#L549) | Network Monitoring | Troubleshooting terminal | 3 | INC-NET-132 |
| [N33](../../allsafe_ops/pathway/medium.py#L588) | Centralized Network Logging | Troubleshooting terminal | 3 | — |
| [N34](../../allsafe_ops/pathway/medium.py#L626) | Reverse Proxies and TLS | Troubleshooting terminal | 3 | — |
| [N35](../../allsafe_ops/pathway/medium.py#L665) | Network Storage Services | Firewall simulator | 3 | — |
| [N36](../../allsafe_ops/pathway/medium.py#L706) | Network Performance Troubleshooting | Troubleshooting terminal | 5 | INC-NET-136 |

### N56 · Implement Network Segmentation · Improve

Implement segmentation. N56 includes six leases and allowed and blocked service paths.

**Infrastructure, security** · Medium · Requires N36 · 210 min · Theory 61 words per unit · 5 questions (1 cidr, 1 ip, 1 multi, 1 number, 1 order)

The VLAN tool assists design. Require fresh clients, DNS, inbound and return traffic tests on an isolated model. **Portfolio idea** — Network change acceptance sheet.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N56](../../allsafe_ops/pathway/medium.py#L758) | Implement Network Segmentation | VLAN simulator | 5 | CHG-NET-001 |

### N37–42 · Enterprise network infrastructure · Retain

Evaluate redundancy and convergence. N39 does not assume one flow gets aggregate bond throughput.

**Infrastructure L2** · Hard · Requires N56 · 540 min · Theory 47–58 words per unit · 18 questions (7 number, 6 text, 3 ip, 1 choice, 1 exact)

Keep advanced switching optional for application support. Add a measured failover window and single-host failure analysis. **Portfolio idea** — Failure-domain design review.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N37](../../allsafe_ops/pathway/hard.py#L11) | Enterprise Network Architecture | Troubleshooting terminal | 3 | — |
| [N38](../../allsafe_ops/pathway/hard.py#L50) | Spanning Tree Protocol | Troubleshooting terminal | 3 | — |
| [N39](../../allsafe_ops/pathway/hard.py#L89) | Link Aggregation and NIC Bonding | Troubleshooting terminal | 3 | — |
| [N40](../../allsafe_ops/pathway/hard.py#L129) | Advanced Routing | Routing simulator | 3 | — |
| [N41](../../allsafe_ops/pathway/hard.py#L168) | Dynamic Routing | Routing simulator | 3 | — |
| [N42](../../allsafe_ops/pathway/hard.py#L207) | High Availability and Redundancy | Troubleshooting terminal | 3 | INC-NET-142 |

### N43–48 · Advanced infrastructure operations · Improve

Locate an unhealthy backend and trace policy. N43 tests routing to the survivor. N46 includes selectors.

**L2, DevOps** · Hard · Requires N42 · 540 min · Theory 46–56 words per unit · 18 questions (5 number, 4 choice, 3 text, 2 ip, 1 cidr, 1 exact, 1 match, 1 multi)

Add one stale endpoint and a failed application behind an open port. Require cross-layer evidence. **Portfolio idea** — Load balancer incident review.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N43](../../allsafe_ops/pathway/hard.py#L246) | Load Balancing | Packet inspection | 3 | — |
| [N44](../../allsafe_ops/pathway/hard.py#L287) | Quality of Service and Traffic Management | Troubleshooting terminal | 3 | — |
| [N45](../../allsafe_ops/pathway/hard.py#L325) | Advanced Linux Networking | Firewall simulator | 3 | — |
| [N46](../../allsafe_ops/pathway/hard.py#L365) | Container Networking | Firewall simulator | 3 | — |
| [N47](../../allsafe_ops/pathway/hard.py#L406) | Infrastructure Network Security | Firewall simulator | 3 | — |
| [N48](../../allsafe_ops/pathway/hard.py#L447) | Enterprise Network Troubleshooting | Routing simulator | 3 | INC-NET-148 |

### N49–54 · Cloud and network automation · Consolidate

Design a private path and reconcile drift. N52 includes distinct invalid-input status. N53 checks a repeat run.

**Cloud, DevOps** · Hard · Requires N48 · 540 min · Theory 48–64 words per unit · 20 questions (6 number, 4 choice, 2 cidr, 2 text, 2 ip, 2 exact, 1 multi, 1 order)

Share scripting and IaC mechanics with L49–52. Add IAM versus network denial and drift review. **Portfolio idea** — Hybrid network review and change diff.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N49](../../allsafe_ops/pathway/hard.py#L487) | Cloud Networking Fundamentals | Routing simulator | 3 | — |
| [N50](../../allsafe_ops/pathway/hard.py#L527) | Cloud Network Security and Connectivity | Firewall simulator | 3 | — |
| [N51](../../allsafe_ops/pathway/hard.py#L567) | Hybrid Cloud Networking | Routing simulator | 3 | INC-NET-151 |
| [N52](../../allsafe_ops/pathway/hard.py#L608) | Network Automation with Python and Bash | Troubleshooting terminal | 3 | INC-NET-152 |
| [N53](../../allsafe_ops/pathway/hard.py#L661) | Infrastructure as Code and Configuration Management | VLAN simulator | 3 | — |
| [N54](../../allsafe_ops/pathway/hard.py#L700) | Network Observability and Automated Operations | Troubleshooting terminal | 5 | CHG-NET-154 |

### N57 · Enterprise Network Deployment · Expand

Validate enterprise reachability. N57 includes a restored route and service probe.

**Infrastructure L2** · Hard · Requires N54 · 360 min · Theory 52 words per unit · 5 questions (1 cidr, 1 ip, 1 choice, 1 number, 1 multi)

Require a new prefix, asymmetric failure and failed client observation. Split the long session into resumable stages. **Portfolio idea** — Routing and rollback handover.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [N57](../../allsafe_ops/pathway/hard.py#L753) | Enterprise Network Deployment | Routing simulator | 5 | PRJ-NET-001 |

## SQL and Database Support

[Course loader](../../allsafe_ops/sql/course.py) · [Existing inventory](../SQL_INVENTORY.md)

### S1–6 · Relational Database Foundations · Retain

Link keys, constraints and connection context. S6 distinguishes an Oracle service mismatch from an instance issue.

**Application support** · Easy · Requires none · 180 min · Theory 46–55 words per unit · 18 questions (7 choice, 6 text, 4 number, 1 multi)

Offer a practical data-governance placement task. Require a least-privilege connection and a broken relationship explanation. **Portfolio idea** — Schema and connection checklist.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S1](../../allsafe_ops/sql/01.lesson#L1) | Introduction to Databases | Database Explorer | 3 | SR-DB-201 |
| [S2](../../allsafe_ops/sql/01.lesson#L13) | Database Architecture | Application architecture | 3 | SR-DB-202 |
| [S3](../../allsafe_ops/sql/01.lesson#L25) | Tables and Relationships | Database Explorer | 3 | SR-DB-203 |
| [S4](../../allsafe_ops/sql/01.lesson#L37) | SQL Data Types | Database Explorer | 3 | SR-DB-204 |
| [S5](../../allsafe_ops/sql/01.lesson#L49) | Constraints and Data Integrity | Database Explorer | 3 | SR-DB-205 |
| [S6](../../allsafe_ops/sql/01.lesson#L61) | Database Clients and Connections | Diagnostic terminal | 3 | SR-DB-206 |

### S7–12 · Essential SQL Queries · Improve

Filter and sort safely. S12 treats NULL separately. S10 uses task 4 with time-sensitive proof serialization.

**Application support** · Easy · Requires S6 · 180 min · Theory 33–41 words per unit · 19 questions (7 sql, 5 text, 4 choice, 2 number, 1 multi)

Correct timestamp handling before placement. Require deterministic tie-breaking and blank versus missing data. **Portfolio idea** — Reproducible support query pack.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S7](../../allsafe_ops/sql/02.lesson#L1) | SELECT and FROM | Query lab | 3 | SR-DB-207 |
| [S8](../../allsafe_ops/sql/02.lesson#L13) | WHERE and Comparison Operators | Query lab | 3 | SR-DB-208 |
| [S9](../../allsafe_ops/sql/02.lesson#L25) | AND, OR, NOT and Operator Precedence | Query lab | 3 | SR-DB-209 |
| [S10](../../allsafe_ops/sql/02.lesson#L37) | DISTINCT, ORDER BY and Row Limiting | Query lab | 3 | SR-DB-210 |
| [S11](../../allsafe_ops/sql/02.lesson#L49) | LIKE, IN and BETWEEN | Query lab | 3 | SR-DB-211 |
| [S12](../../allsafe_ops/sql/02.lesson#L61) | NULL, IS NULL and COALESCE | Query lab | 4 | SR-DB-212 |

### S13–18 · Data Investigation · Improve

Control fan-out and date windows. S17 correctly relates Manila midnight to 16:00 UTC the day before.

**Support, reporting** · Easy · Requires S12 · 180 min · Theory 32–41 words per unit · 19 questions (7 sql, 5 number, 4 text, 3 choice)

Task 17 has a time-zone regression. Add a cross-midnight fixture with duplicates and require a reconciled total. **Portfolio idea** — Daily discrepancy brief.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S13](../../allsafe_ops/sql/03.lesson#L1) | COUNT, SUM, AVG, MIN and MAX | Query lab | 3 | SR-DB-213 |
| [S14](../../allsafe_ops/sql/03.lesson#L13) | GROUP BY and HAVING | Query lab | 3 | SR-DB-214 |
| [S15](../../allsafe_ops/sql/03.lesson#L25) | INNER JOIN | JOIN visualizer | 3 | SR-DB-215 |
| [S16](../../allsafe_ops/sql/03.lesson#L37) | LEFT JOIN and Missing Records | JOIN visualizer | 3 | SR-DB-216 |
| [S17](../../allsafe_ops/sql/03.lesson#L49) | Date, Time and Timestamp Queries | Query lab | 4 | SR-DB-217 |
| [S18](../../allsafe_ops/sql/03.lesson#L62) | CASE Expressions and Basic Data Analysis | Query lab | 3 | SR-DB-218 |

### S55 · Investigate Incorrect Advertising Reports · Improve

Explain an incorrect report. S55 distinguishes missing records from zero and includes eight executable prompts.

**Application support** · Easy · Requires S18 · 75 min · Theory 38 words per unit · 10 questions (8 sql, 1 number, 1 choice)

Retest on unseen synthetic data with different business keys. Require an explanation of impact and scope. **Portfolio idea** — Reconciliation report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S55](../../allsafe_ops/sql/03.lesson#L74) | Investigate Incorrect Advertising Reports | JOIN visualizer | 10 | INC-DB-001 |

### S19–24 · Intermediate SQL and Data Quality · Expand

Find duplicates across sources. S24 distinguishes repeated references from repeated successes. S21 reuses task 21.

**Data operations, support** · Medium · Requires S55 · 270 min · Theory 33–41 words per unit · 22 questions (8 text, 7 sql, 4 choice, 2 number, 1 multi)

Fix date proofs. Add conflicting partial retries and require an idempotent reconciliation plan before any write. **Portfolio idea** — Duplicate-payment decision record.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S19](../../allsafe_ops/sql/04.lesson#L1) | Multiple Table JOINs | JOIN visualizer | 4 | SR-DB-219 |
| [S20](../../allsafe_ops/sql/04.lesson#L14) | Subqueries and Correlated Subqueries | Query lab | 3 | SR-DB-220 |
| [S21](../../allsafe_ops/sql/04.lesson#L26) | Common Table Expressions | Query lab | 3 | SR-DB-221 |
| [S22](../../allsafe_ops/sql/04.lesson#L38) | UNION, UNION ALL, INTERSECT and Set Operations | Query lab | 4 | SR-DB-222 |
| [S23](../../allsafe_ops/sql/04.lesson#L51) | String Functions and Data Cleaning | Query lab | 4 | SR-DB-223 |
| [S24](../../allsafe_ops/sql/04.lesson#L64) | Duplicate Detection and Data Reconciliation | Query lab | 4 | SR-DB-224 |

### S25–30 · Database Administration Fundamentals · Expand

Operate transactions, grants and backups. S26 models visibility. S30 includes a count and financial total.

**DB support, L1** · Medium · Requires S24 · 270 min · Theory 39–46 words per unit · 19 questions (8 text, 7 choice, 3 number, 1 sql)

Verify a restore into a separate database as the application role. Add failed writes and a safe rollback. **Portfolio idea** — PostgreSQL restore drill.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S25](../../allsafe_ops/sql/05.lesson#L1) | INSERT, UPDATE and DELETE in Disposable Labs | Query lab | 3 | SR-DB-225 |
| [S26](../../allsafe_ops/sql/05.lesson#L13) | Transactions, COMMIT, ROLLBACK and ACID | Transaction simulator | 3 | SR-DB-226 |
| [S27](../../allsafe_ops/sql/05.lesson#L25) | Database Users, Roles and Permissions | Diagnostic terminal | 3 | SR-DB-227 |
| [S28](../../allsafe_ops/sql/05.lesson#L37) | Indexes and Query Performance | Performance simulator | 3 | SR-DB-228 |
| [S29](../../allsafe_ops/sql/05.lesson#L49) | Views, Stored Procedures, Functions and Triggers | Query lab | 4 | SR-DB-229 |
| [S30](../../allsafe_ops/sql/05.lesson#L62) | Database Backups and Restore Fundamentals | Application architecture | 3 | SR-DB-230 |

### S31–36 · Application and Database Support · Expand

Distinguish client, server and pool incidents. S32 and S33 use recorded engine evidence. S35 uses task 31.

**Application support** · Medium · Requires S30 · 270 min · Theory 37–43 words per unit · 19 questions (7 number, 6 text, 2 sql, 2 choice, 2 multi)

Fix time proofs. Add disposable PostgreSQL installation, role, pool and log checks. Keep vendor recordings as comparisons. **Portfolio idea** — Database incident runbook.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S31](../../allsafe_ops/sql/06.lesson#L1) | PostgreSQL Administration and Diagnostics | Diagnostic terminal | 3 | SR-DB-231 |
| [S32](../../allsafe_ops/sql/06.lesson#L13) | MySQL Administration and Diagnostics | Diagnostic terminal | 3 | SR-DB-232 |
| [S33](../../allsafe_ops/sql/06.lesson#L25) | Oracle Administration and Diagnostics | Diagnostic terminal | 3 | SR-DB-233 |
| [S34](../../allsafe_ops/sql/06.lesson#L37) | Application Database Connectivity | Application architecture | 3 | SR-DB-234 |
| [S35](../../allsafe_ops/sql/06.lesson#L49) | Database Monitoring and Alerting | Diagnostic terminal | 4 | SR-DB-235 |
| [S36](../../allsafe_ops/sql/06.lesson#L62) | Application Support Troubleshooting | Diagnostic terminal | 3 | SR-DB-236 |

### S56 · Advertising Platform Experiences Intermittent Failures · Improve

Resolve intermittent latency. S56 checks latency, pool capacity and application behavior.

**Application support** · Medium · Requires S36 · 100 min · Theory 65 words per unit · 9 questions (4 number, 2 sql, 2 choice, 1 multi)

Two query tasks plus fixed questions cannot prove recovery. Test repeated requests across a workload window. **Portfolio idea** — Latency review with timeline.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S56](../../allsafe_ops/sql/06.lesson#L74) | Advertising Platform Experiences Intermittent Failures | Diagnostic terminal | 9 | INC-DB-002 |

### S37–42 · Advanced SQL and Performance · Improve

Investigate plans and locking. S40 allows a different scan choice. S42 separates transaction visibility levels.

**L2, application support** · Hard · Requires S56 · 360 min · Theory 41–49 words per unit · 21 questions (8 text, 7 choice, 3 sql, 3 number)

Fix task 34. Compare measured plans on two data sizes and verify a non-destructive wait resolution. **Portfolio idea** — Plan comparison and lock timeline.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S37](../../allsafe_ops/sql/07.lesson#L1) | Advanced Common Table Expressions | Query lab | 4 | SR-DB-237 |
| [S38](../../allsafe_ops/sql/07.lesson#L14) | Window Functions and Analytical SQL | Query lab | 4 | SR-DB-238 |
| [S39](../../allsafe_ops/sql/07.lesson#L27) | Query Execution Plans | Performance simulator | 3 | SR-DB-239 |
| [S40](../../allsafe_ops/sql/07.lesson#L39) | Index Design and Optimization | Performance simulator | 4 | SR-DB-240 |
| [S41](../../allsafe_ops/sql/07.lesson#L52) | Database Locks, Blocking and Deadlocks | Transaction simulator | 3 | SR-DB-241 |
| [S42](../../allsafe_ops/sql/07.lesson#L64) | Transactions and Isolation Levels | Transaction simulator | 3 | SR-DB-242 |

### S43–48 · Database Reliability and Enterprise Operations · Expand

Distinguish lag, access and restore points. S45 checks an invoice control total and cutover approval.

**Infrastructure, recovery** · Hard · Requires S42 · 360 min · Theory 38–44 words per unit · 20 questions (9 choice, 3 number, 3 text, 3 sql, 2 multi)

Require a disposable point-in-time restore with a missing transaction control and measured recovery objectives. **Portfolio idea** — Recovery rehearsal report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S43](../../allsafe_ops/sql/08.lesson#L1) | Database Storage and Capacity Management | Diagnostic terminal | 3 | SR-DB-243 |
| [S44](../../allsafe_ops/sql/08.lesson#L13) | Database Maintenance and Statistics | Performance simulator | 4 | SR-DB-244 |
| [S45](../../allsafe_ops/sql/08.lesson#L26) | Backup, Recovery and Point-in-Time Recovery | Application architecture | 3 | SR-DB-245 |
| [S46](../../allsafe_ops/sql/08.lesson#L38) | Replication and High Availability | Application architecture | 3 | SR-DB-246 |
| [S47](../../allsafe_ops/sql/08.lesson#L50) | Database Security and Access Auditing | Diagnostic terminal | 3 | SR-DB-247 |
| [S48](../../allsafe_ops/sql/08.lesson#L62) | Advanced Database Incident Investigation | Diagnostic terminal | 4 | SR-DB-248 |

### S49–54 · Cloud, Data Operations and Automation · Consolidate

Link probes to pipeline freshness. S51 retains the watermark and uses task 21. S54 includes an error budget.

**Cloud, automation** · Hard · Requires S48 · 360 min · Theory 39–44 words per unit · 20 questions (6 choice, 5 number, 5 text, 3 sql, 1 multi)

Fix time proofs. Share Bash and alert routing. Require a repeatable replay with duplicate protection. **Portfolio idea** — ETL freshness monitor and incident note.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S49](../../allsafe_ops/sql/09.lesson#L1) | Bash Scripting for Database Health Checks | Diagnostic terminal | 3 | SR-DB-249 |
| [S50](../../allsafe_ops/sql/09.lesson#L13) | Python for Database Administration | Query lab | 3 | SR-DB-250 |
| [S51](../../allsafe_ops/sql/09.lesson#L25) | Data Pipelines, ETL and Data Quality Monitoring | Query lab | 4 | SR-DB-251 |
| [S52](../../allsafe_ops/sql/09.lesson#L38) | Cloud Database Administration | Application architecture | 3 | SR-DB-252 |
| [S53](../../allsafe_ops/sql/09.lesson#L50) | Database Observability and Automated Alerting | Diagnostic terminal | 3 | SR-DB-253 |
| [S54](../../allsafe_ops/sql/09.lesson#L62) | Application Reliability and Database Operations | Query lab | 4 | SR-DB-254 |

### S57 · Enterprise Advertising Platform Reliability · Expand

Restore a reporting stack. S57 includes waits, lag, freshness and totals.

**Application support L2** · Hard · Requires S54 · 150 min · Theory 71 words per unit · 10 questions (4 sql, 3 number, 1 text, 1 choice, 1 multi)

Client-generated results cannot verify server state. Require external application probes and sign-off on data completeness. **Portfolio idea** — End-to-end data incident case study.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [S57](../../allsafe_ops/sql/09.lesson#L75) | Enterprise Advertising Platform Reliability | Application architecture | 10 | PRJ-DB-001 |

## Homelab Engineering

[Course loader](../../allsafe_ops/homelab.py) · [Existing inventory](../HOMELAB_INVENTORY.md)

### H1–2 · Proxmox and recovery · Consolidate

Identify the management path and backup scope. H2 separates bind mounts from guest backups.

**Infrastructure** · Easy · Requires none · 80 min · Theory 28–35 words per unit · 6 questions (3 choice, 2 text, 1 number)

Link P5 and P31–36. Check an isolated recovery including separately protected data. **Portfolio idea** — Recovery dependency map.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H1](../../allsafe_ops/homelab.lesson#L1) | Map the M70q management path | Incident simulation and optional guest lab | 3 | LAB-HL-001 |
| [H2](../../allsafe_ops/homelab.lesson#L14) | Restore a Proxmox backup | Incident simulation and optional guest lab | 3 | LAB-HL-002 |

### H3–4 · NAS and storage health · Improve

Distinguish I/O faults and read-only state. H4 models mirror capacity before overhead.

**Storage support** · Easy · Requires H2 · 80 min · Theory 29–30 words per unit · 6 questions (3 number, 2 choice, 1 text)

Require an escalation decision using SMART trends, controller evidence and a known-good restore. Use synthetic telemetry. **Portfolio idea** — Storage health decision log.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H3](../../allsafe_ops/homelab.lesson#L27) | Diagnose disk and controller faults | Incident simulation and optional guest lab | 3 | LAB-HL-003 |
| [H4](../../allsafe_ops/homelab.lesson#L40) | Plan NAS capacity and ZFS recovery | Incident simulation and optional guest lab | 3 | LAB-HL-004 |

### H5–6 · VLANs and pfSense · Consolidate

Trace VLAN tags and pfSense rules. H6 qualifies normal ingress behavior.

**Infrastructure, security** · Easy · Requires H4 · 80 min · Theory 29 words per unit · 6 questions (2 number, 2 choice, 2 text)

Use N21 and N26 as shared concepts. Include wrong-interface and stale-session tests. **Portfolio idea** — Restricted network acceptance matrix.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H5](../../allsafe_ops/homelab.lesson#L53) | Build an isolated VLAN test | Incident simulation and optional guest lab | 3 | LAB-HL-005 |
| [H6](../../allsafe_ops/homelab.lesson#L66) | Enforce a pfSense access policy | Incident simulation and optional guest lab | 3 | LAB-HL-006 |

### H55 · Recover the lab network · Improve

Recover an isolated clone network. H55 addresses duplicate identity after restore.

**Infrastructure** · Easy · Requires H6 · 75 min · Theory 27 words per unit · 5 questions (2 number, 2 choice, 1 text)

Require proof that management stays unreachable and client access returns. Capture the last good state. **Portfolio idea** — Isolated recovery checklist.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H55](../../allsafe_ops/homelab.lesson#L79) | Recover the lab network | Incident simulation and optional guest lab | 5 | INC-HL-001 |

### H7–8 · Private service delivery · Consolidate

Resolve a name and route HTTPS. H8 separates TLS termination from upstream behavior.

**Hosting** · Medium · Requires H55 · 100 min · Theory 31–32 words per unit · 6 questions (2 text, 2 choice, 2 number)

Use the N34 and L28 evidence contract. Add wrong SNI and resolver-cache variants. **Portfolio idea** — Private service diagram and certificate test.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H7](../../allsafe_ops/homelab.lesson#L94) | Resolve private names with Pi-hole | Incident simulation and optional guest lab | 3 | LAB-HL-007 |
| [H8](../../allsafe_ops/homelab.lesson#L107) | Publish HTTPS through a private proxy | Incident simulation and optional guest lab | 3 | LAB-HL-008 |

### H9–10 · Containers and orchestration · Reorganize

Trace volume persistence and a Service selector. H10 uses EndpointSlice evidence.

**DevOps** · Medium · Requires H8 · 100 min · Theory 29–31 words per unit · 6 questions (3 text, 2 choice, 1 number)

Separate Compose recovery from optional Kubernetes. Gate orchestration on persistent-data checks. **Portfolio idea** — Deployment dependency map.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H9](../../allsafe_ops/homelab.lesson#L120) | Operate a Docker Compose service | Incident simulation and optional guest lab | 3 | LAB-HL-009 |
| [H10](../../allsafe_ops/homelab.lesson#L133) | Route Kubernetes traffic to PostgreSQL | Incident simulation and optional guest lab | 3 | LAB-HL-010 |

### H11–12 · Recovery and observability · Expand

Match restored metadata to files. H12 models alert timing.

**Monitoring, infrastructure** · Medium · Requires H10 · 100 min · Theory 32 words per unit · 6 questions (3 text, 2 choice, 1 number)

Add delayed alerts, offline windows and proven receipt. Test a restored application through its client. **Portfolio idea** — Restore and alert acceptance report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H11](../../allsafe_ops/homelab.lesson#L146) | Recover Nextcloud files and metadata | Incident simulation and optional guest lab | 3 | LAB-HL-011 |
| [H12](../../allsafe_ops/homelab.lesson#L159) | Monitor the host and route alerts | Incident simulation and optional guest lab | 3 | LAB-HL-012 |

### H56 · Repair a failed application rollout · Improve

Diagnose a rollout beyond process health. H56 compares the request path.

**Support** · Medium · Requires H12 · 75 min · Theory 28 words per unit · 5 questions (2 number, 2 choice, 1 text)

Require an expected data response under the old and new release plus a denied operation. **Portfolio idea** — Rollback decision record.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H56](../../allsafe_ops/homelab.lesson#L172) | Repair a failed application rollout | Incident simulation and optional guest lab | 5 | INC-HL-002 |

### H13–14 · Secure remote access · Improve

Separate WireGuard reachability from SSH identity. H13 explains AllowedIPs.

**Security** · Hard · Requires H56 · 120 min · Theory 26–30 words per unit · 6 questions (3 number, 2 choice, 1 text)

Verify peer scope, denied networks, revocation and fallback using isolated peers. **Portfolio idea** — Remote support access plan.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H13](../../allsafe_ops/homelab.lesson#L187) | Limit remote access with WireGuard | Incident simulation and optional guest lab | 3 | LAB-HL-013 |
| [H14](../../allsafe_ops/homelab.lesson#L200) | Audit management access | Incident simulation and optional guest lab | 3 | LAB-HL-014 |

### H15–16 · Enterprise identity · Retain

Trace AD and LDAP identity. H15 uses DNS records and time. H16 maps roles separately.

**Enterprise support** · Hard · Requires H14 · 120 min · Theory 31 words per unit · 6 questions (3 text, 2 choice, 1 number)

Keep optional for hosting. Add expired membership evidence and a minimum-access review. **Portfolio idea** — Identity escalation note.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H15](../../allsafe_ops/homelab.lesson#L213) | Diagnose Active Directory sign-in | Incident simulation and optional guest lab | 3 | LAB-HL-015 |
| [H16](../../allsafe_ops/homelab.lesson#L226) | Map LDAP identities to database roles | Incident simulation and optional guest lab | 3 | LAB-HL-016 |

### H17–18 · Infrastructure automation · Consolidate

Review inventory and a Terraform plan. A plan describes intent and can become stale.

**DevOps, cloud** · Hard · Requires H16 · 120 min · Theory 32–35 words per unit · 6 questions (2 text, 2 number, 2 choice)

Share L51–52. Require a second run, approved inventory and a rejected destructive diff. **Portfolio idea** — Automation change review.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H17](../../allsafe_ops/homelab.lesson#L239) | Automate checks with Ansible | Incident simulation and optional guest lab | 3 | LAB-HL-017 |
| [H18](../../allsafe_ops/homelab.lesson#L252) | Review Terraform plans and recovery | Incident simulation and optional guest lab | 3 | LAB-HL-018 |

### H57 · Restore a segmented homelab · Expand

Recover a segmented service. H57 requires matched files and database state.

**Freelance, infrastructure** · Hard · Requires H18 · 75 min · Theory 34 words per unit · 5 questions (3 number, 1 choice, 1 text)

Require a client walkthrough and verification after simulated interruption. Keep the exercise separate from real inventory. **Portfolio idea** — Client recovery handbook.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [H57](../../allsafe_ops/homelab.lesson#L265) | Restore a segmented homelab | Incident simulation and optional guest lab | 5 | PRJ-HL-001 |

## Proxmox VE Administration

[Course loader](../../allsafe_ops/proxmox.py) · [Existing inventory](../PROXMOX_INVENTORY.md)

### P1–6 · Inspect the node · Improve

Separate management, guest and disk identity. P1 distinguishes kernel and manager versions. Version strings are recorded examples.

**Infrastructure** · Easy · Requires none · 270 min · Theory 25–39 words per unit · 18 questions (6 choice, 5 exact, 4 text, 3 number)

Add a version-neutral path and refuse changes without a console route and current reserve check. **Portfolio idea** — Read-only baseline and management map.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P1](../../allsafe_ops/proxmox.lesson#L1) | Establish a 9.2 baseline for VE 9.3 | Diagnostic console | 3 | LAB-PVE-001 |
| [P2](../../allsafe_ops/proxmox.lesson#L14) | Check host readiness and resource reserves | Diagnostic console | 3 | LAB-PVE-002 |
| [P3](../../allsafe_ops/proxmox.lesson#L27) | Plan a safe installation | Diagnostic console | 3 | LAB-PVE-003 |
| [P4](../../allsafe_ops/proxmox.lesson#L40) | Trace a failed web console request | Diagnostic console | 3 | LAB-PVE-004 |
| [P5](../../allsafe_ops/proxmox.lesson#L53) | Protect the management bridge | Diagnostic console | 3 | LAB-PVE-005 |
| [P6](../../allsafe_ops/proxmox.lesson#L66) | Map guests and configuration files | Diagnostic console | 3 | LAB-PVE-006 |

### P7–12 · Operate virtual machines · Expand

Operate VM boot, sizing and cloud-init. P12 requires distinct network identities on copies.

**Infrastructure** · Easy · Requires P6 · 270 min · Theory 26–33 words per unit · 18 questions (7 choice, 4 exact, 3 number, 2 text, 1 command, 1 ip)

Require a clone identity checklist, unique guest credentials and a verified clean reset. Use mock metadata first. **Portfolio idea** — Template acceptance sheet.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P7](../../allsafe_ops/proxmox.lesson#L79) | Build an isolated Ubuntu VM | Diagnostic console | 3 | LAB-PVE-007 |
| [P8](../../allsafe_ops/proxmox.lesson#L92) | Diagnose firmware and boot order | Diagnostic console | 3 | LAB-PVE-008 |
| [P9](../../allsafe_ops/proxmox.lesson#L105) | Size virtual CPU and memory | Diagnostic console | 3 | LAB-PVE-009 |
| [P10](../../allsafe_ops/proxmox.lesson#L118) | Inspect VirtIO devices | Diagnostic console | 3 | LAB-PVE-010 |
| [P11](../../allsafe_ops/proxmox.lesson#L131) | Restore guest agent communication | Diagnostic console | 3 | LAB-PVE-011 |
| [P12](../../allsafe_ops/proxmox.lesson#L144) | Create a reusable cloud-init template | Diagnostic console | 3 | LAB-PVE-012 |

### P13–18 · Operate Linux containers · Retain

Differentiate LXC and VM isolation. P16 accounts for bind-mounted data outside a guest copy.

**Infrastructure** · Easy · Requires P12 · 270 min · Theory 21–29 words per unit · 18 questions (7 number, 5 choice, 2 command, 2 text, 2 exact)

Keep LXC education simulation-only for incidents. Compare a missing mount with a UID mapping error. **Portfolio idea** — Container recovery scope record.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P13](../../allsafe_ops/proxmox.lesson#L157) | Choose between LXC and KVM | Diagnostic console | 3 | LAB-PVE-013 |
| [P14](../../allsafe_ops/proxmox.lesson#L170) | Provision a disposable container | Diagnostic console | 3 | LAB-PVE-014 |
| [P15](../../allsafe_ops/proxmox.lesson#L183) | Diagnose unprivileged user mappings | Diagnostic console | 3 | LAB-PVE-015 |
| [P16](../../allsafe_ops/proxmox.lesson#L196) | Distinguish volumes and bind mounts | Diagnostic console | 3 | LAB-PVE-016 |
| [P17](../../allsafe_ops/proxmox.lesson#L209) | Test container resource limits | Diagnostic console | 3 | LAB-PVE-017 |
| [P18](../../allsafe_ops/proxmox.lesson#L222) | Recover a container service | Diagnostic console | 3 | LAB-PVE-018 |

### P55 · Recover the Allsafe training server · Improve

Recover boot, network and HTTP in sequence. P55 requires a support handover.

**L1, infrastructure** · Easy · Requires P18 · 90 min · Theory 23 words per unit · 8 questions (4 exact, 2 number, 1 multi, 1 order)

Require fault reproduction and a changed service response from a client. Current drill remains simulated. **Portfolio idea** — Training server restoration timeline.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P55](../../allsafe_ops/proxmox.lesson#L235) | Recover the Allsafe training server | Recovery simulation | 8 | INC-PVE-001 |

### P19–24 · Storage and capacity · Expand

Assess thin provisioning and I/O faults. P20 distinguishes data from metadata headroom.

**Infrastructure, storage** · Medium · Requires P55 · 360 min · Theory 24–32 words per unit · 18 questions (6 text, 5 choice, 5 number, 1 exact, 1 order)

Add a refusal when either limit is unknown. Model snapshot growth during recovery. **Portfolio idea** — Capacity forecast and admission decision.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P19](../../allsafe_ops/proxmox.lesson#L253) | Read the storage inventory | Diagnostic console | 3 | LAB-PVE-019 |
| [P20](../../allsafe_ops/proxmox.lesson#L266) | Monitor LVM-thin headroom | Diagnostic console | 3 | LAB-PVE-020 |
| [P21](../../allsafe_ops/proxmox.lesson#L279) | Interpret ZFS health and snapshots | Diagnostic console | 3 | LAB-PVE-021 |
| [P22](../../allsafe_ops/proxmox.lesson#L292) | Investigate a missing NFS target | Diagnostic console | 3 | LAB-PVE-022 |
| [P23](../../allsafe_ops/proxmox.lesson#L305) | Expand a guest disk safely | Diagnostic console | 3 | LAB-PVE-023 |
| [P24](../../allsafe_ops/proxmox.lesson#L318) | Trace a storage timeout | Diagnostic console | 3 | LAB-PVE-024 |

### P25–30 · Virtual networking and access · Consolidate

Validate separation and delegated rights. P30 includes permitted reads and denied power changes.

**Security, networking** · Medium · Requires P24 · 360 min · Theory 22–30 words per unit · 18 questions (7 number, 5 choice, 3 exact, 3 text)

Share N22 and H5. Add a second NIC, routing and token-scope regression using model fixtures. **Portfolio idea** — Network and access evidence matrix.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P25](../../allsafe_ops/proxmox.lesson#L331) | Create a private virtual switch | Diagnostic console | 3 | LAB-PVE-025 |
| [P26](../../allsafe_ops/proxmox.lesson#L344) | Separate test VLANs | Diagnostic console | 3 | LAB-PVE-026 |
| [P27](../../allsafe_ops/proxmox.lesson#L357) | Trace a pfSense virtual trunk | Diagnostic console | 3 | LAB-PVE-027 |
| [P28](../../allsafe_ops/proxmox.lesson#L370) | Plan a software-defined network | Diagnostic console | 3 | LAB-PVE-028 |
| [P29](../../allsafe_ops/proxmox.lesson#L383) | Test firewall scope and direction | Diagnostic console | 3 | LAB-PVE-029 |
| [P30](../../allsafe_ops/proxmox.lesson#L396) | Delegate least privilege | Diagnostic console | 3 | LAB-PVE-030 |

### P31–36 · Backup and recovery · Expand

Test retention and backup identity. P34 rejects a reused VMID as proof of identity.

**Infrastructure, recovery** · Medium · Requires P30 · 360 min · Theory 23–37 words per unit · 18 questions (6 choice, 5 text, 3 number, 2 exact, 1 multi, 1 order)

Add an independent copy, failed thaw, restore collision and application integrity test. **Portfolio idea** — Restore point and recovery target comparison.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P31](../../allsafe_ops/proxmox.lesson#L409) | Choose a backup mode | Diagnostic console | 3 | LAB-PVE-031 |
| [P32](../../allsafe_ops/proxmox.lesson#L422) | Schedule backups and predict retention | Diagnostic console | 3 | LAB-PVE-032 |
| [P33](../../allsafe_ops/proxmox.lesson#L435) | Design a Proxmox Backup Server target | Diagnostic console | 3 | LAB-PVE-033 |
| [P34](../../allsafe_ops/proxmox.lesson#L448) | Distinguish guest identities in VE 9.3 | Diagnostic console | 3 | LAB-PVE-034 |
| [P35](../../allsafe_ops/proxmox.lesson#L461) | Restore to an unused guest ID | Diagnostic console | 3 | LAB-PVE-035 |
| [P36](../../allsafe_ops/proxmox.lesson#L474) | Measure recovery objectives | Diagnostic console | 3 | LAB-PVE-036 |

### P56 · Restore a private reporting service · Improve

Restore a private application. P56 compares matching data and denied access.

**Infrastructure** · Medium · Requires P36 · 90 min · Theory 27 words per unit · 8 questions (4 number, 1 text, 1 exact, 1 multi, 1 choice)

Verify a complete client transaction and isolated management plane. Use a second identity on retest. **Portfolio idea** — Private application change report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P56](../../allsafe_ops/proxmox.lesson#L487) | Restore a private reporting service | Recovery simulation | 8 | CHG-PVE-001 |

### P37–42 · Updates and observability · Improve

Assess update safety and telemetry. P38 rejects a bad package plan. P42 models time after resume.

**Infrastructure L2** · Hard · Requires P56 · 450 min · Theory 24–32 words per unit · 18 questions (7 text, 6 choice, 2 exact, 2 number, 1 command)

Record exact supported versions. Add stale monitoring after offline periods and explicit stop decisions. **Portfolio idea** — Maintenance go or no-go review.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P37](../../allsafe_ops/proxmox.lesson#L505) | Audit VE 9 repositories | Diagnostic console | 3 | LAB-PVE-037 |
| [P38](../../allsafe_ops/proxmox.lesson#L518) | Rehearse a 9.2 to 9.3 update | Diagnostic console | 3 | LAB-PVE-038 |
| [P39](../../allsafe_ops/proxmox.lesson#L531) | Correlate task logs and journals | Diagnostic console | 3 | LAB-PVE-039 |
| [P40](../../allsafe_ops/proxmox.lesson#L544) | Route operational alerts | Diagnostic console | 3 | LAB-PVE-040 |
| [P41](../../allsafe_ops/proxmox.lesson#L557) | Separate CPU and I/O pressure | Diagnostic console | 3 | LAB-PVE-041 |
| [P42](../../allsafe_ops/proxmox.lesson#L570) | Check time after resume | Diagnostic console | 3 | LAB-PVE-042 |

### P43–48 · Cluster and availability simulations · Retain

Analyze quorum, lag and availability. P48 explains the single-chassis failure domain.

**Infrastructure L2** · Hard · Requires P42 · 450 min · Theory 24–32 words per unit · 18 questions (7 text, 6 number, 4 choice, 1 multi)

Keep fault reasoning simulated. Add a second failure during maintenance. Never infer physical HA from one server. **Portfolio idea** — Availability design critique.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P43](../../allsafe_ops/proxmox.lesson#L583) | Model cluster membership | Diagnostic console | 3 | LAB-PVE-043 |
| [P44](../../allsafe_ops/proxmox.lesson#L596) | Calculate quorum during a partition | Diagnostic console | 3 | LAB-PVE-044 |
| [P45](../../allsafe_ops/proxmox.lesson#L609) | Measure replication lag | Diagnostic console | 3 | LAB-PVE-045 |
| [P46](../../allsafe_ops/proxmox.lesson#L622) | Plan safe HA failover | Diagnostic console | 3 | LAB-PVE-046 |
| [P47](../../allsafe_ops/proxmox.lesson#L635) | Check live migration compatibility | Diagnostic console | 3 | LAB-PVE-047 |
| [P48](../../allsafe_ops/proxmox.lesson#L648) | Model Ceph failure domains | Diagnostic console | 3 | LAB-PVE-048 |

### P49–54 · Infrastructure engineering · Expand

Review API identity and recovery. P49 rejects ID-only correlation. P50 tests token denial in recorded data.

**Automation, security** · Hard · Requires P48 · 450 min · Theory 25–43 words per unit · 18 questions (5 text, 5 number, 4 choice, 1 multi, 1 exact, 1 ip, 1 order)

Use a mock API to test stale ownership, rate limits, interruption and task reconciliation. Keep PVE credentials outside training. **Portfolio idea** — Bounded automation design and test evidence.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P49](../../allsafe_ops/proxmox.lesson#L661) | Inspect the Proxmox API | Diagnostic console | 3 | LAB-PVE-049 |
| [P50](../../allsafe_ops/proxmox.lesson#L674) | Review API token permissions | Diagnostic console | 3 | LAB-PVE-050 |
| [P51](../../allsafe_ops/proxmox.lesson#L687) | Standardize template deployments | Diagnostic console | 3 | LAB-PVE-051 |
| [P52](../../allsafe_ops/proxmox.lesson#L700) | Plan resource affinity and spare capacity | Diagnostic console | 3 | LAB-PVE-052 |
| [P53](../../allsafe_ops/proxmox.lesson#L713) | Automate a read-only health report | Diagnostic console | 3 | LAB-PVE-053 |
| [P54](../../allsafe_ops/proxmox.lesson#L726) | Rehearse complete node recovery | Diagnostic console | 3 | LAB-PVE-054 |

### P57 · Recover after a simulated VE 9.3 change · Expand

Recover a simulated version change. P57 includes monitoring freshness and recovery objectives.

**Infrastructure L2** · Hard · Requires P54 · 90 min · Theory 28 words per unit · 8 questions (3 number, 2 multi, 2 choice, 1 exact)

Add a stop condition when the recovered guest differs. Require client acceptance after a second restart. **Portfolio idea** — Recovery exercise review with risks.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [P57](../../allsafe_ops/proxmox.lesson#L739) | Recover after a simulated VE 9.3 change | Recovery simulation | 8 | PRJ-PVE-001 |

## Artificial Intelligence

[Course loader](../../allsafe_ops/ai.py) · [Existing inventory](../AI_INVENTORY.md)

### A1–5 · Problem framing and data · Retain

Define decisions and handle missing samples. A2 distinguishes absent observations from zero.

**Optional data operations** · Easy · Requires none · 125 min · Theory 37–42 words per unit · 15 questions (8 choice, 7 decimal)

Use a held-out ticket batch. Check whether absence indicates a telemetry fault. **Portfolio idea** — Data quality note.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A1](../../allsafe_ops/ai.lesson#L1) | Rules, predictions and human decisions | Python experiment | 3 | LAB-AI-001 |
| [A2](../../allsafe_ops/ai.lesson#L9) | Python records and aggregation | Python experiment | 3 | LAB-AI-002 |
| [A3](../../allsafe_ops/ai.lesson#L17) | Missing values and duplicate keys | Python experiment | 3 | LAB-AI-003 |
| [A4](../../allsafe_ops/ai.lesson#L25) | Distributions and robust statistics | Python experiment | 3 | LAB-AI-004 |
| [A5](../../allsafe_ops/ai.lesson#L33) | Probability and sampling | Python experiment | 3 | LAB-AI-005 |

### A6–10 · Mathematics and validation · Retain

Separate training and evaluation data. A9 excludes test readings from fitting.

**Optional analytics** · Easy · Requires A5 · 125 min · Theory 36–40 words per unit · 15 questions (8 choice, 7 decimal)

Test leakage on a second sample. Keep the mathematics outside core Linux gates. **Portfolio idea** — Split and baseline worksheet.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A6](../../allsafe_ops/ai.lesson#L41) | Vectors and weighted features | Python experiment | 3 | LAB-AI-006 |
| [A7](../../allsafe_ops/ai.lesson#L49) | Matrices and batch inference | Python experiment | 3 | LAB-AI-007 |
| [A8](../../allsafe_ops/ai.lesson#L57) | Derivatives and gradient descent | Python experiment | 3 | LAB-AI-008 |
| [A9](../../allsafe_ops/ai.lesson#L65) | Training, validation and test splits | Python experiment | 3 | LAB-AI-009 |
| [A10](../../allsafe_ops/ai.lesson#L73) | Baselines and class imbalance | Python experiment | 3 | LAB-AI-010 |

### A11–15 · Supervised learning · Retain

Calculate classification errors. A13 distinguishes recall and precision denominators.

**Optional analytics** · Easy · Requires A10 · 125 min · Theory 34–37 words per unit · 15 questions (8 decimal, 7 choice)

Require an error analysis on a new class balance and an operational decision. **Portfolio idea** — Classifier error report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A11](../../allsafe_ops/ai.lesson#L81) | Linear regression | Python experiment | 3 | LAB-AI-011 |
| [A12](../../allsafe_ops/ai.lesson#L89) | Logistic classification | Python experiment | 3 | LAB-AI-012 |
| [A13](../../allsafe_ops/ai.lesson#L97) | Confusion matrices and recall | Python experiment | 3 | LAB-AI-013 |
| [A14](../../allsafe_ops/ai.lesson#L105) | Residuals and loss functions | Python experiment | 3 | LAB-AI-014 |
| [A15](../../allsafe_ops/ai.lesson#L113) | Nearest neighbors and distance | Python experiment | 3 | LAB-AI-015 |

### A16–20 · Decisions and responsible AI · Improve

Review fairness and constraints. A19 points out subgroup differences hidden by aggregation.

**Optional incident support** · Easy · Requires A15 · 125 min · Theory 33–39 words per unit · 15 questions (9 choice, 6 decimal)

Replace one recognition question with a review decision that names an affected group and fallback. **Portfolio idea** — Policy and model card.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A16](../../allsafe_ops/ai.lesson#L121) | Clustering without labels | Python experiment | 3 | LAB-AI-016 |
| [A17](../../allsafe_ops/ai.lesson#L129) | Decision trees and interpretable rules | Python experiment | 3 | LAB-AI-017 |
| [A18](../../allsafe_ops/ai.lesson#L137) | Neural networks and activation | Python experiment | 3 | LAB-AI-018 |
| [A19](../../allsafe_ops/ai.lesson#L145) | Fairness, privacy and model documentation | Python experiment | 3 | LAB-AI-019 |
| [A20](../../allsafe_ops/ai.lesson#L153) | Search, planning and constraints | Python experiment | 3 | LAB-AI-020 |

### A61 · Triage the overnight queue · Improve

Choose a queue threshold. A61 compares missed incidents and false alarms on six labels.

**Optional incident support** · Easy · Requires A20 · 95 min · Theory 44 words per unit · 8 questions (4 decimal, 4 choice)

Test a changed incident cost and a new shift. Require the handover artifact in addition to quiz results. **Portfolio idea** — Queue policy memo.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A61](../../allsafe_ops/ai_projects.lesson#L1) | Triage the overnight queue | Enterprise project | 8 | INC-AI-001 |

### A21–25 · Model selection and forecasting · Retain

Evaluate forecasting and anomaly metrics. A24 shows the impact of older observations on a rising series.

**Optional monitoring** · Medium · Requires A61 · 200 min · Theory 32–38 words per unit · 15 questions (8 choice, 7 decimal)

Test rolling windows with a seasonal shift. Compare against a simple baseline. **Portfolio idea** — Capacity forecast notebook.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A21](../../allsafe_ops/ai.lesson#L161) | Cross-validation and tuning | Python experiment | 3 | LAB-AI-021 |
| [A22](../../allsafe_ops/ai.lesson#L169) | Regularization and overfitting | Python experiment | 3 | LAB-AI-022 |
| [A23](../../allsafe_ops/ai.lesson#L177) | Random forests and ensemble decisions | Python experiment | 3 | LAB-AI-023 |
| [A24](../../allsafe_ops/ai.lesson#L185) | Time series and rolling forecasts | Python experiment | 3 | LAB-AI-024 |
| [A25](../../allsafe_ops/ai.lesson#L193) | Robust anomaly detection | Python experiment | 3 | LAB-AI-025 |

### A26–30 · Inference and experiments · Retain

Interpret small experiments. A29 shows the limited precision of three pairs.

**Optional analytics** · Medium · Requires A25 · 200 min · Theory 35–43 words per unit · 15 questions (8 decimal, 7 choice)

Use supplied code with a new holdout. Require uncertainty and reproducibility notes. **Portfolio idea** — Experiment record.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A26](../../allsafe_ops/ai.lesson#L201) | Principal components and feature compression | Python experiment | 3 | LAB-AI-026 |
| [A27](../../allsafe_ops/ai.lesson#L209) | Bayesian reasoning and base rates | Python experiment | 3 | LAB-AI-027 |
| [A28](../../allsafe_ops/ai.lesson#L217) | Reinforcement learning and rewards | Python experiment | 3 | LAB-AI-028 |
| [A29](../../allsafe_ops/ai.lesson#L225) | Paired trials and randomization | Python experiment | 3 | LAB-AI-029 |
| [A30](../../allsafe_ops/ai.lesson#L233) | Research design and ablation | Python experiment | 3 | LAB-AI-030 |

### A62 · Reproduce the latency study · Improve

Compare paired latency errors. A62 retains adverse batches in the main report.

**Optional performance support** · Medium · Requires A30 · 95 min · Theory 38 words per unit · 8 questions (5 choice, 3 decimal)

Check a reproduced notebook and an independent sensitivity analysis. **Portfolio idea** — Latency benchmark critique.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A62](../../allsafe_ops/ai_projects.lesson#L15) | Reproduce the latency study | Enterprise project | 8 | EXP-AI-002 |

### A31–35 · Neural network engineering · Retain

Trace dimensions, gradients and checkpoints. A34 separates a minimum from later observations.

**Optional ML engineering** · Medium · Requires A61 · 200 min · Theory 36–40 words per unit · 15 questions (10 decimal, 5 choice)

Move measured memory and checkpoint costs into an optional application exercise. **Portfolio idea** — Checkpoint and resource worksheet.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A31](../../allsafe_ops/ai.lesson#L241) | Tensors and dense layers | Python experiment | 3 | LAB-AI-031 |
| [A32](../../allsafe_ops/ai.lesson#L249) | Backpropagation and the chain rule | Python experiment | 3 | LAB-AI-032 |
| [A33](../../allsafe_ops/ai.lesson#L257) | Optimization and training loops | Python experiment | 3 | LAB-AI-033 |
| [A34](../../allsafe_ops/ai.lesson#L265) | Generalization and checkpoint selection | Python experiment | 3 | LAB-AI-034 |
| [A35](../../allsafe_ops/ai.lesson#L273) | Convolution and image features | Python experiment | 3 | LAB-AI-035 |

### A36–40 · Vision and sequence models · Retain

Interpret sequence attention and noise. A40 distinguishes a simplified update from learned estimation.

**Optional ML engineering** · Medium · Requires A35 · 200 min · Theory 36–44 words per unit · 15 questions (8 choice, 7 decimal)

Keep outside infrastructure readiness. Require failure cases for an unseen input. **Portfolio idea** — Model limitations note.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A36](../../allsafe_ops/ai.lesson#L281) | Image augmentation and invariance | Python experiment | 3 | LAB-AI-036 |
| [A37](../../allsafe_ops/ai.lesson#L289) | Sequence models and recurrent state | Python experiment | 3 | LAB-AI-037 |
| [A38](../../allsafe_ops/ai.lesson#L297) | Attention and transformers | Python experiment | 3 | LAB-AI-038 |
| [A39](../../allsafe_ops/ai.lesson#L305) | Autoencoders and latent spaces | Python experiment | 3 | LAB-AI-039 |
| [A40](../../allsafe_ops/ai.lesson#L313) | Generative models and denoising | Python experiment | 3 | LAB-AI-040 |

### A63 · Select a sensor checkpoint · Improve

Select a checkpoint by validation loss. A63 makes the single-weight assumption explicit.

**Optional ML engineering** · Medium · Requires A40 · 95 min · Theory 39 words per unit · 8 questions (5 decimal, 3 choice)

Require a second learning rate and actual rollback demonstration on synthetic data. **Portfolio idea** — Checkpoint selection report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A63](../../allsafe_ops/ai_projects.lesson#L29) | Select a sensor checkpoint | Enterprise project | 8 | EXP-AI-003 |

### A41–45 · Language model applications · Improve

Budget context and validate structured output. A44 rejects an additional action field.

**Optional AI operations** · Hard · Requires A61 · 225 min · Theory 33–40 words per unit · 15 questions (9 choice, 6 decimal)

Add schema-valid but out-of-policy proposals. Require a deterministic fallback. **Portfolio idea** — Structured response test suite.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A41](../../allsafe_ops/ai.lesson#L321) | Tokenization and context windows | Python experiment | 3 | LAB-AI-041 |
| [A42](../../allsafe_ops/ai.lesson#L329) | Embeddings and similarity | Python experiment | 3 | LAB-AI-042 |
| [A43](../../allsafe_ops/ai.lesson#L337) | Sampling and repeatable evaluation | Python experiment | 3 | LAB-AI-043 |
| [A44](../../allsafe_ops/ai.lesson#L345) | Prompt design and structured outputs | Python experiment | 3 | LAB-AI-044 |
| [A45](../../allsafe_ops/ai.lesson#L353) | Retrieval pipelines and chunking | Python experiment | 3 | LAB-AI-045 |

### A46–50 · Retrieval and agent safety · Expand

Filter sources and bound actions. A49 uses a synthetic read. Client-side examples cannot enforce server permissions.

**Security, AI operations** · Hard · Requires A45 · 225 min · Theory 37–43 words per unit · 15 questions (8 choice, 7 decimal)

Require separate authorization and stop-condition tests. Check denied retrieval and unsupported claims. **Portfolio idea** — Approval and retrieval test plan.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A46](../../allsafe_ops/ai.lesson#L361) | Retrieval, ranking and evaluation | Python experiment | 3 | LAB-AI-046 |
| [A47](../../allsafe_ops/ai.lesson#L369) | Grounding and access boundaries | Python experiment | 3 | LAB-AI-047 |
| [A48](../../allsafe_ops/ai.lesson#L377) | Fine-tuning and low-rank adapters | Python experiment | 3 | LAB-AI-048 |
| [A49](../../allsafe_ops/ai.lesson#L385) | Tool calling and approval | Python experiment | 3 | LAB-AI-049 |
| [A50](../../allsafe_ops/ai.lesson#L393) | Agent orchestration and stop conditions | Python experiment | 3 | LAB-AI-050 |

### A64 · Build a grounded support assistant · Improve

Restrict evidence for a support assistant. A64 filters sources before context assembly.

**Optional application support** · Hard · Requires A50 · 95 min · Theory 40 words per unit · 8 questions (5 choice, 2 decimal, 1 text)

Assess citation accuracy and abstention on an unseen case. Exclude privileged evidence from the model. **Portfolio idea** — Grounded support review.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A64](../../allsafe_ops/ai_projects.lesson#L43) | Build a grounded support assistant | Enterprise project | 8 | PRJ-AI-004 |

### A51–55 · Private inference and capacity · Retain

Budget memory, latency and spend. A53 distinguishes cold start from decoding performance.

**Optional infrastructure** · Hard · Requires A61 · 225 min · Theory 40–43 words per unit · 15 questions (9 choice, 6 decimal)

Use actual free-headroom input in a local model. Add insufficient-capacity and budget refusal cases. **Portfolio idea** — Inference sizing decision.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A51](../../allsafe_ops/ai.lesson#L401) | Quantization and memory planning | Python experiment | 3 | LAB-AI-051 |
| [A52](../../allsafe_ops/ai.lesson#L409) | Proxmox isolation and GPU placement | Python experiment | 3 | LAB-AI-052 |
| [A53](../../allsafe_ops/ai.lesson#L417) | Local model serving and benchmarks | Python experiment | 3 | LAB-AI-053 |
| [A54](../../allsafe_ops/ai.lesson#L425) | Batching and capacity | Python experiment | 3 | LAB-AI-054 |
| [A55](../../allsafe_ops/ai.lesson#L433) | Cloud notebooks, APIs and spend limits | Python experiment | 3 | LAB-AI-055 |

### A56–60 · Reliable model operations · Consolidate

Review canaries, drift and error budgets. A59 links allowed failures to volume.

**Optional SRE** · Hard · Requires A55 · 225 min · Theory 38–42 words per unit · 15 questions (9 choice, 6 decimal)

Share L54 reliability concepts. Require a simulated regression, owner decision and rollback verification. **Portfolio idea** — Release health review.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A56](../../allsafe_ops/ai.lesson#L441) | Experiment tracking and model registries | Python experiment | 3 | LAB-AI-056 |
| [A57](../../allsafe_ops/ai.lesson#L449) | Canary deployment and rollback | Python experiment | 3 | LAB-AI-057 |
| [A58](../../allsafe_ops/ai.lesson#L457) | Data drift and delayed labels | Python experiment | 3 | LAB-AI-058 |
| [A59](../../allsafe_ops/ai.lesson#L465) | Reliability targets and alerting | Python experiment | 3 | LAB-AI-059 |
| [A60](../../allsafe_ops/ai.lesson#L473) | Incident response and safe automation | Python experiment | 3 | LAB-AI-060 |

### A65 · Plan an isolated inference service · Improve

Fit demand into an isolated resource budget. A65 checks worker count against memory.

**Optional infrastructure** · Hard · Requires A60 · 95 min · Theory 38 words per unit · 8 questions (5 choice, 3 decimal)

Require a no-deploy alternative when reserves are unknown. Treat the sample machine as fictional. **Portfolio idea** — Capacity plan and admission tests.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A65](../../allsafe_ops/ai_projects.lesson#L57) | Plan an isolated inference service | Enterprise project | 8 | CHG-AI-005 |

### A66 · Release the Allsafe incident copilot · Expand

Evaluate a release against safety and latency. A66 rejects permission failures despite speed.

**Optional AI operations** · Hard · Requires A62, A63, A64, A65 · 180 min · Theory 45 words per unit · 8 questions (5 choice, 3 decimal)

Require a private replay, evidence-based review and tested deterministic fallback. Keep separate from Linux mastery. **Portfolio idea** — Copilot acceptance and rollback report.

| ID | Unit | Practice | Questions | Ticket |
|---|---|---|---:|---|
| [A66](../../allsafe_ops/ai_projects.lesson#L71) | Release the Allsafe incident copilot | Enterprise project | 8 | PRJ-AI-006 |

## Analyst Development Program and Infrastructure Lab

[Public manifests](../../allsafe_ops/catalog/scenarios.json) supply the titles, objectives, providers, estimated minutes and prerequisites.
[Competency checks](../COMPETENCIES.md) explain each test. All 18 entries use the private registry.
The following entries summarize their technical scopes. D means Docker. V means VirtualBox.
B means Beginner. I means Intermediate. A dash means no prerequisite.
The counts measure state checks. All checks must pass. Free practice has none.
The existing acceptance record covers Docker. Treat VM coverage as designed until verified on a fresh clone.
A lab can be useful with one check. It gives limited evidence of diagnosis or retention.

**Restore the shift handoff** (`handoff-permissions`) · Improve · L1 access · D/B · 10 min · Incident troubleshooting · Requires — · 1 check

Reader and policy checked together. Rotate the identity and verify a second denial. Suggested artifact — Permission diff.

**Build a log inventory** (`log-inventory`) · Retain · L1 logs · D/B · 20 min · Guided practice · Requires — · 1 check

Checks warning selection. Vary ordering and multiline messages. Suggested artifact — Log extraction note.

**Onboard a backup operator** (`access-request`) · Expand · L1 access · D/B · 20 min · Service request · Requires log-inventory · 3 checks

Home, membership and inherited group. Test effective access after login and revocation. Suggested artifact — Joiner checklist.

**Install the receipt package** (`receipt-package`) · Improve · L1 maintenance · D/B · 20 min · Service request · Requires log-inventory · 1 check

Version and receipt on an offline fixture. Add candidate conflict and recovery decision. Suggested artifact — Package change log.

**Recover the finance handoff** (`restore-runbook`) · Expand · Recovery · D/I · 25 min · Practical assessment · Requires log-inventory, receipt-package · 2 checks

Checks two records and independent script reuse. Add corruption detection and timed clean restore. Suggested artifact — Restore script and test log.

**Recover the spool budget** (`volume-pressure`) · Expand · Support · D/B · 20 min · Incident troubleshooting · Requires log-inventory · 3 checks

Budget plus retained work and trace. Distinguish inode pressure and verify the real request. Suggested artifact — Incident handoff.

**Open a clean practice shell** (`free-shell`) · Retain · L1 orientation · D/B · 30 min · Free practice · Requires — · 0 checks

Unscored sandbox. Keep exploration separate from placement. Suggested artifact — Optional annotated transcript.

**Stabilize the overnight worker** (`worker-pressure`) · Improve · L2 performance · D/I · 25 min · Incident troubleshooting · Requires log-inventory, volume-pressure · 4 checks

Samples identify synthetic competing processes. Vary the workload and check service latency. Suggested artifact — Resource timeline.

**Delegate read access with an ACL** (`team-acl`) · Improve · Security · V/I · 20 min · Service request · Requires handoff-permissions, access-request · 1 check

Checks effective read and scope. Retest inheritance and mask after a new file. Suggested artifact — ACL matrix.

**Approve the offline package source** (`signed-repository`) · Retain · Security · V/I · 20 min · Change request · Requires receipt-package · 1 check

Tests a signed local source. Add an untrusted-source rejection and fallback. Suggested artifact — Repository decision.

**Schedule the operations heartbeat** (`scheduled-heartbeat`) · Expand · L1 scheduling · V/I · 30 min · Change request · Requires log-inventory, access-request · 2 checks

Requires recent output from cron and a timer. Replay missed schedules after shutdown. Suggested artifact — Job freshness monitor.

**Restore the web health endpoint** (`web-health`) · Expand · Hosting · V/I · 20 min · Incident troubleshooting · Requires scheduled-heartbeat · 4 checks

Checks Nginx, startup and loopback response. Add a dynamic transaction and restart proof. Suggested artifact — Service restoration report.

**Preserve and rotate a service log** (`journal-rotation`) · Improve · L1 logs · V/I · 20 min · Guided practice · Requires volume-pressure, scheduled-heartbeat · 2 checks

Checks journal evidence and rotation retention. Verify writes to the new log after rotation. Suggested artifact — Logging runbook.

**Commission an isolated office subnet** (`isolated-network`) · Expand · Network support · V/I · 40 min · Practical assessment · Requires log-inventory, web-health · 5 checks

Lease, route, resolver and reachability. Retest a wrong return route with an HTTP client. Suggested artifact — Subnet commissioning report.

**Secure a dedicated maintenance listener** (`maintenance-access`) · Retain · Security · V/I · 30 min · Change request · Requires isolated-network, access-request · 3 checks

Listener policy and positive and negative probes. Add session preservation and revoked identity tests. Suggested artifact — Access change pack.

**Commission the archive volume** (`archive-volume`) · Expand · Storage · V/I · 40 min · Change request · Requires restore-runbook, volume-pressure · 4 checks

Matches backing image, LVM, filesystem and fstab. Verify after authorized guest restart and compare file integrity. Suggested artifact — Persistent mount record.

**Launch a contained inventory job** (`container-inventory`) · Expand · DevOps · V/I · 20 min · Guided practice · Requires receipt-package, worker-pressure · 1 check

One running constrained container. Add a durable Compose upgrade and rollback. Suggested artifact — Deployment guide.

**Change the dispatch window** (`dispatch-change`) · Improve · Freelance · D/I · 20 min · Change request · Requires log-inventory, restore-runbook · 2 checks

Recoverable configuration and change record. Require scope confirmation and client acceptance. Suggested artifact — Change request and handover.

## Supplemental learning and prior records

These activities have their own completion rules. Exclude them from the six-track totals.
No recommendation below removes access to existing records.

### Night Shift and inventory

[Case data and decisions](../../allsafe_ops/night_shift.py) use five sequential cases. The next available lesson supplies the pass requirement.
A correct decision and written handover close the case. The selected lesson can cover a different skill.
The branching evidence supports judgment practice. These cases share a report narrative and have no live state check.

| Case | Current skill and scope | Disposition and next assessment | Suggested work sample |
|---|---|---|---|
| The silent worker | Linux support, stale data despite HTTP success | Improve. Link inode evidence to L17 and require a disconfirming check. | First response |
| Across the river | Network support, trunk membership | Improve. Randomize the missing segment and trace a return packet. | Escalation diagram |
| Two receipts | Data support, retries versus settlement | Retain. Repeat with two successful settlements and explain the changed impact. | Ledger reconciliation |
| A borrowed identity | Infrastructure, restore identity | Improve. Reject a matching number with a different guest identity. | Recovery approval |
| Before the opening bell | Hosting, proxy and client access | Expand. Require a fresh report and denied guest request before handover. | Shift report |
| Inventory outage drill | Infrastructure, user-defined asset graph and recovery order | Retain. A physical edge does not imply a dependency. Add a synthetic partial restore test. | Dependency and recovery map |

[Inventory](../../allsafe_ops/static/inventory.js) can run independently. Its in-memory drill does not measure physical availability.
The [combined Linux and Network assignment](../../allsafe_ops/network.py) requires every pass in both tracks.
**Reorganize** this dual-site exercise as an optional advanced portfolio milestone.
Its steps include HTTPS, Guest denial and checksums. Require a second observer and an outage timeline.
Preserve the old unlock. The 18 Homelab links in [homelab.py](../../allsafe_ops/homelab.py) project H1–18 onto other tracks.
Each of Linux, Network and SQL has six links. **Consolidate** attribution by activity ID.

### SQL interview preparation and AdOps

[Session plan](../../allsafe_ops/static/adops/prep.js) · [Interview scoring](../../allsafe_ops/static/adops/interview.js) · [Bank](../../allsafe_ops/static/adops/bank.js)

The optional six-hour course has seven sessions. There is no pathway prerequisite.
The first six have five quiz items each. The bank has 150 prompts across nine groups.
It includes SQL, fundamentals, PostgreSQL, MySQL, Oracle, Linux, application support, behavioral questions and escalation.
Fixed answers and queries receive automatic checks. Verbal answers use self-review. Keep those measures separate.

| Session | Minutes | Review and recommendation | Portfolio evidence |
|---|---:|---|---|
| Database Fundamentals | 35 | Retain. Relate nullable keys to referential integrity. Add one schema review. | ER diagram |
| Essential SQL Queries | 60 | Improve. Preserve half-open time windows. Retest a different day. | Filter test cases |
| JOINs, Aggregations and Data Investigation | 65 | Retain. Explain multiplication of rows before aggregation. Change cardinality. | Reconciled total |
| Database Monitoring and Troubleshooting | 60 | Expand. Distinguish connection limits from pool waits using fresh measurements. | Triage note |
| Linux and Application Support | 50 | Expand. Connect HTTP and JDBC symptoms to a real guest listener check. | Request timeline |
| Practical Incident Simulation | 40 | Improve. Validate service and data recovery before accepting a case. | Incident report |
| Mock Technical Interview | 50 | Expand. Add blind follow-ups and peer assessment of uncertainty and escalation. | Redacted interview reflection |

**Improve** the [38 SQL task definitions](../../allsafe_ops/static/adops/tasks.js).
The [query engine](../../allsafe_ops/static/adops/engine.js) checks two datasets and permits alternative queries with equivalent results.
The 47 graded query slots use 38 distinct task IDs. Task 23 appears three times. Reuse is useful for retrieval practice.
New evidence of transfer needs changed inputs and a fresh attempt. Fix timestamp serialization first.
**Expand** the [downloadable PostgreSQL lab](../../lab/adops/README.md) with a timed independent restore.
It already supplies synthetic practice and guarded reset instructions. Use it after S6, with explicit isolation and no real credentials.

[AdOps diagnostics](../../allsafe_ops/static/adops/diagnostics.js) provide 20 separate support cases.
They show recorded logs, a metric, a goal and a suggested action. These are practice prompts, separate from the provider catalog.
Use the linked SQL topics as recommended preparation. Require the proposed output on a new fixture before independent credit.

| INC-SQL | Objective and current evidence | Disposition and future work sample |
|---|---|---|
| 101 | Stale campaign dashboard, watermark versus HTTP | Improve. Trace the last good report to a failed write. |
| 102 | Duplicate transactions, repeated keys | Retain. Produce a settlement reconciliation. |
| 103 | PostgreSQL connection refused, port mismatch | Expand. Supply application-role reconnection proof. |
| 104 | MySQL saturation, occupied sessions | Improve. Produce a bounded demand and wait analysis. |
| 105 | Oracle listener error, service registration | Retain. Supply a vendor-specific escalation note. |
| 106 | Login failure, authentication event | Improve. Verify restored least privilege without copying secrets. |
| 107 | Scheduled report failure, last success | Expand. Confirm the next output is fresh. |
| 108 | HTTP 500, correlated request | Retain. Link request ID to the database rejection. |
| 109 | Query timeout, elapsed time versus limit | Improve. Compare plans and actual latency. |
| 110 | Storage capacity, failed write | Expand. Recheck inode and byte limits after recovery. |
| 111 | JDBC pool exhaustion, waiting clients | Expand. Compare borrowing and database wait times. |
| 112 | Transaction blocked, session evidence | Improve. Draw a wait graph and safe escalation path. |
| 113 | Reporting discrepancy, control total | Retain. Explain the five-peso gap. |
| 114 | Missing conversions, incomplete value | Retain. Separate absent records from NULL amounts. |
| 115 | High CPU, query activity | Improve. Control for concurrent load in the comparison. |
| 116 | Backup failure, age and quota | Expand. Demonstrate a restored application record. |
| 117 | Replication delay, writer and reader | Improve. Verify a fresh read on both endpoints. |
| 118 | Failed deployment, only new nodes affected | Expand. Test rollback with intact data. |
| 119 | False availability alarm, exporter denial | Expand. Verify both the service and alert delivery. |
| 120 | Day-boundary error, UTC versus Manila | Improve. Add automated timezone regression evidence. |

### External automation course

[The n8n guide](../N8N_INTEGRATION.md) is manual. It has twelve modules and an optional rotation exercise.
Use sequential practice after basic HTTP, Compose and JSON. The final checklist needs saved evidence.
The sender and external receiver have different responsibilities. Acknowledgement alone cannot prove message delivery.

| Module | Current work and technical scope | Disposition and evidence to add |
|---|---|---|
| 1 | Trace an event and trust boundary | Retain. Draw the event and ticket identities. |
| 2 | Install a private instance with persistence | Improve. Check the pinned release and a restored workflow. |
| 3 | Choose a network path from the sender | Retain. Verify the sender context and deny guest access. |
| 4 | Receive an authenticated webhook | Improve. Record unauthorized rejection and successful receipt. |
| 5 | Map the event into fields | Retain. Test omitted counts versus zero. |
| 6 | Deliver a private Telegram alert | Reorganize. Make external delivery optional after local evidence. |
| 7 | Deliver a Discord notification | Consolidate. Reuse the delivery contract with a second adapter. |
| 8 | Build eight operational workflows | Expand. Require a routing test matrix. |
| 9 | Handle retries and duplicates | Reorganize. Teach durable acknowledgement before external delivery. |
| 10 | Protect the receiver and secrets | Reorganize. Move minimum protection before setup. Test optional rotation with synthetic values. |
| 11 | Back up and restore n8n | Expand. Require a timed recovery with credentials protected. |
| 12 | Practical assessment | Improve. Add an independent replay, receiver outage and client handover. |

### Previous Network course

[Previous definitions](../../allsafe_ops/pathway/previous.py) and [the archive endpoint](../../allsafe_ops/network.py) preserve nine historical topics.
Each has five questions, steps, checks and recorded evidence. Their old order and grades do not unlock the new course.
**Retain** each as read-only historical evidence. Use the following current work for a fresh demonstration.
Historical answers alone cannot establish current technical accuracy, device state or independent skill.

| Old topic | Current comparison and portfolio opportunity |
|---|---|
| 1 Discover the current network | N1, H1. Produce a synthetic path map. |
| 2 Networking fundamentals | N3–12. Trace a request and lease. |
| 3 Proxmox virtual networking | P25, N18. Prove bridge separation. |
| 4 VLANs and 802.1Q | N20–22. Record tagging behavior. |
| 5 pfSense VLAN routing and firewall rules | N23–26. Attach an allow and deny matrix. |
| 6 Managed switching | N19–21. Document port assignments. |
| 7 Wi-Fi segmentation | N28–29. Verify a guest boundary. |
| 8 Troubleshooting | N17, N48. Submit a timeline with ruled-out causes. |
| 9 Allsafe Ops capstone | N57. Rehearse recovery and rollback. |

### Other practice tools

The [Linux tool registry](../../allsafe_ops/linux/__init__.py) maps ten tools to the unit rows above.
The [Network registry](../../allsafe_ops/network.py) maps six. Keep both available for guided practice.
The Linux command playground at unit zero has no separate assessment.
[AI training](../../allsafe_ops/static/ai-training.js) and [retrieval](../../allsafe_ops/static/ai-retrieval.js) are optional browser labs.
**Retain** the classifier exercise for a threshold and validation report after A13.
**Improve** retrieval after A47 with an independent permission-boundary test. A simulated source label cannot enforce authorization.
Treat study focus, bookmarks, diagrams, reference cards, the Workboard and KMS templates as learning tools, without separate passes.
