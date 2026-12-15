# Linux pathway checkpoint

- [x] 1–2. Inspect FastAPI, SQLite, both current tracks, authorization, KMS, diagrams and browser tests.
- [x] 3–7. Migrate the shared learning engine. Add the dashboard, assessment shortcuts, lessons and architecture diagrams.
- [x] 8–9. Implement the simulated terminal and Linux tools.
- [x] 10–11. Write modules 1–3 and INC-LNX-001.
- [x] 12–13. Write modules 4–6 and CHG-LNX-001.
- [x] 14–15. Write modules 7–9 and PRJ-LNX-001.
- [x] 16–19. Connect Service Desk, KMS, related lessons and competency results.
- [x] 20–21. Verify both tracks and update the manuals.

Easy has 18 lessons and 56 topic questions. INC-LNX-001 adds eight. Medium has 18 lessons and 56 questions plus nine challenge questions. Hard has 18 lessons and 55 questions plus ten challenge questions.

The [inventory](LINUX_INVENTORY.md) lists every question and practice ticket. All 54 topics have guided and independent exercises. The three challenges use separate assessments. The [learner guide](USER_GUIDE.md#start-linux-system-administration) covers progress, hints, terminal controls and documentation. See [deployment](DEPLOYMENT.md#upgrade-an-existing-installation) for migration 005.

## Functional checks

- [x] Verify the 57-unit sequence, direct access, 80% threshold, saved answers, hints, retries and gated challenges.
- [x] Verify separate Network and Linux progress. Check the earlier guest results and the optional combined project gate.
- [x] Open all Linux lessons and challenges in Chromium. Check diagrams and layout at 320 and 1280 pixels.
- [x] Exercise the simulated terminal, Filesystem Explorer, permissions, processes, cron, storage, logs, performance, Bash and configuration tools.
- [x] Verify Service Desk links, saved terminal state, KMS draft creation, Markdown preview and progress after sign-in.

The [acceptance record](ACCEPTANCE_TESTS.md#linux-system-administration-pathway) lists the results. The full suite passed 50 tests. One live VirtualBox test requires an enrolled template. All nine JavaScript tests passed.

## Technical review

The base examples use Ubuntu Server 24.04 LTS. RHEL 9 comparisons explain distribution differences. The following upstream references informed specific checks.

| Topics | Reference and review scope |
|---|---|
| 20, 23 | [Linux 6.8 ext4](https://github.com/torvalds/linux/blob/v6.8/Documentation/admin-guide/ext4.rst) explains read-only remounts after errors. |
| 39 | [systemd 255 resource control](https://github.com/systemd/systemd/blob/v255/man/systemd.resource-control.xml) describes MemoryMax and CPUQuota. |
| 40 | [LVM thin provisioning](https://github.com/lvmteam/lvm2/blob/main/man/lvmthin.7_main) distinguishes data and metadata usage. |
| 44 | [Proxmox container management](https://github.com/proxmox/pve-docs/blob/master/pct.adoc) explains bind mounts and unprivileged containers. |

### Certification review plan

Use this table to check the [RHCSA EX200 objectives](https://www.redhat.com/en/services/training/ex200-red-hat-certified-system-administrator-rhcsa-exam) and [LFCS domains](https://training.linuxfoundation.org/certification/linux-foundation-certified-sysadmin-lfcs/). The environment returned HTTP 403 for both sites. This table identifies related lessons. It does not establish current exam coverage.

| Skill area | Linux topics |
|---|---|
| Essential tools and shell scripting | 1–7, 34 |
| Users, groups and privileges | 8–11, 31, 41 |
| Software, processes, logs and scheduling | 12–17, 35–39, 42 |
| Local and shared storage | 19–24, 26, 40 |
| Networking and service access | 18, 25, 27–30, 32–33 |
| Virtualization and containers | 43–46 |

## Limits and next checks

- The terminal models selected commands. Bash supports a bounded subset. Recorded examples remain separate from the simulated files.
- The configuration workbench checks exact fragments. Use the real product validator before changing a disposable VM.
- The storage model assumes equal disks and omits metadata overhead. RAID 10 failures start in one mirror pair.
- Time estimates use visible browser activity. Self-checks record the learner’s own report. No external lab validation occurs.
- Cases use consistent synthetic evidence. Dispatch times vary by account. The app leaves n8n, Telegram and Discord configuration to the learner.

Next, check the current exam objectives against the table. Record the exam versions and any gaps. Use disposable Ubuntu and RHEL-family VMs to verify the remaining commands. Run the VirtualBox catalog on an enrolled host. Complete native Windows and screen-reader checks in the [release checklist](RELEASE_CHECKLIST.md).
