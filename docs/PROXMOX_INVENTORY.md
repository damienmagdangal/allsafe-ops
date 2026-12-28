# Proxmox VE Administration

[Start the course](USER_GUIDE.md#start-proxmox-ve-administration) with one browser. The primary example uses a Lenovo ThinkCentre M70q. All addresses, IDs, device names and console records are examples.

## Course scope

The nine modules contain 54 lessons. Each lesson includes guided practice, an independent task and three questions. Three additional challenges have eight questions each. The course has 186 graded questions and takes about 58 hours and 30 minutes. At 7–10 hours per week, allow about 6–9 weeks. There is no deadline.

| Stage | Topics | Practical challenge | Evidence for handover |
| --- | --- | --- | --- |
| Easy | 1–18 | INC-PVE-001 | Boot device, network isolation, nginx validation and HTTP result |
| Medium | 19–36 | CHG-PVE-001 | Matching recovery point, unused ID, permitted HTTPS, denied SSH and rollback |
| Hard | 37–54 | PRJ-PVE-001 | Guest identity, recovery time, data loss, service checks, monitoring and release decision |

## Version evidence

The [manager changelog](https://github.com/proxmox/pve-manager/blob/master/debian/changelog) and [documentation changelog](https://github.com/proxmox/pve-docs/blob/master/debian/changelog) record VE 9.3 on 25 November 2026. Their latest entries at review were 9.3.1. The official download listing returned HTTP 403 during review. Confirm the available package version in your own repository. The course makes no claim about the latest ISO.

- Topic 1 distinguishes the manager version from the running kernel.
- Topic 11 uses `qm guest cmd`. The [official CLI source](https://github.com/proxmox/qemu-server/blob/master/src/PVE/CLI/qm.pm) also defines the `qm agent` alias.
- Topic 34 covers [guest identity and backup retention](https://github.com/proxmox/pve-docs/blob/master/vzdump.adoc). Earlier archives can lack `uid` and `rtime`. Retention still uses the guest type and VMID.
- Topic 38 uses a simulated package plan. Review the [repository guide](https://github.com/proxmox/pve-docs/blob/master/pve-package-repos.adoc) before proposing an update.
- Topics 43 and 49 explain [cluster identity](https://github.com/proxmox/pve-docs/blob/master/pvecm.adoc). Even a standalone VE 9.3 node can have a cluster ID.

## Lessons and assessments

Each title links to the relevant Proxmox reference. The question counts exclude ungraded exercises and self-checks.

### Module 1 — Inspect the node

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 1 | [Establish a 9.2 baseline for VE 9.3](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_system_administration) | LAB-PVE-001 | 45 | 3 |
| 2 | [Check host readiness and resource reserves](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#install_recommended_requirements) | LAB-PVE-002 | 45 | 3 |
| 3 | [Plan a safe installation](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_installation) | LAB-PVE-003 | 45 | 3 |
| 4 | [Trace a failed web console request](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_gui) | LAB-PVE-004 | 45 | 3 |
| 5 | [Protect the management bridge](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration) | LAB-PVE-005 | 45 | 3 |
| 6 | [Map guests and configuration files](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pmxcfs) | LAB-PVE-006 | 45 | 3 |

### Module 2 — Operate virtual machines

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 7 | [Build an isolated Ubuntu VM](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | LAB-PVE-007 | 45 | 3 |
| 8 | [Diagnose firmware and boot order](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#qm_virtual_machines_settings) | LAB-PVE-008 | 45 | 3 |
| 9 | [Size virtual CPU and memory](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | LAB-PVE-009 | 45 | 3 |
| 10 | [Inspect VirtIO devices](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | LAB-PVE-010 | 45 | 3 |
| 11 | [Restore guest agent communication](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | LAB-PVE-011 | 45 | 3 |
| 12 | [Create a reusable cloud-init template](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#qm_cloud_init) | LAB-PVE-012 | 45 | 3 |

### Module 3 — Operate Linux containers

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 13 | [Choose between LXC and KVM](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pct) | LAB-PVE-013 | 45 | 3 |
| 14 | [Provision a disposable container](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pct) | LAB-PVE-014 | 45 | 3 |
| 15 | [Diagnose unprivileged user mappings](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pct) | LAB-PVE-015 | 45 | 3 |
| 16 | [Distinguish volumes and bind mounts](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pct) | LAB-PVE-016 | 45 | 3 |
| 17 | [Test container resource limits](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pct) | LAB-PVE-017 | 45 | 3 |
| 18 | [Recover a container service](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pct) | LAB-PVE-018 | 45 | 3 |
| Challenge | [Recover the Allsafe training server](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | INC-PVE-001 | 90 | 8 |

### Module 4 — Storage and capacity

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 19 | [Read the storage inventory](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_storage) | LAB-PVE-019 | 60 | 3 |
| 20 | [Monitor LVM-thin headroom](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_storage) | LAB-PVE-020 | 60 | 3 |
| 21 | [Interpret ZFS health and snapshots](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#storage_zfspool) | LAB-PVE-021 | 60 | 3 |
| 22 | [Investigate a missing NFS target](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#storage_nfs) | LAB-PVE-022 | 60 | 3 |
| 23 | [Expand a guest disk safely](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_storage) | LAB-PVE-023 | 60 | 3 |
| 24 | [Trace a storage timeout](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_storage) | LAB-PVE-024 | 60 | 3 |

### Module 5 — Virtual networking and access

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 25 | [Create a private virtual switch](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration) | LAB-PVE-025 | 60 | 3 |
| 26 | [Separate test VLANs](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration) | LAB-PVE-026 | 60 | 3 |
| 27 | [Trace a pfSense virtual trunk](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration) | LAB-PVE-027 | 60 | 3 |
| 28 | [Plan a software-defined network](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pvesdn) | LAB-PVE-028 | 60 | 3 |
| 29 | [Test firewall scope and direction](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pve_firewall) | LAB-PVE-029 | 60 | 3 |
| 30 | [Delegate least privilege](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_user_management) | LAB-PVE-030 | 60 | 3 |

### Module 6 — Backup and recovery

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 31 | [Choose a backup mode](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_vzdump) | LAB-PVE-031 | 60 | 3 |
| 32 | [Schedule backups and predict retention](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#vzdump_retention) | LAB-PVE-032 | 60 | 3 |
| 33 | [Design a Proxmox Backup Server target](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#storage_pbs) | LAB-PVE-033 | 60 | 3 |
| 34 | [Distinguish guest identities in VE 9.3](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#guest_identity) | LAB-PVE-034 | 60 | 3 |
| 35 | [Restore to an unused guest ID](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#vzdump_restore) | LAB-PVE-035 | 60 | 3 |
| 36 | [Measure recovery objectives](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_vzdump) | LAB-PVE-036 | 60 | 3 |
| Challenge | [Restore a private reporting service](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_vzdump) | CHG-PVE-001 | 90 | 8 |

### Module 7 — Updates and observability

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 37 | [Audit VE 9 repositories](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_package_repositories) | LAB-PVE-037 | 75 | 3 |
| 38 | [Rehearse a 9.2 to 9.3 update](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_package_repositories) | LAB-PVE-038 | 75 | 3 |
| 39 | [Correlate task logs and journals](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_gui) | LAB-PVE-039 | 75 | 3 |
| 40 | [Route operational alerts](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_notifications) | LAB-PVE-040 | 75 | 3 |
| 41 | [Separate CPU and I/O pressure](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_system_administration) | LAB-PVE-041 | 75 | 3 |
| 42 | [Check time after resume](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | LAB-PVE-042 | 75 | 3 |

### Module 8 — Cluster and availability simulations

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 43 | [Model cluster membership](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pvecm) | LAB-PVE-043 | 75 | 3 |
| 44 | [Calculate quorum during a partition](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pvecm) | LAB-PVE-044 | 75 | 3 |
| 45 | [Measure replication lag](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pvesr) | LAB-PVE-045 | 75 | 3 |
| 46 | [Plan safe HA failover](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_ha_manager) | LAB-PVE-046 | 75 | 3 |
| 47 | [Check live migration compatibility](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_virtual_machines) | LAB-PVE-047 | 75 | 3 |
| 48 | [Model Ceph failure domains](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_pveceph) | LAB-PVE-048 | 75 | 3 |

### Module 9 — Infrastructure engineering

| Unit | Title | Ticket | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 49 | [Inspect the Proxmox API](https://github.com/proxmox/pve-docs/blob/master/pvesh.adoc) | LAB-PVE-049 | 75 | 3 |
| 50 | [Review API token permissions](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_user_management) | LAB-PVE-050 | 75 | 3 |
| 51 | [Standardize template deployments](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#qm_cloud_init) | LAB-PVE-051 | 75 | 3 |
| 52 | [Plan resource affinity and spare capacity](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_ha_manager) | LAB-PVE-052 | 75 | 3 |
| 53 | [Automate a read-only health report](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_system_administration) | LAB-PVE-053 | 75 | 3 |
| 54 | [Rehearse complete node recovery](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#chapter_vzdump) | LAB-PVE-054 | 75 | 3 |
| Challenge | [Recover after a simulated VE 9.3 change](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#guest_identity) | PRJ-PVE-001 | 90 | 8 |
