# Job market evidence and competency gaps

[Phase 0](../roadmap/allsafe-ops-career-readiness.md) · [Current modules](module-inventory.md) · [Recommended pathways](pathway-catalog.md)

Prioritize an independently verified Linux support shift. Add a restore, an access control test and a client update.
These tasks combine several common requirements. They also produce work samples for application support and small freelance engagements.

## What the sources establish

**User-supplied sample.** The earlier review covered 50 targeted public Upwork listings.
Entry level accounted for 2%, intermediate for 52% and expert for 46%.
The table uses the supplied percentages. Categories can overlap. The sample has no supplied collection date or sampling frame.
The workspace and repository contained no `Upwork-Linux-50.html`. Individual requirements and coding could not be independently checked.
Do not use these proportions as national statistics, hiring odds, salary evidence or instructional time allocations.

**Additional observations, reviewed 30 December 2026 UTC.** I read employer post text in a public archive of Hacker News hiring threads.
I examined [September](https://github.com/hacker-job/hacker-job/blob/main/data/jobs/2026-09.json),
[October](https://github.com/hacker-job/hacker-job/blob/main/data/jobs/2026-10.json),
[November](https://github.com/hacker-job/hacker-job/blob/main/data/jobs/2026-11.json) and
[December](https://github.com/hacker-job/hacker-job/blob/main/data/jobs/2026-12.json) records.
I searched the text for Philippines, Manila, Cebu, APAC, worldwide and operations terms.
I used the post text for scope and geography. The links identify source posts by archive ID.
These are selected examples. I did not verify that applications remain open.

| Posted in 2026 | Employer and role | Evidence from the post | Geography and limits |
|---|---|---|---|
| Nov 2 | [Simple Analytics, DevOps Engineer](https://news.ycombinator.com/item?id=50338732) | Bare-metal reliability, database migration, Ansible, OpenTofu, Compose, Grafana, GitHub Actions and asynchronous communication | Worldwide, any time zone. Relevant to a Philippine applicant. No explicit junior designation. |
| Nov 2 | [MixRank, Software Engineers](https://news.ycombinator.com/item?id=50339013) | Python, PostgreSQL, Linux and Git. Automated development setup and frequent deployments. | All geographies. Adjacent engineering role. |
| Sep 3 | [Trax, Architect](https://news.ycombinator.com/item?id=49550471) | Data-heavy application operations, security, communication and problem solving | Onsite Cebu option. Senior architecture role. Exclude from L1 demand. |
| Nov 6 | [NetBird, Technical Support Engineer](https://news.ycombinator.com/item?id=50392398) | Help customers deploy and debug Linux, WireGuard, cloud and Kubernetes. Report findings to engineering. | US/EST hours. Philippine eligibility unconfirmed. |
| Dec 2 | [Rangeview, IT Infrastructure & Systems Engineer](https://news.ycombinator.com/item?id=50734621) | Linux, self-hosting, networking, storage, automation and personal homelab projects | Onsite California with US person requirement. Skills comparison only. |
| Dec 4 | [Braid Technologies, DevOps Engineer](https://news.ycombinator.com/item?id=50766939) | AWS, CloudFormation, VPN, DNS, TLS, delivery pipelines, packet analysis, audit controls and on-call | US authorization and 6+ years. Advanced comparison only. |

The [November DigitalTolk post](https://news.ycombinator.com/item?id=50349601) explicitly includes the Philippines.
It seeks a senior software engineering manager. It provides no relevant Linux skill list, so I excluded it.
No entry-level Philippine Linux vacancy was verified in this review.
Keep global, time-zone restricted and local roles separate. Do not merge these examples into the Upwork denominator.

JobStreet Philippines returned an environment proxy denial. Automatic approval review rejected a broad network allowlist change.
Direct coverage of Upwork, LinkedIn Jobs, JobStreet, Indeed and company career pages remains unverified.
For the next refresh, record the date, employer, source URL, time-zone window, Philippine eligibility, seniority and exact work outcome.
Separate required, preferred and inferred skills. Deduplicate reposts by employer, title and description.
Report counts by role and geography. Retain rejected listings with the reason for exclusion.

## Coverage against the targeted sample

L, N, S, H, P and A identify Linux, Network, SQL, Homelab, Proxmox and AI units.
D identifies a Docker state check with historical acceptance evidence. V identifies an unverified VirtualBox exercise.
See the [check inventory](../COMPETENCIES.md). Coverage describes the product, never an individual.
Priority and proposed evidence are design judgments. P0 protects a first support shift. P1 extends employable practice. P2 adds specialization.

| Observed keyword | Sample | Evidence at a504d16 | Remaining demonstration | Priority |
|---|---:|---|---|---|
| Linux administration | 66% | L1–18, L31, L37. D access-request, receipt-package. V scheduled-heartbeat | Safely repair identity, package or service state and verify after restart | P0 |
| Security and hardening | 54% | L11, L31–33, L42, H14. V maintenance-access, signed-repository | Prove allowed and denied access, patch verification, integrity alert and safe recovery | P0 |
| Monitoring and alerting | 52% | L17, L35, L54, H12, N32–33. D worker-pressure checks measurements | Deliver and clear an alert. Detect a stale or falsely green dashboard during real client failure | P0 |
| Cloud platforms | 48% | L52, N49–51, S52. Local plan and models | Review IAM, private connectivity, restore and budget in provider-specific exercises | P1 |
| Troubleshooting | 46% | L36, N17, S36, Night Shift, D volume-pressure | Unknown cause, falsified hypothesis, no-hint retest and client-confirmed recovery | P0 |
| Backup and recovery | 42% | L24, L48, S30, S45, P31–36, H11. D restore-runbook | Restore a matched application and database to a clean target. Measure loss and elapsed recovery | P0 |
| Web, DNS and TLS | 42% | L27–28, N12, N34, H7–8. V web-health | Test dynamic content, virtual hosts, renewal, migration, rollback and business transaction | P0 |
| Docker | 34% | L45, H9, N46. V container-inventory | Build and update a Compose stack. Preserve data through restart and rollback | P1 |
| CI/CD | 34% | L50, L53 and A57. Shell deployment exercise | Review a workflow, build once, release to staging and reverse a rejected deployment | P1 |
| Infrastructure as Code | 18% | L51–52, N53, H17–18 | Explain drift and state, reject an unsafe plan and show repeatability | P1 |
| Bash, shell or Python | 16% | L3, L6, L34, L49, S49–50, N52. D restore-runbook | Write and test a bounded tool with bad input, timeout, partial failure and correct exit status | P0 |
| Kubernetes | 14% | L46, H10, N46 | Diagnose workload selection, startup and readiness. Check data path and rollback | P2 |
| Proxmox | 12% | P1–57, L43–44, H1–2. Management is simulated | Distinguish analysis from authorized guest operation. Verify isolated recovery and reject identity drift | P1 |

**Inferred foundations.** Shell fluency connects almost every support task. Teach it before automation even with a 16% explicit mention.
Teach safe escalation, reproducibility, UTC and Manila time conversion, and concise updates from week one.
The user's governance and development experience supports earlier placement in SQL, Git and debugging.
Require the same practical evidence for everyone. Do not infer root access experience from job tenure.

## Gaps that topic counts hide

- L3 includes manuals. L6 includes pipes, redirection and text processing. Add a multi-step exercise on environment inheritance, quoting and failures.
- L19's final hint links a partition UUID to a filesystem. A partition identifier belongs to the partition entry.
  A filesystem UUID belongs to the filesystem. Demonstrate the difference using a recorded device listing.
- L34 explicitly warns about a masked command failure. Turn the warning into a test. L37 teaches boot after service and mount tasks.
  Move an overview of boot dependencies earlier. Keep rescue work later.
- L27 covers Nginx and mentions Apache. L18 uses an SFTP client. The audit found no dedicated graded PHP-FPM,
  hosting panel, SPF/DKIM/DMARC or restricted SFTP server deployment unit. Add synthetic hosting migrations and delivery troubleshooting.
- L35 names Prometheus, Node Exporter, Grafana and Alertmanager. Add end-to-end notification, Uptime Kuma and planned downtime drills.
  A single scrape cannot establish user availability.
- S30 and S45 include restore checks. Their graded answers cannot establish that a clean database was recovered.
  S10, S17, S21, S35, S40 and S51 also have timezone-sensitive proofs. See the [test record](../roadmap/allsafe-ops-career-readiness.md).
- H5, N22 and P26 cover overlapping VLAN work. H8, L28 and N34 revisit reverse proxies.
  H17–18, L51–52 and N53 revisit automation. Give each shared concept one identity and keep the distinct operational contexts.
- The interview course supports application support. Add a paid-work simulation with explicit scope, exclusions, estimate, approval, change window and handover.
  This recommendation comes from the user's freelance goal. No frequency is inferred.

## Standards and currency

Use observable tasks from the following official material. These references do not imply certification equivalence.

| First-party source examined | Application to the proposal |
|---|---|
| [Docker Compose startup order](https://github.com/docker/docs/blob/main/content/manuals/compose/how-tos/startup-order.md) | Separate container start from dependency readiness. Test a health check and client behavior. |
| [Kubernetes probes](https://github.com/kubernetes/website/blob/main/content/en/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes.md) | Distinguish removing traffic from restarting the workload. Assess startup separately. |
| [MicrosoftLearning course title](https://github.com/MicrosoftLearning/AZ-104-MicrosoftAzureAdministrator/blob/master/readme.md) and [data protection lab](https://github.com/MicrosoftLearning/AZ-104-MicrosoftAzureAdministrator/blob/master/Instructions/Labs/LAB_10-Implement_Data_Protection.md) | The AZ-104 Microsoft Azure Administrator course covers vault configuration, VM backup, monitoring and replication. Use these lab tasks as examples. |
| [Proxmox access control](https://github.com/proxmox/pve-docs/blob/master/pveum.adoc) | Distinguish identity, object path, privileges and token scope before access. |
| [Existing Linux technical review](../LINUX_IMPLEMENTATION.md) and [Proxmox version notes](../PROXMOX_INVENTORY.md) | Keep distribution and version assumptions visible. Recheck examples before release. |

**Certification alignment remains open.** A training lab cannot verify a current exam blueprint.
No certification objective or exam weighting is counted as verified here.
Before tagging a skill, capture the current name, version, objective text, URL, retrieval date and practical evidence.
Use the publisher pages for [Red Hat](https://www.redhat.com/en/services/training/ex200-red-hat-certified-system-administrator-rhcsa-exam),
[Linux Foundation](https://training.linuxfoundation.org/certification/linux-foundation-certified-sysadmin-lfcs/),
[CompTIA](https://www.comptia.org/en-us/certifications/linux/),
[AWS operations certifications](https://aws.amazon.com/certification/) and
[Microsoft Learn](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-104).
Treat these as verification targets only. Retire old mappings by version without removing learner records.
