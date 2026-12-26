# Homelab Engineering inventory

Start with the [learner guide](USER_GUIDE.md#start-homelab-engineering). Follow the rows in order. Each stage ends with a required recovery drill. Each topic has an optional exercise in the related pathway. Challenges cite related material for review.

| Topic or ticket | Mission | Minutes | Questions | Related lesson | Official reference |
|---|---|---:|---:|---|---|
| 1 | Map the M70q management path | 40 | 3 | Linux 43 | [pve.proxmox.com](https://pve.proxmox.com/pve-docs/chapter-sysadmin.html#sysadmin_network_configuration) |
| 2 | Restore a Proxmox backup | 40 | 3 | SQL 30 | [pve.proxmox.com](https://pve.proxmox.com/pve-docs/chapter-vzdump.html) |
| 3 | Diagnose disk and controller faults | 40 | 3 | Linux 23 | [www.smartmontools.org](https://www.smartmontools.org/) |
| 4 | Plan NAS capacity and ZFS recovery | 40 | 3 | Linux 40 | [openzfs.github.io](https://openzfs.github.io/openzfs-docs/man/master/8/zpool-status.8.html) |
| 5 | Build an isolated VLAN test | 40 | 3 | Network 22 | [pve.proxmox.com](https://pve.proxmox.com/pve-docs/chapter-sysadmin.html#sysadmin_network_configuration) |
| 6 | Enforce a pfSense access policy | 40 | 3 | Network 26 | [docs.netgate.com](https://docs.netgate.com/pfsense/en/latest/firewall/rule-methodology.html) |
| INC-HL-001 | Recover the lab network | 75 | 5 | Network 24 | [docs.netgate.com](https://docs.netgate.com/pfsense/en/latest/vlan/configuration.html) |
| 7 | Resolve private names with Pi-hole | 50 | 3 | Network 27 | [docs.pi-hole.net](https://docs.pi-hole.net/) |
| 8 | Publish HTTPS through a private proxy | 50 | 3 | Network 34 | [nginxproxymanager.com](https://nginxproxymanager.com/guide/) |
| 9 | Operate a Docker Compose service | 50 | 3 | Linux 45 | [docs.docker.com](https://docs.docker.com/compose/) |
| 10 | Route Kubernetes traffic to PostgreSQL | 50 | 3 | SQL 34 | [kubernetes.io](https://kubernetes.io/docs/concepts/services-networking/service/) |
| 11 | Recover Nextcloud files and metadata | 50 | 3 | SQL 45 | [docs.nextcloud.com](https://docs.nextcloud.com/server/latest/admin_manual/maintenance/backup.html) |
| 12 | Monitor the host and route alerts | 50 | 3 | Linux 35 | [prometheus.io](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) |
| INC-HL-002 | Repair a failed application rollout | 75 | 5 | SQL 36 | [docs.docker.com](https://docs.docker.com/compose/) |
| 13 | Limit remote access with WireGuard | 60 | 3 | Network 30 | [docs.netgate.com](https://docs.netgate.com/pfsense/en/latest/vpn/wireguard/index.html) |
| 14 | Audit management access | 60 | 3 | Network 47 | [documentation.ubuntu.com](https://documentation.ubuntu.com/server/how-to/security/openssh-server/) |
| 15 | Diagnose Active Directory sign-in | 60 | 3 | Linux 41 | [learn.microsoft.com](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview) |
| 16 | Map LDAP identities to database roles | 60 | 3 | SQL 27 | [www.postgresql.org](https://www.postgresql.org/docs/current/auth-ldap.html) |
| 17 | Automate checks with Ansible | 60 | 3 | SQL 49 | [docs.ansible.com](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html) |
| 18 | Review Terraform plans and recovery | 60 | 3 | SQL 52 | [developer.hashicorp.com](https://developer.hashicorp.com/terraform/cli/commands/plan) |
| PRJ-HL-001 | Restore a segmented homelab | 75 | 5 | Linux 48 | [docs.nextcloud.com](https://docs.nextcloud.com/server/latest/admin_manual/maintenance/backup.html) |

## Practice and verification

- Use the example evidence first. Never assume the example NIC, bridge or guest ID belongs to your hardware.
- Compare one change at a time. Check both the allowed and denied paths before closing an access ticket.
- Keep original data and backups separate from the test environment. Test recovery on a disposable copy.
- Treat service names and addresses as examples. Check the installed software version and official guide before any live change.
- The three drills model a clone network repair, a reporting API failure and a Nextcloud recovery. None connects to your equipment.
