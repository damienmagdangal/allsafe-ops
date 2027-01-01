# Implementation status

## Verified baseline
Work resumed at commit `647605c`. The status file said development was in progress. The repository had no acceptance record. The checkout contained uncommitted providers, catalog content, web and worker modules, and editor assets. The team kept those files, integrated them, ran tests, and committed them.

| Milestone | Current state |
|---|---|
| 0 — discovery | Nine repositories evaluated at pinned commits. Five reference-only decisions, two rejected runtimes and two deferred integrations. |
| 1 — foundation | Local accounts, migrations, branding, navigation, settings, health and startup paths are implemented. Concurrent migrations tested. |
| 2–3 — providers and catalog | Nine real Docker exercises pass. Nine VirtualBox exercises have reviewed manifests, private handlers and fixtures. VM execution, Windows host compatibility and the optional Rocky variant still need live verification. |
| 4–5 — automation and assessment | Ticket creation, reservation, quota, escalation, recovery, scoring, notes, drafts and safe closure implemented. A real browser shift passes on Docker. Recovery failure and concurrent quotas have separate control-plane tests. |
| 6 — knowledge base | Source and rich editors, search, templates, revisions, attachments, publication, local draft recovery and access controls implemented. Browser and API checks cover representative flows. |
| 7–8 — learning and operations | Assessment prerequisites, self-reported activities, kanban, dashboard, recent knowledge, quota history and structured portfolio export implemented. The navigation checks cover the authenticated landing pages at 320 and 1280 pixels. Human screen-reader review remains open. |
| 9–10 — notifications and mentoring | Durable outbox, bounded retry, optional signature, local receiver and manual course implemented. Progressive hints use the reviewed registry. No external AI is required. Telegram and Discord delivery are learner-run exercises. |
| 11–12 — acceptance and release | Linux acceptance and encrypted backup tests run. The initial release gate remains open pending full-VM, Windows, accessibility and final dependency review. |

## Resume
From the repository root, install the test requirements, build the lab image, and run the suite below. See docs/ACCEPTANCE_TESTS.md for executed runs, docs/DEPLOYMENT.md to start services, and docs/RELEASE_CHECKLIST.md for outstanding checks.

```bash
.venv/bin/python -m pip install -r requirements-test.txt
docker build -t allsafe-ops-lab:1 lab
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
```

The next infrastructure task requires an enrolled VirtualBox host. Follow docs/VIRTUALBOX.md. First verify isolation and terminal input on a fresh clone, then run the complete catalog. From an activated Windows PowerShell environment:

```powershell
$env:ALLSAFE_OPS_LIVE_CATALOG = 'virtualbox'
python -m unittest discover -s tests -p test_catalog_live.py -v
```

Record guest versions, image integrity, scenario results, restore state and clone cleanup. Record failures by scenario ID. Keep the n8n exercise manual.

The prior Linux baseline at 45723f4 was reproduced with 29 passes and one hardware-dependent skip. The source checkout includes built browser assets, so normal startup requires no JavaScript build.

## 29 November continuation
VirtualBox is the next incomplete provider milestone. This Linux environment lacks VBoxManage, a virtualization device and an enrolled template. The adapter now parses LF and CRLF output and checks the registration UUID, clone folder and network adapters as separate fields. The catalog verifier exercises PTY input, resize and hostname before scenario preparation on its first guest. The command passed against real Docker. Execute the enrolled-host commands above to verify VirtualBox.

Milestone 11 also advanced on this host. The 12 authenticated module landing pages passed automated keyboard, focus, navigation and reflow checks at both tested widths. A narrow-screen axe-core pass found zero violations for the selected WCAG rule sets after fixes to scrolling controls. Native Windows Docker transport, real VM scenarios, human screen-reader testing and release risk review remain open.

Published OS package fixes were applied to the guest and application images. Scans of the rebuilt images report 23 Ubuntu findings and 226 Debian findings, with zero remaining listed fixes. The Debian results include 53 high-severity package findings. npm audit and the Windows x64 Python dependency audit reported zero known findings. All 25 Windows runtime wheels were downloadable. See docs/SECURITY.md for the scanning scope and docs/ACCEPTANCE_TESTS.md for evidence. The optional n8n integration remains a manual course.

Final regression result for this continuation: 34 passed, one VirtualBox skip (35 discovered in 110.450 seconds). The rebuilt Compose pair passed the health smoke check. No test guests were left running.

## Previous nine-topic network track

Operations Center now links to the existing Linux roadmap and a separate Network Administration track. The nine topics include 45 questions. The first five topics need no physical switch. The capstone uses a training ticket and manual checks.

Migration 003 adds one SQLite table for network progress. It leaves Linux attempts and workboard records unchanged. FastAPI checks the signed-in learner’s access for each lesson, answer and checklist update. Four correct answers unlock the next topic. The app saves correct answers during review.

The app does not connect to Proxmox or pfSense. VM 100’s role and bridge assignments still require local discovery. See [acceptance evidence](docs/ACCEPTANCE_TESTS.md) for the test scope.

## Network Administration pathway

Operations Center links to the existing Linux roadmap and the new network dashboard. The pathway contains three stages and nine modules. It includes 54 topics, 172 topic questions, three practical challenges and 15 challenge questions. See the [implementation checklist](docs/NETWORK_IMPLEMENTATION.md) and [question inventory](docs/NETWORK_INVENTORY.md).

Migration 004 preserves the previous nine-topic records for review. It stores new answers, attempts, study time, hints, checklist selections and practice records per account. FastAPI enforces prerequisites, including every challenge. A pass requires a checked answer for each question and at least 80% correct. The final assessment awards pathway completion. Hands-on tasks use self-checks.

Network simulations do not need a guest provider. The [deployment manual](docs/DEPLOYMENT.md) covers installation and upgrades. No n8n configuration changed.

The final pathway run passed 42 tests. The live VirtualBox catalog skipped because this host lacks an enrolled template. All four JavaScript tests passed. The Linux lab image built with the revised Ubuntu package pins. See [final test results](docs/ACCEPTANCE_TESTS.md#final-pathway-run) and [remaining release checks](docs/NETWORK_IMPLEMENTATION.md#remaining-release-checks).

## Linux System Administration pathway

The [Linux checklist](docs/LINUX_IMPLEMENTATION.md) covers milestones 1–21. The [inventory](docs/LINUX_INVENTORY.md) lists nine modules, 54 topics, 167 topic questions and 27 challenge questions. The pathway includes 57 practice tickets, ten tools and 19 competency domains.

Migration 005 preserves guest lab history and Network progress. Each pathway has its own prerequisites and assessment results. Linux supports direct assessment, guided practice, three challenges and automatic KMS drafts. The original guest lab roadmap remains available under **Analyst Development Program**.

See [acceptance evidence](docs/ACCEPTANCE_TESTS.md#linux-system-administration-pathway) for test results. Follow the [upgrade instructions](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before deploying. Start with [Introduction to Linux Administration](http://127.0.0.1:8000/#linux/1) on a local installation.

## SQL and Database Support pathway

The [SQL inventory](docs/SQL_INVENTORY.md) covers nine modules, 54 topics, 177 topic questions and 29 challenge questions. Learners can run 38 SQL drills and investigate 20 AdOps incidents. The independent CSlash course includes 360 minutes of practice and a 150-question interview bank.

Migration 006 adds private practice records. SQL uses separate progress IDs in the shared assessment engine. The pathway reuses KMS drafts, Service Desk, Workboard and the existing account system. The lab uses browser PostgreSQL. MySQL, Oracle and infrastructure diagnostics use recorded examples.

See the [implementation checklist](docs/SQL_IMPLEMENTATION.md), [acceptance evidence](docs/ACCEPTANCE_TESTS.md#sql-and-database-support), [upgrade procedure](docs/DEPLOYMENT.md#upgrade-an-existing-installation) and [learner guide](docs/USER_GUIDE.md#start-sql-and-database-support).

## Homelab Engineering and workspace

- [x] Add the fourth pathway with independent progress. Keep the three existing progression sequences.
- [x] Write nine modules with 18 guided lessons and 18 independent exercises. Include 54 topic questions.
- [x] Add three recovery drills with 15 challenge questions. Include a practice ticket and rollback steps in every unit.
- [x] Add six optional exercises to each existing pathway. Keep the drills separate from live infrastructure.
- [x] Connect Service Desk, Workboard, assessment history and KMS drafts.
- [x] Update the shared navigation, themes and dashboard. Include search, activity charts, streaks and achievements.
- [x] Document the [inventory](docs/HOMELAB_INVENTORY.md), [learner steps](docs/USER_GUIDE.md#start-homelab-engineering) and [upgrade steps](docs/DEPLOYMENT.md#homelab-engineering-and-workspace-update).

See [acceptance evidence](docs/ACCEPTANCE_TESTS.md#homelab-engineering-and-workspace). Validate any real equipment separately. The browser uses example device names and sample traffic. The course requires no provider, hardware purchase or n8n installation.

## Proxmox VE Administration

- [x] Add a fifth pathway with independent progress and a 9.2 baseline for VE 9.3.
- [x] Complete nine modules, 54 guided lessons, 54 independent tasks and 162 topic questions.
- [x] Add three gated recovery challenges with 24 questions. Include 57 practice tickets and automatic draft runbooks.
- [x] Add simulated diagnostic consoles, configuration comparisons, capacity estimates, quorum calculations and recovery time checks.
- [x] Verify all prerequisites, retries, review, sign-in persistence and previous pathway records.
- [x] Document the [inventory](docs/PROXMOX_INVENTORY.md), [learner guide](docs/USER_GUIDE.md#start-proxmox-ve-administration) and [deployment](docs/DEPLOYMENT.md#proxmox-ve-administration-update).

The [test runs](docs/ACCEPTANCE_TESTS.md#proxmox-ve-administration) passed 64 Python tests and 13 JavaScript tests. One VirtualBox test needs an enrolled template. No live Proxmox node was used.

## Homelab Inventory and Night Shift

- [x] Add SQLite migration 007. Keep all five pathway records and the previous guest results.
- [x] Add a private inventory with manual editing, CSV and JSON preview, JSON export and an editable M70q example.
- [x] Map physical links and required dependencies. Include a list view, outage simulation and recovery checks.
- [x] Save completed drills as editable KMS runbooks. Exclude inventory addresses and notes.
- [x] Review [learning designs](docs/LEARNING_DESIGN.md). Add five connected cases with two investigation routes each.
- [x] Keep the story optional. Reuse existing assessments, draft handovers and record simulation badges.
- [x] Add a skill map for 45 modules and 15 challenges. Add lesson navigation, focus mode and local bookmarks.
- [x] Add search and pathway filters for practice tickets. Keep live tickets and provider limits separate.
- [x] Document [inventory imports](docs/USER_GUIDE.md#map-your-homelab), [Night Shift](docs/USER_GUIDE.md#start-night-shift) and [upgrades](docs/DEPLOYMENT.md#homelab-inventory-and-night-shift-update).

The [acceptance checks](docs/ACCEPTANCE_TESTS.md#homelab-inventory-and-night-shift) passed 69 distinct Python tests and 13 JavaScript tests across two Python runs and one JavaScript run. The inventory uses recorded dependencies. It makes no connection to the M70q or VM 100. The live VirtualBox catalog still needs an enrolled template.

### Suggested future work

1. Compare measured recovery times and data loss with targets in a separate, authorized restore exercise.
2. Add a guided upgrade checklist. Include compatibility, tested backups, console access, recovery steps and post-update checks.
3. Extend the inventory model to cover redundant providers and automatic failover.
4. Add a monitoring dashboard for changes in simulated service health over time.

## Artificial Intelligence and workspace spacing

- [x] Inspect the existing layouts, reproduce the missing gap below the filters and review first-party course material.
- [x] Separate the Infrastructure Lab filters and cards. Align the buttons. Correct gaps in the workspace and lesson panels.
- [x] Protect terminal connections while the Service Desk refreshes the assignment.
- [x] Add the sixth card, learning path, Skill map, article search, practice tickets, Workboard actions and statistics.
- [x] Author 60 topics in 12 modules. Add one foundation project, four specialization projects and one enterprise capstone.
- [x] Add 228 graded questions. Enforce all prerequisites on the server. Preserve the previous unit IDs and learner progress.
- [x] Add browser training, retrieval, simulated release checks and 66 Python and Jupyter downloads.
- [x] Check all unit exports, unlocked branches, server grading, retries, reload, mobile layout and the existing pathways.
- [x] Publish the [research and inventory](docs/AI_INVENTORY.md), [learner guide](docs/USER_GUIDE.md#start-artificial-intelligence) and [deployment instructions](docs/DEPLOYMENT.md#artificial-intelligence-update).

See [acceptance evidence](docs/ACCEPTANCE_TESTS.md#artificial-intelligence-and-workspace-spacing). The existing VirtualBox release check still requires an enrolled test template. The AI pathway has no hardware dependency. Optional cloud runtimes and local GPU performance need separate checks.

## Career readiness pilot

Phase 1A and 1B add schema 8, time-zone independent SQL grading and the **Career readiness** view.
See the [pilot guide](docs/learning/readiness-pilot.md) for the evidence rules and known gaps.
Use the [upgrade procedure](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before deploying.

The skill matrix covers 56 skills across six existing tracks.
The Linux Systems Administrator and Linux Application Support Engineer profiles require independent evidence.
Current course and fixed guest assessments reach levels 1 and 2 respectively.

## Practical placements

Phase 2 adds [five practical placements](docs/learning/practical-placements.md) and schema 9.
The exercises cover permissions, service diagnosis, storage pressure, verified restore and query reconciliation.
Each has two fault types, guided practice, independent assessment, saved drafts, delayed retests and a private Markdown handover.
The Bayline Billing assignment covers a staging restore and a client handover.
The server checks synthetic work in memory. A pass supports only the assessed task. Live guest skills require separate evidence.
This change adds no provider, external AI client or runtime dependency.

## Incident Simulator

Phase 3 adds the [mock pilot](docs/incident-simulator/mock-pilot.md) and schema 10.
Three synthetic fault types support investigation, five hints, timed practice, reports, independent checks, retries and a private debrief.
The server checks restoration only. It grants no competency credit. Reports require human review for reasoning and writing quality.
Pause before shutdown to stop the active timer. Keep report text synthetic.

## Lab orchestration

Phase 4 adds the [Proxmox rehearsal](docs/incident-simulator/proxmox-rehearsal.md) and schema 11.
The opt-in adapter models one enrolled QEMU guest. It checks identity, policy, quotas, task results and application state.
The server holds a single reservation through outages, rollback and recovery. The worker can check expiry in the background.
The incident queue shows availability and administrator controls. The ticket shows the lease and recent operations.
The default mock and existing Docker and VirtualBox providers retain their workflows.

Live Proxmox transport, real network enforcement, guest agent deployment and SSH remain outside this build.
Use the [commissioning plan](docs/incident-simulator/lab-isolation.md) before any authorized disposable guest trial.

## Incident assessment

Phase 5 introduces [seven assessment dimensions](docs/incident-simulator/assessment-rubric.md) and schema 12.
Each new incident keeps its scoring policy. Service validation remains independent of the report.
The server verifies structured diagnoses and action references. Free-form technical reasoning still needs human review.
The queue and competency history distinguish independent simulations from live proficiency.

## Incident coaching

Phase 6 adds [local coaching](docs/incident-simulator/local-coaching.md) and schema 13.
All released scorecards include offline practice recommendations. An optional adapter selects a variation, hint style and follow-up exercise.
The web service supports a test adapter and an isolated, pinned Ollama model. Both require explicit opt-in.
Tests use a local HTTP double. Real model quality, latency and resource use remain unverified.

## Career and portfolio

Phase 7 adds six profiles to the original two. The [career guide](docs/learning/career-portfolio.md) describes the measures.
The dashboard shows simulation outcomes, repeated gaps, assessment limits, role interview practice and suggested assignments.
Schema 14 adds private workbooks for 15 fictional clients. Self-reviews cannot grant proficiency.
Completed workbooks and released incident submissions have private Markdown previews. Publication remains manual.

## Release quality

Phase 8 adds offline recovery, privacy, concurrency, performance and browser acceptance checks.
See the [release assessment](docs/qa/career-release.md) for evidence, exclusions and remaining human checks.
The [original roadmap](docs/roadmap/allsafe-ops-career-readiness.md) includes further work outside the simulated release.
Live Proxmox commissioning, real model evaluation and the rest of the incident catalog remain separate.

## Career curriculum review

Phase 9 adds [shared pathways](docs/roadmap/curriculum-review.md) for all 315 course units.
The [unit audit](docs/learning/unit-audit.md) maps tasks, prerequisites and evidence gaps to the current courses.
Schema 14 and the existing graders remain in use. Phase 10 introduced additional practical assessments.

## Career pathway implementation after Phase 9

The offline catalog contains 40 practical placements, 30 synthetic incidents and 15 project workbooks.
Each of the eight role profiles has a model assessment for each target skill.
These results measure performance on the stated tasks. Live Proxmox commissioning remains open.
See [delivery and verification](docs/roadmap/delivery.md) for updated coverage and operational limits.
