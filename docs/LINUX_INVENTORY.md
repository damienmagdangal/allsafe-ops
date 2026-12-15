# Linux System Administration inventory

Run `python -m scripts.linux_inventory` to update this file. The order below is the prerequisite order.
Each topic contains a guided exercise and an independent exercise. Every unit has one practice record.

## Curriculum

| Module | Topics | Lessons | Questions |
|---|---|---:|---:|
| 1. Linux Foundations | 1–6 | 6 | 20 |
| 2. Identity and System Management | 7–12 | 6 | 18 |
| 3. Daily Server Operations | 13–18 | 6 | 18 |
| 4. Storage and Filesystem Administration | 19–24 | 6 | 20 |
| 5. Linux Infrastructure Services | 25–30 | 6 | 18 |
| 6. Security, Monitoring and Automation | 31–36 | 6 | 18 |
| 7. Advanced Linux Engineering and L2 Operations | 37–42 | 6 | 18 |
| 8. Virtualization, Containers and Reliability | 43–48 | 6 | 18 |
| 9. Cloud, DevOps and Infrastructure Automation | 49–54 | 6 | 19 |

54 topics · 167 questions · 3960 minutes

3 challenges · 27 questions · 720 minutes

## Service Desk inventory

| Ticket | Topic | Assignment | Priority | Configuration item |
|---|---|---|---|---|
| CHG-LNX-001 | 56 | Deploy and Recover an Application Server | P2 | ops-app01 |
| CHG-LNX-202 | 2 | Linux Laboratory Setup | P3 | lab01 |
| CHG-LNX-205 | 5 | File and Directory Management | P3 | ops01 |
| CHG-LNX-207 | 7 | Linux Text Editors | P3 | web01 |
| CHG-LNX-208 | 8 | User Account Management | P3 | hr01 |
| CHG-LNX-209 | 9 | Group Management | P3 | fin01 |
| CHG-LNX-211 | 11 | Administrative Privileges | P3 | support01 |
| CHG-LNX-212 | 12 | Package Management | P3 | tools01 |
| CHG-LNX-213 | 13 | Process Management | P3 | batch01 |
| CHG-LNX-219 | 19 | Disks, Partitions and Block Devices | P3 | store01 |
| CHG-LNX-220 | 20 | Filesystem Administration | P3 | store01 |
| CHG-LNX-221 | 21 | Logical Volume Management | P3 | app01 |
| CHG-LNX-222 | 22 | RAID and Storage Redundancy | P3 | backup01 |
| CHG-LNX-225 | 25 | Persistent Network Configuration | P3 | ops01 |
| CHG-LNX-232 | 32 | Linux System Hardening | P3 | admin01 |
| CHG-LNX-233 | 33 | Linux Firewall Administration | P3 | web02 |
| CHG-LNX-234 | 34 | Bash Scripting and Administrative Automation | P3 | ops01 |
| CHG-LNX-239 | 39 | Kernel and Resource Management | P3 | worker01 |
| CHG-LNX-243 | 43 | Proxmox and KVM Administration | P3 | pve-lab |
| CHG-LNX-244 | 44 | LXC and Container Administration | P3 | ct201 |
| CHG-LNX-246 | 46 | Kubernetes Fundamentals | P3 | local-k8s |
| CHG-LNX-247 | 47 | High Availability and Load Balancing | P3 | lb01 |
| CHG-LNX-248 | 48 | Disaster Recovery and Business Continuity | P3 | dr01 |
| CHG-LNX-249 | 49 | Python for Linux Administration | P3 | inventory01 |
| CHG-LNX-250 | 50 | Git and Configuration Management | P3 | config01 |
| CHG-LNX-252 | 52 | Cloud Administration and Infrastructure as Code | P3 | plan01 |
| CHG-LNX-253 | 53 | CI/CD and Application Operations | P3 | runner01 |
| INC-LNX-001 | 55 | Restore a Department Server | P1 | fin01 |
| INC-LNX-101 | 10 | User cannot access a shared directory | P2 | fin01 |
| INC-LNX-102 | 14 | Linux application service fails to start | P2 | app01 |
| INC-LNX-103 | 16 | Cron job runs without expected output | P2 | fin01 |
| INC-LNX-104 | 17 | Root filesystem reaches maximum capacity | P2 | files01 |
| INC-LNX-105 | 36 | Server experiences high load | P1 | api01 |
| INC-LNX-106 | 18 | DNS resolution fails | P2 | app01 |
| INC-LNX-107 | 26 | NFS mount times out | P2 | nfs01 |
| INC-LNX-108 | 31 | Application receives permission denied | P2 | share01 |
| INC-LNX-109 | 27 | Reverse proxy returns HTTP 502 | P2 | web01 |
| INC-LNX-110 | 29 | Database connection fails | P2 | db01 |
| INC-LNX-111 | 23 | Storage filesystem becomes read-only | P1 | pve-test |
| INC-LNX-112 | 40 | Proxmox thin pool approaches capacity | P2 | pve-test |
| INC-LNX-113 | 45 | Container repeatedly restarts | P2 | compose01 |
| INC-LNX-114 | 28 | TLS certificate expires | P2 | proxy01 |
| INC-LNX-115 | 24 | Backup restoration fails | P2 | backup01 |
| INC-LNX-116 | 37 | Server fails during boot | P1 | boot01 |
| INC-LNX-117 | 38 | Application experiences memory exhaustion | P2 | compute01 |
| INC-LNX-118 | 35 | Monitoring stops receiving metrics | P2 | metrics01 |
| INC-LNX-119 | 30 | Deployment introduces a configuration error | P2 | app02 |
| INC-LNX-120 | 51 | Infrastructure automation partially fails | P2 | control01 |
| INC-LNX-154 | 54 | Site Reliability Engineering and Automated Operations | P3 | sre01 |
| PRJ-LNX-001 | 57 | Enterprise Linux Operations Platform | P1 | ops-platform |
| SR-LNX-201 | 1 | Introduction to Linux Administration | P3 | fin01 |
| SR-LNX-203 | 3 | Terminal and Shell Fundamentals | P3 | ops01 |
| SR-LNX-204 | 4 | Linux Filesystem Hierarchy | P3 | ledger01 |
| SR-LNX-206 | 6 | File Searching and Text Processing | P3 | app01 |
| SR-LNX-215 | 15 | Linux Logs and Journaling | P3 | web01 |
| SR-LNX-241 | 41 | Enterprise Identity and Authentication | P3 | auth01 |
| SR-LNX-242 | 42 | Enterprise Logging and Security Operations | P3 | logs01 |

## Lesson and question inventory

### 1 · Introduction to Linux Administration

Easy · Linux Foundations · 45 min · Terminal Playground · [Official reference](https://man7.org/linux/man-pages/man1/uname.1.html)

Identify the running kernel and distribution · Report hostname, architecture and uptime

Compare a Debian LXC guest with its Proxmox host. Identify the shared component.

1. **choice** · Which host needs the maintenance record?
2. **command** · Which command prints only the running kernel release?
3. **exact** · Which machine architecture does the sample report?
4. **number** · How many complete days has this host been up?
5. **match** · Match the escalation level to the work.

### 2 · Linux Laboratory Setup

Easy · Linux Foundations · 45 min · Terminal Playground · [Official reference](https://documentation.ubuntu.com/server/tutorial/basic-installation/)

Select isolated resources · Verify console and private SSH recovery

Plan recovery when SSH stops on a Proxmox clone.

1. **number** · How many MiB does the evidence allocate?
2. **choice** · Which access path still works after disabling the guest NIC?
3. **order** · Order the safe recovery rehearsal.

### 3 · Terminal and Shell Fundamentals

Easy · Linux Foundations · 45 min · Terminal Playground · [Official reference](https://www.gnu.org/software/bash/manual/bash.html)

Read a manual synopsis · Capture command success immediately

Find documentation for cd and explain why it changes your current shell.

1. **exact** · Which short flag includes .profile?
2. **command** · What command prints the previous exit status?
3. **choice** · Where should you look up a Bash builtin first?

### 4 · Linux Filesystem Hierarchy

Easy · Linux Foundations · 45 min · Filesystem Explorer · [Official reference](https://refspecs.linuxfoundation.org/FHS_3.0/fhs/index.html)

Locate configuration and logs · Trace an executable to its service unit

Choose a location for temporary export files and a separate location for persistent logs.

1. **exact** · Which executable does the unit start?
2. **choice** · Which directory should contain the transient PID file?
3. **match** · Match each virtual directory to its contents.

### 5 · File and Directory Management

Easy · Linux Foundations · 45 min · Filesystem Explorer · [Official reference](https://www.gnu.org/software/coreutils/manual/coreutils.html)

Build an application tree · Distinguish hard links from symbolic links

Design a link from /home to a file on a separate /srv mount.

1. **number** · Which inode belongs to stable in the recording?
2. **choice** · Which name breaks when v1 moves to v2?
3. **exact** · Which ln flag creates the symbolic link?

### 6 · File Searching and Text Processing

Easy · Linux Foundations · 45 min · Log analysis · [Official reference](https://www.gnu.org/software/grep/manual/grep.html)

Filter errors · Group and count repeated fields

Count successful API events during 09:02.

1. **number** · How many database failures occurred?
2. **order** · Order the field counting pipeline.
3. **command** · Complete the last pipeline stage to count duplicates.

### 7 · Linux Text Editors

Easy · Identity and System Management · 45 min · Configuration workbench · [Official reference](https://www.nano-editor.org/dist/latest/nano.html)

Edit a configuration safely · Compare and restore a backup

Review a log rotation retention change from zero to seven.

1. **number** · Which upstream port does the added line use?
2. **exact** · Which Vim command discards unsaved changes and exits?
3. **command** · Which command checks the installed Nginx configuration?

### 8 · User Account Management

Easy · Identity and System Management · 45 min · Terminal Playground · [Official reference](https://man7.org/linux/man-pages/man8/useradd.8.html)

Create a human account · Verify offboarding controls

Assess whether an account with /usr/sbin/nologin needs an interactive shell.

1. **number** · What UID appears in the account line?
2. **exact** · Which login shell is configured?
3. **multi** · Which offboarding controls address access beyond password login? Select all that apply.

### 9 · Group Management

Easy · Identity and System Management · 45 min · Terminal Playground · [Official reference](https://man7.org/linux/man-pages/man8/usermod.8.html)

Create a department group · Append and verify membership

Add a test auditor without changing the auditor’s primary GID.

1. **number** · What is the Finance GID?
2. **command** · Which command appends finance for ana?
3. **text** · Which primary group must remain unchanged?

### 10 · File Ownership and Permissions

Easy · Identity and System Management · 45 min · Permission calculator · [Official reference](https://www.gnu.org/software/coreutils/manual/html_node/File-permissions.html)

Calculate directory access · Restore group collaboration

Give the owner full access and grant the group read and traversal only.

1. **mode** · What octal mode satisfies the stated policy without special bits?
2. **mode** · Which octal mode describes a file requested as 0666 with mask 027?
3. **choice** · Which directory permission permits traversal?

### 11 · Administrative Privileges

Easy · Identity and System Management · 45 min · Terminal Playground · [Official reference](https://www.sudo.ws/docs/man/sudoers.man/)

Delegate one fixed command · Validate policy and denied actions

Design read-only status delegation for a second service.

1. **command** · Which command checks all sudoers syntax?
2. **choice** · Which action does this rule authorize?
3. **exact** · Which flag removes the pager?

### 12 · Package Management

Easy · Identity and System Management · 45 min · Terminal Playground · [Official reference](https://documentation.ubuntu.com/server/how-to/software/package-management/)

Preview a package transaction · Confirm package provenance and version

Explain how a stale mirror changes an upgrade plan.

1. **exact** · Which missing package prevents installation in the sample?
2. **command** · Which command previews the Ubuntu install?
3. **order** · Order a trusted recovery.

### 13 · Process Management

Easy · Daily Server Operations · 45 min · Process and service simulator · [Official reference](https://man7.org/linux/man-pages/man1/ps.1.html)

Trace a worker to its parent · Select a controlled termination

Explain how to lower the priority of a new batch job.

1. **number** · Which PID consumes 97 percent CPU?
2. **number** · Which PID should reap process 421?
3. **choice** · Which signal requests graceful termination?

### 14 · Service Management with systemd

Easy · Daily Server Operations · 45 min · Process and service simulator · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)

Trace a service dependency · Restore and verify the listener

Determine whether After alone starts a missing dependency.

1. **exact** · Which recorded variable prevents startup?
2. **number** · Which port should the restored listener use?
3. **command** · Which command restarts only ledger?

### 15 · Linux Logs and Journaling

Easy · Daily Server Operations · 45 min · Log analysis · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

Filter unit logs by time · Distinguish kernel and application symptoms

Trace an SSH login through the storage cascade without assuming it caused the failure.

1. **text** · Which source reports the first recorded error?
2. **number** · How many seconds separate the first error and failed unit?
3. **exact** · Which journalctl flag selects kernel messages?

### 16 · Task Scheduling

Easy · Daily Server Operations · 45 min · Cron expression trainer · [Official reference](https://man7.org/linux/man-pages/man5/crontab.5.html)

Interpret a five-field schedule · Recover missing output

Schedule a Saturday run at 04:30 in Manila.

1. **exact** · Which absolute executable path fixes the recorded lookup?
2. **number** · At which minute of the hour does this job run?
3. **choice** · Which evidence best verifies job completion?

### 17 · Disk and Resource Monitoring

Easy · Daily Server Operations · 45 min · Storage and LVM simulator · [Official reference](https://www.gnu.org/software/coreutils/manual/html_node/df-invocation.html)

Compare block and inode utilization · Report memory and load context

Explain high df usage with low du after log rotation.

1. **number** · How much free space in GiB remains?
2. **number** · How many free inodes remain?
3. **command** · Which command checks root inode usage?

### 18 · Basic Linux Networking and SSH

Easy · Daily Server Operations · 45 min · Terminal Playground · [Official reference](https://documentation.ubuntu.com/server/how-to/security/openssh-server/)

Trace routing and DNS · Verify SSH binding and key ownership

Investigate a successful DNS response followed by connection refused.

1. **ip** · Which resolver answers the direct query?
2. **ip** · Which address restricts the listener to this host?
3. **multi** · Which two conditions require separate attention? Select all that apply.

### INC-LNX-001 · Restore a Department Server

Easy · Practical challenge · 120 min · Terminal Playground · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

Identify fin01 and record health · Repair Ana’s group and directory access · Recover dependencies and the scheduled report · Submit an incident report and shift handoff

Reproduce a second outage by stopping only PostgreSQL. Recover and document the minimum actions.

1. **exact** · Which host appears in the incident evidence?
2. **text** · Which supplementary group does Ana lack?
3. **mode** · What directory mode meets the access policy?
4. **choice** · Which unit must recover before the application?
5. **command** · Which command restores the ledger process after its dependency returns?
6. **exact** · What executable replaces the bare report command?
7. **number** · At what hour does the daily job run?
8. **multi** · Which handoff evidence confirms separate recovery paths? Select all that apply.

### 19 · Disks, Partitions and Block Devices

Medium · Storage and Filesystem Administration · 75 min · Storage and LVM simulator · [Official reference](https://man7.org/linux/man-pages/man8/lsblk.8.html)

Match a virtual serial to a device · Identify partition tables and existing signatures

Identify an NVMe partition after a device renumbering.

1. **exact** · Which serial identifies the added disk?
2. **exact** · Which recorded partition contains root?
3. **multi** · Which checks are necessary before approving the disposable target? Select all that apply.

### 20 · Filesystem Administration

Medium · Storage and Filesystem Administration · 75 min · Configuration workbench · [Official reference](https://man7.org/linux/man-pages/man5/fstab.5.html)

Identify a filesystem by UUID · Validate a persistent mount before reboot

Review a second entry with the correct UUID but wrong filesystem type.

1. **exact** · Which UUID belongs in this exercise entry?
2. **number** · Which check order does the recorded data entry request?
3. **command** · Which command reports the active mount at /srv/data?

### 21 · Logical Volume Management

Medium · Storage and Filesystem Administration · 75 min · Storage and LVM simulator · [Official reference](https://man7.org/linux/man-pages/man8/lvextend.8.html)

Trace PV to VG to LV · Verify filesystem growth after allocation

Plan a further 2 GiB extension with no VG space left.

1. **number** · How many GiB can the VG supply without expansion?
2. **number** · After adding 4 GiB how large is the LV in GiB?
3. **exact** · Which short flag requests filesystem growth?

### 22 · RAID and Storage Redundancy

Medium · Storage and Filesystem Administration · 75 min · Storage and LVM simulator · [Official reference](https://man7.org/linux/man-pages/man8/mdadm.8.html)

Calculate redundant capacity · Recognize degraded and rebuilding arrays

Compare four 32 GiB members in RAID 5 and RAID 10.

1. **number** · How many active members remain in the recorded degraded pair?
2. **number** · What is the ideal usable GiB of four 32 GiB disks in RAID 6?
3. **choice** · Which state shows the mirror restored?

### 23 · Storage Diagnostics and Recovery

Medium · Storage and Filesystem Administration · 75 min · Log analysis · [Official reference](https://docs.kernel.org/admin-guide/ext4.html)

Correlate EIO with device events · Separate likely failure domains and plan recovery

Investigate simultaneous resets on three drives with stable media counters.

1. **exact** · Which application error precedes the protective remount?
2. **exact** · Which error follows the read-only remount?
3. **number** · By how much did the CRC count rise?
4. **multi** · Which actions fit this evidence? Select all that apply.
5. **order** · Order the observed events.

### 24 · Backup and Restore Administration

Medium · Storage and Filesystem Administration · 75 min · Terminal Playground · [Official reference](https://www.gnu.org/software/tar/manual/tar.html)

Create and verify an archive · Measure data loss and recovery time

Assess the recovery against a 15-minute RPO and 30-minute RTO.

1. **number** · How many minutes of changes are at risk?
2. **number** · How many minutes did recovery take after failure?
3. **exact** · Which relative path must the restore include?

### 25 · Persistent Network Configuration

Medium · Linux Infrastructure Services · 75 min · Configuration workbench · [Official reference](https://netplan.readthedocs.io/en/stable/netplan-try/)

Select the active network manager · Verify a persistent route and resolver

Plan a static replacement for the same subnet.

1. **ip** · Which gateway in the approved offer is on the local subnet?
2. **ip** · Which resolver replaces the stale address?
3. **number** · How many seconds does the example allow for confirmation?

### 26 · Network File Services

Medium · Linux Infrastructure Services · 75 min · Terminal Playground · [Official reference](https://documentation.ubuntu.com/server/how-to/networking/install-nfs/)

Configure one read-only NFS export · Separate transport failure from identity mismatch

Investigate a readable mount that denies access to one employee.

1. **number** · Which TCP port does this NFSv4 lab use?
2. **exact** · Which export option maps remote root to an anonymous identity?
3. **choice** · What should the WSL2 analyst check first?

### 27 · Web Server Administration

Medium · Linux Infrastructure Services · 75 min · Configuration workbench · [Official reference](https://nginx.org/en/docs/beginners_guide.html)

Validate a server block · Recover the dynamic upstream

Diagnose a 403 when the index exists.

1. **number** · Which HTTP status affected the application path?
2. **number** · Which port should proxy_pass target?
3. **order** · Order the safe Nginx update.

### 28 · Reverse Proxies and Certificate Management

Medium · Linux Infrastructure Services · 75 min · Configuration workbench · [Official reference](https://docs.openssl.org/3.0/man1/openssl-s_client/)

Validate a TLS chain and hostname · Replace an expired lab certificate

Diagnose a valid certificate issued only to files.test.

1. **number** · Which verification error number appears?
2. **exact** · Which hostname must the renewed certificate cover?
3. **choice** · Which repair addresses the recorded fault?

### 29 · Database Administration Fundamentals

Medium · Linux Infrastructure Services · 75 min · Terminal Playground · [Official reference](https://www.postgresql.org/docs/current/backup-dump.html)

Restore a sample dump into a fresh database · Separate authentication from connection saturation

Diagnose a successful login followed by permission denied for table invoices.

1. **choice** · Which layer failed in the recording?
2. **number** · How many restored invoice rows should the sample contain?
3. **exact** · Which restore target keeps the sample database separate?

### 30 · Application Support and Deployment

Medium · Linux Infrastructure Services · 75 min · Process and service simulator · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

Trace the service environment · Recover the last working configuration

Plan a rollback when the release changed the database schema.

1. **text** · Which release was last healthy?
2. **exact** · Which value did the parser reject?
3. **multi** · Which checks demonstrate application recovery? Select all that apply.

### 31 · Advanced Permissions and Access Control

Medium · Security, Monitoring and Automation · 75 min · Permission calculator · [Official reference](https://man7.org/linux/man-pages/man5/acl.5.html)

Calculate effective ACL rights · Verify new file inheritance

Give auditors inherited read access without write access.

1. **exact** · Which mask limits Finance in the evidence?
2. **choice** · Which ACL applies automatically to new children?
3. **mode** · What mode combines SGID with owner and group full access only?

### 32 · Linux System Hardening

Medium · Security, Monitoring and Automation · 75 min · Configuration workbench · [Official reference](https://documentation.ubuntu.com/server/how-to/security/openssh-server/)

Audit effective SSH settings · Test a safe administrative fallback

Review a correct file mode with a denied service read on RHEL.

1. **exact** · Which setting violates the baseline?
2. **command** · Which command checks SSH daemon syntax without reloading?
3. **order** · Order the safe lab change.

### 33 · Linux Firewall Administration

Medium · Security, Monitoring and Automation · 75 min · Configuration workbench · [Official reference](https://documentation.ubuntu.com/server/how-to/security/firewalls/)

Identify the active firewall manager · Verify a scoped service policy

Explain a successful TCP connection with a failed TLS handshake.

1. **cidr** · Which source prefix is approved?
2. **number** · Which TCP port is permitted?
3. **choice** · What should a fresh Guest connection receive?

### 34 · Bash Scripting and Administrative Automation

Medium · Security, Monitoring and Automation · 75 min · Bash playground · [Official reference](https://www.gnu.org/software/bash/manual/bash.html)

Write a bounded health check · Test success and failure exit codes

Add a check for an inactive ledger unit in the VM script.

1. **number** · What status does the VM example return for a nonnumeric argument?
2. **exact** · Which positional parameter supplies the threshold?
3. **command** · Which command checks Bash syntax without execution?

### 35 · Monitoring and Alerting

Medium · Security, Monitoring and Automation · 75 min · Performance dashboard · [Official reference](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

Compare two scrape targets · Test a controlled capacity alert

Reduce repeat notifications for a flapping test exporter.

1. **exact** · Which target reports a failed scrape?
2. **number** · How many minutes must the condition persist?
3. **choice** · What does connection refused plus an inactive exporter suggest?

### 36 · Advanced Troubleshooting and Incident Management

Medium · Security, Monitoring and Automation · 75 min · Log analysis · [Official reference](https://man7.org/linux/man-pages/man1/iostat.1.html)

Reconstruct a multi-service timeline · Separate trigger, contributor and impact

Decide what evidence would disprove the timeout diagnosis.

1. **exact** · Which change immediately preceded the first recorded 504?
2. **number** · By how many seconds did the response exceed the new timeout?
3. **choice** · Which workload continued through successful recovery?

### CHG-LNX-001 · Deploy and Recover an Application Server

Medium · Practical challenge · 240 min · Process and service simulator · [Official reference](https://documentation.ubuntu.com/server/)

Provision a VM and separate accounts · Build a persistent LV and restore the database · Validate proxy, firewall and metrics · Test scheduled backups and restore integrity · Recover an injected failure · Submit a change record, rollback plan and KMS runbook

Plan a recovery if the mount disappears after reboot.

1. **text** · Which account runs the application?
2. **number** · How many GiB remain unallocated in the example VG?
3. **exact** · Which mount must precede database recovery?
4. **number** · How many invoices verify the restore?
5. **choice** · Which request should the policy block?
6. **exact** · What variable broke the application?
7. **number** · Which TCP port should the proxy use upstream?
8. **order** · Order the dependency checks after rollback.
9. **multi** · Which records support closure? Select all that apply.

### 37 · Linux Boot Process and System Recovery

Hard · Advanced Linux Engineering and L2 Operations · 100 min · Configuration workbench · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/bootup.html)

Trace the boot sequence · Recover a failed lab mount

Distinguish an initramfs prompt with no root volume from this incident.

1. **order** · Order the normal boot stages.
2. **exact** · Which UUID should replace the missing value?
3. **choice** · Which file should receive the first reviewed correction?

### 38 · Linux Performance Engineering

Hard · Advanced Linux Engineering and L2 Operations · 100 min · Performance dashboard · [Official reference](https://docs.kernel.org/accounting/psi.html)

Compare CPU, memory and I/O pressure · Choose a baseline-driven response

Diagnose high load with idle CPU and high device wait.

1. **number** · How many MiB remain available?
2. **choice** · Which resource has the strongest evidence of contention?
3. **multi** · Which observations support the diagnosis? Select all that apply.

### 39 · Kernel and Resource Management

Hard · Advanced Linux Engineering and L2 Operations · 100 min · Process and service simulator · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)

Read cgroup limits · Apply and undo a runtime service limit

Explain why a 200 percent CPU quota can use two cores.

1. **number** · What was the original memory ceiling in MiB?
2. **exact** · Which option keeps the override temporary?
3. **choice** · What explains the kill despite free host memory?

### 40 · Advanced Storage Engineering

Hard · Advanced Linux Engineering and L2 Operations · 100 min · Storage and LVM simulator · [Official reference](https://man7.org/linux/man-pages/man7/lvmthin.7.html)

Distinguish pool and guest capacity · Plan a verified storage recovery

Plan an alert when metadata grows faster than data.

1. **number** · How many GiB remain in the data pool before extension?
2. **number** · How many GiB remain in the VG after allocating 15 GiB from 20?
3. **multi** · Which counters require separate monitoring? Select all that apply.

### 41 · Enterprise Identity and Authentication

Hard · Advanced Linux Engineering and L2 Operations · 100 min · Log analysis · [Official reference](https://documentation.ubuntu.com/server/how-to/sssd/with-active-directory/)

Separate discovery, time and identity lookup · Validate the domain path in order

Explain a successful id lookup during a directory outage.

1. **number** · How many seconds above policy was the clock offset?
2. **exact** · Which record type enables service discovery here?
3. **order** · Order the recorded recovery checks.

### 42 · Enterprise Logging and Security Operations

Hard · Advanced Linux Engineering and L2 Operations · 100 min · Log analysis · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html)

Correlate a shared change ID · Separate file changes from service symptoms

Plan a retention check for a collector with incomplete events.

1. **exact** · Which change ID correlates the events?
2. **exact** · Which server logged the downstream 502?
3. **number** · How many seconds elapsed from the service stop to the 502?

### 43 · Proxmox and KVM Administration

Hard · Virtualization, Containers and Reliability · 100 min · Terminal Playground · [Official reference](https://pve.proxmox.com/pve-docs/qm.1.html)

Plan an isolated full clone · Verify a backup restoration under a new ID

Plan a two-node migration when the destination lacks vmbr9.

1. **number** · Which example ID belongs to the restored copy?
2. **exact** · Which bridge isolates the clone?
3. **order** · Order a safe restore test.

### 44 · LXC and Container Administration

Hard · Virtualization, Containers and Reliability · 100 min · Filesystem Explorer · [Official reference](https://pve.proxmox.com/pve-docs/pct.1.html)

Calculate the mapped host identity · Plan a read-only bind mount repair

Map a service UID of 1105 in the same range.

1. **number** · Which host UID represents Jellyfin in this example?
2. **number** · How many identities does the displayed UID range cover?
3. **choice** · Which access change preserves the design?

### 45 · Docker and Docker Compose

Hard · Virtualization, Containers and Reliability · 100 min · Configuration workbench · [Official reference](https://docs.docker.com/compose/)

Validate a multi-container project · Restore a working application image

Plan an image update with a schema migration.

1. **exact** · Which image was healthy before the change?
2. **exact** · Which name holds persistent database data?
3. **command** · Which command validates the Compose model quietly?

### 46 · Kubernetes Fundamentals

Hard · Virtualization, Containers and Reliability · 100 min · Configuration workbench · [Official reference](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

Trace a Service to ready Pods · Recover a failed readiness probe

Diagnose ready Pods with empty Service endpoints.

1. **number** · What port should the readiness probe use?
2. **number** · How many replicas should be ready?
3. **choice** · Which condition best explains the missing endpoints?

### 47 · High Availability and Load Balancing

Hard · Virtualization, Containers and Reliability · 100 min · Process and service simulator · [Official reference](https://docs.haproxy.org/2.8/configuration.html)

Test health-based routing · Identify remaining single points of failure

Calculate the majority in a three-voter cluster after one failure.

1. **text** · Which backend handled the recorded successful response?
2. **number** · How many consecutive failures remove A?
3. **number** · How many good checks must A pass before returning?

### 48 · Disaster Recovery and Business Continuity

Hard · Virtualization, Containers and Reliability · 100 min · Log analysis · [Official reference](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/plan-for-disaster-recovery-dr.html)

Calculate actual recovery time and data exposure · Sequence a clean restoration

Assess the same incident with a 30-minute RTO.

1. **number** · How many minutes of changes could be lost?
2. **number** · How many minutes remained in the RTO at approval?
3. **order** · Order the observed recovery milestones.

### 49 · Python for Linux Administration

Hard · Cloud, DevOps and Infrastructure Automation · 100 min · Terminal Playground · [Official reference](https://docs.python.org/3/library/subprocess.html)

Parse an approved inventory · Generate a structured health report with error handling

Extend the report with a separate count of unhealthy nodes.

1. **exact** · Which node returns a failed health observation?
2. **number** · What exit status indicates a parsing exception?
3. **choice** · Which kernel does the collector record?

### 50 · Git and Configuration Management

Hard · Cloud, DevOps and Infrastructure Automation · 100 min · Terminal Playground · [Official reference](https://git-scm.com/docs/git-revert)

Inspect a configuration diff · Prepare a reversible change on a branch

Resolve a mock conflict when two branches change the same port.

1. **number** · What port must the reversal restore?
2. **command** · Which command reverses the latest fixture commit without opening an editor?
3. **choice** · What should happen before merging the repair?

### 51 · Ansible and Fleet Administration

Hard · Cloud, DevOps and Infrastructure Automation · 100 min · Configuration workbench · [Official reference](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

Run a local check-mode rehearsal · Verify idempotency across two targets

Modify only web02.conf and predict the next diff.

1. **number** · How many hosts enter each batch?
2. **exact** · Which alias failed in the incident log?
3. **number** · What changed count indicates convergence on a clean repeat?

### 52 · Cloud Administration and Infrastructure as Code

Hard · Cloud, DevOps and Infrastructure Automation · 100 min · Terminal Playground · [Official reference](https://developer.hashicorp.com/terraform/cli/commands/validate)

Validate an offline Terraform design · Map compute, identity and storage controls

Estimate total disk for one extra node.

1. **number** · What total capacity in GiB does the sample output calculate?
2. **command** · Which command validates the initialized Terraform configuration?
3. **multi** · Which choices fit the approved design? Select all that apply.

### 53 · CI/CD and Application Operations

Hard · Cloud, DevOps and Infrastructure Automation · 100 min · Bash playground · [Official reference](https://docs.github.com/en/actions/get-started/understand-github-actions)

Build a local validation pipeline · Reject an unhealthy release and roll back

Add a gate for a missing configuration file.

1. **text** · Which environment handles requests after a failed health gate?
2. **number** · Which exit status marks an empty application file?
3. **order** · Order the release controls.

### 54 · Site Reliability Engineering and Automated Operations

Hard · Cloud, DevOps and Infrastructure Automation · 100 min · Performance dashboard · [Official reference](https://sre.google/sre-book/service-level-objectives/)

Calculate an error budget · Route a deduplicated incident for human approval

Compare request success with latency as a second SLI.

1. **number** · How many failed requests does this SLO allow?
2. **number** · How many failures exceed the budget?
3. **choice** · How should the second F17 alert affect the ticket queue?
4. **multi** · Which steps belong before a live remediation? Select all that apply.

### PRJ-LNX-001 · Enterprise Linux Operations Platform

Hard · Practical challenge · 360 min · Log analysis · [Official reference](https://sre.google/workbook/incident-response/)

Design a segmented multi-server topology and reusable template · Verify identity, persistent storage and firewall access · Deploy the application, database, reverse proxy and redundant backends · Configure centralized logs, alerts and scheduled backups · Demonstrate repeatable Ansible deployment and Git review · Verify restoration and incident recovery · Submit cloud plan, RCA, recovery procedure and operational handoff

Design recovery from loss of db01 while both application nodes are healthy.

1. **number** · Which VLAN may reach the VIP in the evidence?
2. **number** · What database port should remain private?
3. **exact** · Which host lost readiness?
4. **exact** · Which change introduced the mismatch?
5. **number** · Which port restores compatibility with the proxy?
6. **number** · How many minutes separate deployment from both nodes becoming ready?
7. **number** · Which restored invoice count is required?
8. **choice** · Why did a VIP probe still return 200?
9. **order** · Order the approved incident response.
10. **multi** · Which evidence supports the operational handoff? Select all that apply.
