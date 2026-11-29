# Allsafe Ops L1 competency catalog

The catalog has 18 original exercises and 40 state checks. Nine exercises use a disposable Ubuntu container. Nine require a full guest operating system. Free practice has no score. Docker acceptance ran on 28 November 2026. The VirtualBox exercises have passed schema and shell syntax checks and still require execution on an enrolled host.

## Start a shift

1. Open Infrastructure Lab. Select **Restore the shift handoff** to investigate a beginner incident, or **Build a log inventory** for guided practice. Both start without a prerequisite.
2. Read the objective, affected asset and requested end state. Start the exercise in the assigned guest.
3. Use the terminal to inspect the system. Record observations before changing it.
4. Submit validation. Each check reads a result in the assigned guest. The grade gives each check the same weight. Alternative commands can produce the same passing state.
5. Review the assessment, improve the handoff notes and complete the ticket review. The next scenario uses completed prerequisites.

## Exercise map

A **live pass** uses the Docker adapter. The test provisions a guest and checks its initial state and required tools. It checks the reported symptoms and verifies the repair. It restores the starting state and removes the guest. The initial state of each graded exercise failed at least one check. **VM pending** means the handlers and practice material exist and passed static checks. The managed test host has no VBoxManage executable, VirtualBox driver or enrolled guest.

| Exercise ID | Mode | Prerequisite exercises | Guest verification |
|---|---|---|---|
| `handoff-permissions` | Incident troubleshooting | Open entry | Docker live pass |
| `log-inventory` | Guided practice | Open entry | Docker live pass |
| `access-request` | Service request | `log-inventory` | Docker live pass |
| `receipt-package` | Service request | `log-inventory` | Docker live pass |
| `restore-runbook` | Practical assessment | `log-inventory`, `receipt-package` | Docker live pass |
| `volume-pressure` | Incident troubleshooting | `log-inventory` | Docker live pass |
| `free-shell` | Free practice | Open entry | Docker live pass |
| `worker-pressure` | Incident troubleshooting | `log-inventory`, `volume-pressure` | Docker live pass |
| `team-acl` | Service request | `handoff-permissions`, `access-request` | VM pending |
| `signed-repository` | Change request | `receipt-package` | VM pending |
| `scheduled-heartbeat` | Change request | `log-inventory`, `access-request` | VM pending |
| `web-health` | Incident troubleshooting | `scheduled-heartbeat` | VM pending |
| `journal-rotation` | Guided practice | `volume-pressure`, `scheduled-heartbeat` | VM pending |
| `isolated-network` | Practical assessment | `log-inventory`, `web-health` | VM pending |
| `maintenance-access` | Change request | `isolated-network`, `access-request` | VM pending |
| `archive-volume` | Change request | `restore-runbook`, `volume-pressure` | VM pending |
| `container-inventory` | Guided practice | `receipt-package`, `worker-pressure` | VM pending |
| `dispatch-change` | Change request | `log-inventory`, `restore-runbook` | Docker live pass |

## Assessment coverage

The Docker test run verified 17 scored checks and one ungraded free-practice session. The 23 remaining checks need a live VirtualBox run. Matching the recorded facts in a documentation check measures completeness and consistency. The learner reviews the meaning and accuracy of the written account before publication.

| Competency | Exercise | What the validator reads |
|---|---|---|
| File permissions | `handoff-permissions` | The assigned reader can read the original summary under the team policy. |
| Linux essential commands | `log-inventory` | The saved inventory matches the warning records. |
| User management | `access-request` | The account has the requested home and login shell. |
| Group management | `access-request` | The operator belongs to the backup team. |
| File ownership | `access-request` | The team queue has the requested ownership and inheritance. |
| Package management | `receipt-package` | The requested package version and receipt are installed. |
| Backup and restore | `restore-runbook` | Both restored records match the original contents. |
| Bash scripting | `restore-runbook` | The Bash script restores an independent archive to a new path. |
| Disk troubleshooting | `volume-pressure` | The spool is within budget and the pending job remains intact. |
| Log management | `volume-pressure` | The compressed diagnostic trace preserves every original byte. |
| Incident management | `volume-pressure` | The incident handoff contains impact, diagnosis, action and a measured verification. |
| Process management | `worker-pressure` | The primary scheduler remains active while both retired processes have stopped. |
| CPU troubleshooting | `worker-pressure` | The saved CPU measurement identifies the retired measurable CPU workload. |
| Memory troubleshooting | `worker-pressure` | The saved memory measurement identifies the retired resident cache. |
| Resource monitoring | `worker-pressure` | The two saved samples match the live startup observations. |
| Access control lists | `team-acl` | A named ACL grants effective read-only access without broadening other access. |
| Repository configuration | `signed-repository` | APT resolves the approved package from a signature-verified local source. |
| Cron | `scheduled-heartbeat` | A configured cron job has produced a recent numeric heartbeat. |
| systemd timers | `scheduled-heartbeat` | An enabled, active timer has triggered its service and produced a recent marker. |
| Service management | `web-health` | The web service is active and remains enabled at boot. |
| systemd | `web-health` | The unit reports a successful main service process. |
| Network services | `web-health` | The health endpoint is reachable only on the assigned loopback listener. |
| Nginx or Apache | `web-health` | Nginx passes its native configuration check and serves the requested content. |
| journald | `journal-rotation` | The analyst identified the failed batch in the live journal. |
| logrotate | `journal-rotation` | An active policy retains three compressed logs and the first rotation is intact. |
| TCP/IP fundamentals | `isolated-network` | Both endpoints have valid addresses on the assigned training prefix. |
| DHCP fundamentals | `isolated-network` | A fresh client exchange receives a valid lease, router and DNS option. |
| Routing | `isolated-network` | Route lookup uses the service gateway for the ledger address. |
| DNS troubleshooting | `isolated-network` | The assigned resolver returns the exact ledger address. |
| Network troubleshooting | `isolated-network` | The office client can reach both the next hop and the off-subnet ledger. |
| SSH administration | `maintenance-access` | The isolated listener presents its assigned Ed25519 host key. |
| Security hardening | `maintenance-access` | Effective maintenance SSH policy enforces key-only access and disabled forwarding. |
| Firewall administration | `maintenance-access` | A scoped firewall allows the assigned analyst address and denies the alternate address. |
| Disk and partition management | `archive-volume` | The approved backing image has a GPT and its first partition is Linux LVM. |
| LVM | `archive-volume` | The requested logical volume spans only the approved training partition and meets the size requirement. |
| File system management | `archive-volume` | The archive is a labeled ext4 filesystem with the commissioning receipt. |
| Mount points and fstab | `archive-volume` | The live mount and UUID-based nofail fstab entry identify the same filesystem. |
| Docker fundamentals | `container-inventory` | A running local inventory container satisfies the isolation and resource policy. |
| Change management | `dispatch-change` | The original configuration is recoverable and the live settings match the approved change. |
| Technical documentation | `dispatch-change` | The change record identifies both measured versions and an actionable rollback. |

## Guest preparation

### Docker

Build the approved lab image using the deployment manual. It uses Ubuntu 24.04 from the pinned base digest in `lab/Dockerfile`. Network mode is `none`. The worker creates one bounded, disposable guest for the exercise. The training image already contains the required base utilities. The package exercise builds a synthetic offline package with the guest's dpkg tools. The filesystem exercise uses a small generated data set in the guest. The backup exercise invokes Bash explicitly because writable guest paths are mounted with `noexec`.

When a task uses a service account, check its identity inside the guest. Application logins and guest account records are separate. The operator identity in the account request can set the queue's set-group-ID bit while acting as its owner and group member.

### VirtualBox

Use a dedicated, offline Ubuntu Server 24.04 template with current Guest Additions. Set up and enroll it with the host-side instructions in the deployment manual. The ACL task also accepts Rocky Linux 9 and detects the version inside the guest. Rocky execution remains unverified. The VM must have an empty training workspace with no `/srv/allsafe` tree or training accounts. Each run creates a new full clone.

Install the required guest packages during template preparation, with temporary outbound access only if needed. The following command is for a shell inside the disposable Ubuntu template. Package installation and the VM runs require local verification.

```sh
sudo apt-get update
sudo apt-get install acl apt-utils gnupg cron nginx curl logrotate dnsmasq-base   udhcpc dnsutils iproute2 iputils-ping nftables netcat-openbsd openssh-server   lvm2 fdisk e2fsprogs util-linux procps
```

Install a supported guest-local Docker engine for `container-inventory`. Cache `ubuntu:24.04` in that guest's engine before disconnecting its network. Disable automatic Nginx startup in the clean template if you want it inactive between exercises. The web scenario installs a dedicated loopback configuration in its clone.

The networking tasks create interconnected network namespaces entirely inside the guest. Their addresses are reserved documentation prefixes. They use no household interfaces. The archive task allocates one small file and maps it to a loop device in the clone. Check the backing file before making a partition change. The guest storage kernel needs loop devices with partition scanning, device mapper and ext4. The template's SSH service remains separate from the maintenance exercise listener.

## Run the acceptance checks

Run from the repository root after installing the application dependencies. These commands use the POSIX virtual environment path. In Windows PowerShell, substitute `.\.venv\Scripts\python.exe`.

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_catalog.py' -v
.venv/bin/python -m allsafe_ops.catalog.verify --provider docker
```

The first command checks the manifests, the 40 required competencies, the six modes, and the prerequisite graph. It also checks privacy boundaries, import restrictions, and shell syntax. The second command provisions a new labeled Docker guest for each exercise. It runs the reviewed preparation and symptom checks. It verifies that the initial assessment fails. It applies a private fixture and validates the final state. It restores the checkpoint and removes the guest. Free practice skips grading. A targeted rerun accepts one or more scenario IDs after the provider.

For an enrolled VirtualBox host, run the following only after preparing the dedicated template. Expect each scenario to allocate a new clone and delete its own clone on exit. The cron task can need 90 seconds to observe the first heartbeat. Record the VirtualBox version, guest build and exact output along with any failures.

```sh
.venv/bin/python -m allsafe_ops.catalog.verify --provider virtualbox
```

## Content and grading boundaries

The public manifest points to a reviewed handler ID. The private registry binds it to five ordered stages and a list of state checks. Each handler defines preflight, preparation, fault, symptom and recovery policy. `restore-checkpoint` delegates rollback to the provider. Private progressive hints are released by the mentor flow. State-check scripts, fixture remediations and hidden causes belong to the local operator. The static asset server must never serve the catalog directory.

Each manifest identifies its original Allsafe provenance. The upstream candidates informed the evaluation in the architecture record. No third-party exercise text or shell payloads were imported. New imports can reuse only reviewed registry entries. Check guest state instead of searching shell history for one preferred command. Root access inside the assigned training guest supports practical administration. This catalog measures practice outcomes and does not provide adversary-resistant exam attestation.

## Primary references

- GNU Coreutils documents file permissions, ownership, checksums and disk use. [Coreutils manual](https://www.gnu.org/software/coreutils/manual/coreutils.html)
- Ubuntu documents the Noble APT source declaration format and its signature settings. [sources.list manual](https://manpages.ubuntu.com/manpages/noble/en/man5/sources.list.5.html)
- The systemd project documents timer activation and service dependencies. [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)
- OpenSSH documents the effective server policy used by the maintenance exercise. [sshd_config](https://man.openbsd.org/sshd_config)
- The Linux manual pages describe network namespaces and isolated link management. [network_namespaces](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)
- Docker documents container configuration and Runtime resource constraints. [Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)
