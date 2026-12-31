# Acceptance evidence
The previous checkout had no acceptance ledger. Run the opt-in Docker and browser suites from the repository root. VirtualBox tests require an enrolled offline guest on a separate host.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker .venv/bin/python -m unittest discover -s tests -v
```

## Release workflow evidence
The regression suite uses isolated temporary databases and private test accounts. The Docker and browser cases run against the built lab image on Linux. `tests/test_shift_live.py` starts the native web and worker processes separately. It also starts Chromium and an authenticated local HTTP receiver.

| V3 steps | Verified outcome | Evidence |
|---|---|---|
| 1–4 | Native services start, learner signs in, Operations Center appears and a beginner scenario can be selected | LiveShift and deployment smoke check |
| 5–8 | The worker provisions an owned container, verifies the symptom, creates an incident and admits the assigned browser terminal | LiveShift, LiveDocker |
| 9–12 | The browser sends the file-permission repair through the guest PTY. The original broken state fails validation, repaired state passes and an assessment is stored | LiveShift, LiveDocker |
| 13–17 | The analyst opens the generated draft, publishes it and closes the ticket. The run finishes and its unique active reservation is released. The full score is retained | LiveShift, ControlPlane |
| 18–20 | The provider checks cleanup. The test receiver acknowledges ticket creation and closure. All core processes run independently of n8n and AI | LiveShift, LiveCatalog |

The separate Chromium editor tests exercise Markdown and visual editing, recovery, safe rendering, local diagrams and terminal assets. Control-plane tests cover concurrency, quota, recovery, RBAC, CSRF, revisions, search, backlinks, course prerequisites, signing, retries and authenticated backup/restore. Provider failure paths use a test double. The full catalog run uses real Docker and nine distinct disposable scenarios, including one ungraded free shell.

Compose config validation passed. Both image tags built with an approved CA supplied to pip through a temporary BuildKit secret. A Compose smoke run returned a successful HTTP health response. Inside the worker, the provider reported Docker Ready and VirtualBox Not enrolled. Concurrent empty-database startup exposed a migration race. The fix serializes migrations before reading the schema version. A six-thread regression test checks startup against the same new database.

For the complete browser shift, also set ALLSAFE_OPS_SHIFT_TEST=1. Install requirements-test.txt and a Chromium binary on the test host. Set ALLSAFE_OPS_CHROMIUM to select the executable for the editor suite. Live tests allocate temporary records, a local receiver and new UUID-labelled guests. The normal test run skips host-dependent checks.

The dependency review found five low-severity npm entries and advisories against Pillow 12.3.0. The updated lock uses esbuild 0.28.2, KaTeX 0.18.2 and Pillow 13.0.0. Both npm audit and pip-audit reported zero known vulnerabilities for the reviewed locks after the changes. The Python audit checked pinned runtime requirements applicable to this Linux host. Guest OS packages, the Windows-only transport and external services need separate release review.

## Recorded run
The Linux suite discovered **30 tests**. In 77.636 seconds, **29 passed and one was skipped**. The run used `ALLSAFE_OPS_LIVE_CATALOG=docker` and `ALLSAFE_OPS_LIVE_DOCKER=1`. It also used `ALLSAFE_OPS_BROWSER_TESTS=1` and `ALLSAFE_OPS_SHIFT_TEST=1`. The single skip is the VirtualBox catalog test, which requires an enrolled template. Docker catalog acceptance covers nine guest lifecycles within one test method. The end-to-end browser test edits the generated Markdown report. It saves a revision before publication. It then changes the theme through the mobile navigation at 390 pixels.

For the final Compose smoke check, the web service returned application Allsafe Ops and status ok. The worker reported Docker Ready and VirtualBox Not enrolled. The web container had no Docker socket. The test services were stopped after verification. No n8n instance, Telegram bot or Discord webhook was created.

An intermittent browser navigation failure occurred during an earlier run when an article request finished after navigation to Service Desk. The final interface discards stale route results. A fresh full browser shift passed after this change in 14.304 seconds.

## 29 November 2026 continuation

The clean baseline at 45723f4 reproduced the previous result with 29 passes and one VirtualBox skip. The checkout had no VBoxManage executable, VirtualBox driver, KVM device or enrolled VM. The Windows and full-VM gates remain open.

The catalog acceptance command now opens a real terminal on the first guest of the selected provider. It resizes the PTY to 91 columns by 28 rows. It sends a command and waits for the shell output. It checks the unique marker, the guest hostname, and the reported size. The Docker probe passed. Four host-independent VirtualBox metadata tests exercise LF and CRLF output, the exact registration UUID, clone location, extra network adapters and shared folders. These tests use recorded-format inputs and do not boot a virtual machine.

The Chromium navigation regression opens each of the 12 modules as an administrator at 1280 and 320 CSS pixels. It checks screen titles, current-page semantics, and focus after navigation. It tests menu state, Escape, and the skip link. It checks horizontal document overflow and keyboard access to overflowing content. A separate axe-core 4.11.0 review on the 12 narrow-screen module landing pages found keyboard-inaccessible scroll regions on Workboard and Administration. After the fixes, axe-core reported zero violations on those views. The scan used the WCAG 2 A, 2 AA, and 2.1 AA rule sets. Human screen-reader usability and populated detail/edit screens need further review.

The refreshed Compose web service returned a successful /health response, and the worker reported Docker Ready and VirtualBox Not enrolled. The application was stopped after the smoke check. Dependency and image findings are recorded in [Security](SECURITY.md).

**Final Linux run:** 35 discovered, 34 passed, one VirtualBox catalog skip, 110.450 seconds. All nine Docker scenarios and the Chromium incident-to-closure workflow passed on the rebuilt guest. Both the separate live terminal probe and the final suite completed after the Docker stream cleanup fix.

## Previous nine-topic network track

The Docker and Chromium run discovered 40 tests. **39 passed and one skipped** in 121.937 seconds. VirtualBox needs an enrolled template. The nine Docker scenarios and the complete Linux browser shift passed. No guest remained running.

The Ubuntu repository no longer supplied the pinned libc6 and libc-bin version 2.39-0ubuntu8.12. The original lab build failed. A temporary Dockerfile kept the same base digest and installed the available upgrades, 2.39-0ubuntu8.13. The source Dockerfile still used 2.39-0ubuntu8.12 during that run. The earlier scan results do not cover the temporary image.

A separate Chromium regression run on the final app files passed 36 tests in 47.698 seconds. It skipped the four opt-in provider and live shift tests.

- The API tests checked all 45 answer keys, incorrect answers, hints, access controls, account isolation and saved progress.
- The migration test upgraded a version 2 database. It retained a Linux pass, attempt details and a workboard note.
- Chromium opened both cards, the existing Linux roadmap and a Linux scenario. It checked all nine network lessons at 320 and 1280 pixels.
- Chromium tested a locked direct link, a retry from 60% to 80%, saved checklist items, reload and review after the capstone.
- A separate light theme check covered the discovery lesson at 320, 390, 768, 1024, 1152 and 1366 pixels.
- The tests used sample evidence. They did not change or validate live homelab equipment.

The buying note uses TP-Link’s [Gigabit Easy Smart Switch User Guide, REV1.0.3](https://github.com/Code-Hauptwache/PCNA_SoSe_25_Lehmann/blob/5a6e67f27b22560cb2705210b7662a3277d80458/Exercise03/TL-SG108E_V2_UG.pdf). The shared guide lists the TL-SG105E on its cover. Sections 7.3 and 7.4 document 802.1Q VLANs, tagged and untagged ports, and PVIDs. The note gives a budget only.

## Network Administration pathway

The expanded Docker and Chromium suite ran 43 tests in 125.164 seconds. **42 passed.** Only the live VirtualBox catalog test skipped. The run used the previously built temporary Ubuntu lab image with libc6 and libc-bin 2.39-0ubuntu8.13. It covered nine live Docker guest scenarios, checkpoint recovery and a full Linux Service Desk shift. No Docker guests remained running.

The API journey attempted incorrect and correct answers for all 187 questions. It tested each challenge gate. Separate tests checked malformed submissions, normalized input, cross-account isolation, stale retries, duplicate scoring, saved history and re-login. The database tests covered upgrades from schema 2 and schema 3. They verified the original Linux pass and the earlier network answers, score and checklist.

Chromium tested the two home cards, a Linux scenario, the network roadmap and a blocked direct URL. The test kept the next topic locked after four correct answers with one question unattempted. After the fifth answer it confirmed a pass at 80%. Separate tests used an isolated fixture to inspect all 57 pages at 320 and 1280 pixels. They checked diagrams, form widths, the practice ticket, Workboard, KMS draft, search, incident drill and six-zone deployment.

Run the application and tool checks from the repository root. Use the activated Python test environment and Chromium. The standalone JavaScript tests use Node.js 24.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 python -m unittest discover -s tests -v
node --test tests/network-tools.mjs
```

The four JavaScript tests passed. They covered IPv4 prefix boundaries, invalid inputs, route metrics, longest prefix, firewall ordering, default deny, tagged frames and PVIDs. The offline Python example in Topic 52 returned 1 on a mismatch, 0 on success and 2 on missing input.

A subsequent Chromium run passed 39 tests in 54.910 seconds. It skipped four live provider tests. It covered full-screen mode, independent hints and simulated failover. A separate browser check opened Topic 1, saved a KMS draft and rendered the Mermaid diagram in Preview.

The final review found older topic numbers and unused archive assessment data in the optional lab responses. The API now returns only the lab instructions and evidence. The tests check this boundary. Topic 26 includes both the virtual firewall lab and its optional managed switch extension.

The repository Dockerfile now pins libc6 and libc-bin to 2.39-0ubuntu8.13. The build succeeded with the original Ubuntu base digest. The rebuilt guest image ID starts with `0a232cf83ad2`. The November package scan predates this image.

An intermediate run with this image had two browser failures. Topics 2 and 7 tried to read diagram state before initialization. Moving the initialization ahead of the default flow fixed both failures. All three navigation tests passed in 52.863 seconds. The expanded KMS and managed switch test also passed separately in 35.302 seconds.

An additional Chromium check created five private drafts in a temporary database. It covered the Stage 1 incident report and the Stage 2 change record. It also covered the Stage 3 root cause analysis, the Stage 3 change record and a load balancing glossary. All five diagrams rendered in Preview. All five articles retained Draft status.

### Final pathway run

The final suite used the rebuilt Ubuntu guest and the corrected diagrams. **42 passed, 0 failed and 1 skipped** in 135.715 seconds. The skip was the live VirtualBox catalog. The host has no enrolled template. All nine Docker scenarios, Linux browser shift, database upgrades, assessment checks and browser tests passed.

```bash
docker build -t allsafe-ops-lab:1 lab
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
node --test tests/network-tools.mjs
```

## Linux System Administration pathway

Run these commands from the repository root. Install the test requirements and Chromium first. The live tests use disposable Docker guests. Keep real homelab systems outside the tests.

```bash
docker build -t allsafe-ops-lab:1 lab
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
node --test tests/*tools.mjs
.venv/bin/python -m scripts.linux_inventory
git diff --exit-code -- docs/LINUX_INVENTORY.md
```

| Check | Evidence |
|---|---|
| SQLite upgrades | The tests preserved earlier guest lab results, archived networking results and schema 4 progress, time and practice notes. |
| Linux content | The tests traversed all 57 units in order. They checked all 194 questions with incorrect and correct answers. |
| Grading | The tests checked order, explicit variants, case-sensitive flags, octal input, hints, retries, duplicate submissions and first scores. |
| Access | Locked URLs and API requests failed. A reference opened without credit. The combined project required both pathways. |
| Chromium | The tests checked both home cards, mobile and desktop layouts, SVG diagrams, direct assessment, review, reload and terminal reset. |
| Records | The tests checked Service Desk links, private KMS drafts, Mermaid rendering, bookmarks, search and separate accounts. |
| Tools | Tests checked terminal isolation, dependencies, cron previews, allocation, all 4,096 permission patterns, Bash limits and configuration fragments. |
| Existing operations | The Docker catalog, live analyst shift, backup recovery, editor, authorization and notification tests passed. |

The first full run passed 50 tests in 173.099 seconds. The live VirtualBox test skipped because this host lacks an enrolled template. All nine JavaScript tests passed.

### Selected practical checks

- Ubuntu 24.04.5 ran in a disposable Docker container with networking disabled. Hard links, symbolic links and a checksum-based archive restore passed.
- Bash parsed both scripts from Topics 34 and 53. Topic 34 rejected invalid input with status 2. The Topic 53 test kept blue on failure and selected green on success.
- Python 3.12 produced structured inventory results for healthy and unhealthy fixtures. The Topic 49 script rejected malformed numeric input with status 2.

These checks cover the listed cases. Live boot, RHEL-family services, Proxmox, paid clouds and household devices remain outside this test run.

### Final Linux regression run

The final run passed 50 tests in 148.600 seconds. No tests failed. Only the live VirtualBox catalog skipped. All nine JavaScript tests passed again. The regression checks now cover the progress indicator immediately after passing. They also check that stopping PostgreSQL causes a failed database check and HTTP 502 in both advanced challenges. The inventory matched all 194 distinct Linux question prompts.

## SQL and Database Support

Use Python 3.12, Node.js 24, the test requirements, Chromium and Docker. Install npm dependencies with `npm ci` before running the PostgreSQL checks. Build the guest image as described in [Deployment](DEPLOYMENT.md).

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
node --test tests/*tools.mjs
bash scripts/test_adops_lab.sh
```

### Recorded checks

The final regression run discovered 57 tests. In 266.105 seconds, 56 passed and one was skipped. The live VirtualBox catalog requires an enrolled template. All nine Docker scenarios and the complete browser shift passed. The additional mobile tool test passed separately in 8.385 seconds. Future discovery runs include this test.

- The API journey starts with a schema 5 account. It preserves Linux and network completions through two migration runs. It checks access to locked units and read-only references. It verifies private practice records across accounts.
- The progression test attempts every question incorrectly and then correctly. It checks retries, first scores, duplicate submissions, completion methods, KMS drafts and review after another sign-in. The first challenge also checks the eight-of-ten pass boundary. All 57 units passed.
- Chromium checked the 11 sections in each of 57 units at widths of 320 and 1,280 pixels. It checked direct assessment, feedback, hints, retries, saved answers, ticket escalation, a Workboard task and an incident draft. The layout test preloads earlier completions. The API test earns them through submissions.
- The mobile interaction test covers relationship navigation, JOINs, lock waits, plan comparison, related lessons, architecture, monitoring, alerts and recorded terminal commands.
- The playground test runs a disposable UPDATE in the worker. It checks saved edits after navigation, CSV export and reset. The independent interview journey covers all seven sessions, alternate SQL, a failed query, bookmarks and interview review.
- All 13 Node tests passed. The SQL tests check 38 reference queries on full and mobile seeds. Each check uses two data variants. Tests cover ordering, duplicate rows, NULL, timestamps, numeric precision, GROUP BY, write isolation, edit limits and transaction visibility.
- The archive test ran against PostgreSQL 17.12. Import, sample queries, 38 solutions and reset passed. Reset refused the wrong database. The CSV audit checked all 17 column lists and counted 13,502 rows. The PGlite build ran all 57 worked examples.
- Reference checks used PostgreSQL error definitions and pg_isready documentation, MySQL 8.4 messages, OpenJDK and Linux error definitions. Oracle's Python driver materials confirm ORA-12514. The Oracle Error Help pages were inaccessible from this environment. ORA-12541 still needs a direct source check. No live MySQL or Oracle database was used.

See the [SQL checklist](SQL_IMPLEMENTATION.md) for scope and limitations.

## Homelab Engineering and workspace

Run the full checks with a disposable data directory and the approved Docker lab image. The tests create temporary accounts.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
node --test tests/*tools.mjs
```

| Check | Observed result |
|---|---|
| Inventory | Nine modules, 18 topics, three required challenges and 69 graded questions. Each existing pathway has six optional exercises. |
| Progression | The API accepted all 69 answer keys. It rejected locked requests. One missed answer and its retry yielded 70 checks. Duplicate correct submissions added no checks. |
| Persistence | Each first pass created a KMS draft. Earlier Linux, network and SQL progress stayed unchanged. A second learner had separate activity and progress. |
| Browser | Search opened a ticket by ID. Changing theme, sidebar width and panel visibility survived a reload. Direct assessment, ticket updates, Workboard, saved notes, streaks and runbook search passed. |
| Recovery drills | Each initial configuration failed a check. Each corrected configuration passed. Reset cleared the results. |
| Layout | All 21 Homelab Engineering units fit at 320 pixels. Seven pages also passed checks at 320, 390, 768, 820, 1024, 1280 and 1440 pixels. These pages covered Operations Center, all four overviews, the homelab roadmap and the first homelab lesson. |

An intermediate run found horizontal overflow on Network Topic 2 at 320 pixels. The shared diagram wrapping rule was restored. The separate network test passed. The focused homelab and navigation run passed all nine tests in 226.378 seconds.

The simulations use synthetic data. These checks do not verify physical hardware, live Proxmox guests or household services. Some official documentation sites blocked automated access. The review used available upstream manuals and source repositories. Check version-specific procedures before applying a change.

The final Python run completed 62 tests in 455.337 seconds. It passed 61 and skipped the live VirtualBox catalog. That test needs an enrolled template. All nine Docker scenarios, the live shift and the SQL interview browser test passed. All 13 JavaScript tests passed.

Ruff passed for the new Python files and the updated pathway engine. The API module retained its 21 existing lint findings. Comparing rule codes and messages with the previous commit found no new findings.

## Proxmox VE Administration

The regression suite and the new Proxmox suite ran separately. The following commands reproduce the checks in a checkout with the new tests. The first command now includes the Proxmox tests.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
ALLSAFE_OPS_BROWSER_TESTS=1 .venv/bin/python -m unittest discover -s tests -p test_proxmox.py -v
node --test tests/*tools.mjs
```

| Check | Observed result |
| --- | --- |
| Existing regression suite | 61 passed in 223.126 seconds. One live VirtualBox test skipped because no enrolled template was available. The Docker catalog and browser shift passed. |
| Proxmox suite | All three passed in 22.546 seconds. Tests checked all 186 answer keys, incorrect responses, accepted variants and 57 progression gates. |
| JavaScript tools | All 13 passed. |
| Authentication and storage | A new account started with only Topic 1 available. Earlier progress in all four other tracks stayed unchanged. The test signed in again and found all 57 passes and draft runbooks. |
| Assessment and review | Direct access to locked lessons and answer submission returned HTTP 403. Six correct challenge answers failed. Seven passed after all eight attempts. Repeating a correct answer added no retry. |
| Chromium | All 57 units fit at 320 pixels. Checks included direct assessment, hints, retries, ticket notes, Workboard, KMS and a page reload. The three drills showed failure, recovery and reset. |
| Layout probe | The dashboard, overview, roadmap and first lesson fit at 320, 390, 768, 1024, 1250, 1280, 1440 and 1600 pixels. |
| References | All course guide anchors matched the Proxmox documentation source. The official download page returned HTTP 403. |

These checks used synthetic Proxmox records. They do not establish hardware compatibility or verify a real upgrade. The live Docker checks used disposable Linux guests.

## Homelab Inventory and Night Shift

Run the following commands from the repository root. The full suite includes the workspace tests. The second command repeats only those tests.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
ALLSAFE_OPS_BROWSER_TESTS=1 .venv/bin/python -m unittest discover -s tests -p test_workspace.py -v
node --test tests/*tools.mjs
```

| Check | Observed result |
| --- | --- |
| Full Python suite | 68 passed in 268.105 seconds. One live VirtualBox catalog test skipped because no template was enrolled. All nine Docker scenarios and the live browser shift passed. |
| Workspace suite | All five passed in 21.109 seconds. Four overlapped with the full run. The new encrypted restore test brought the total to 69 distinct passes. |
| Account isolation | An upgrade from schema 6 retained Linux study time. A second account saw no assets or case history. The API rejected stale writes and an inventory save without a CSRF token. |
| Inventory | Chromium loaded 12 example assets, added and edited a VLAN, reloaded, deleted the asset and imported CSV. A JSON export restored the saved records. The API rejected missing IDs, cycles and invalid fields. |
| Outage and recovery | A host failure affected ten dependents. A physical link alone left the router available. The simulation blocked an early Immich check. Recovery succeeded in dependency order. The private runbook excluded the bridge address. |
| Night Shift | Two rounds covered both routes in all five cases. The API blocked premature and duplicate handovers. The tests passed the linked assessments through the real grader. Ten draft handovers left the guest quota and runs unchanged. |
| Recovery | The restored database required a fresh sign-in. Inventory, Linux study time and the active decision survived. The learner could finish the decision after signing in. |
| Browser | Chromium tested an incorrect recommendation, retry, reload, lesson bookmark, focus mode, assessment, evidence review, handover, badge and case advance. It also checked the skill map, ticket search and story visibility. |
| Reflow | A separate probe checked ten pages at 320, 390, 768, 1024, 1250, 1280, 1440 and 1600 pixels. It found no unexpected horizontal overflow. It checked the five first lessons, dashboard, current case, sample map, skill map and Service Desk. |
| JavaScript | All 13 tool tests passed. The changed JavaScript modules passed syntax checks. |
| Python | Ruff passed for the new inventory, Night Shift and workspace test modules. The API module retained its 21 existing findings. No new rule or message appeared. |

The first mobile interaction run found a second menu inside the collapsed Linux menu. The fix gives the lesson toolbar a single navigation element. The browser test waits for the correct lesson heading before checking each menu.

These tests used synthetic records. They did not access a real homelab. Browser width checks do not establish screen-reader compatibility.

## Artificial Intelligence and workspace spacing

Run from the repository root with the test dependencies, Chromium and the disposable Docker image.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
node --test tests/*tools.mjs
```

The full Linux run discovered 74 tests. **73 passed and one skipped** in 317.254 seconds. The VirtualBox catalog needs an enrolled offline template. The nine Docker scenarios and the live browser shift passed. An earlier run timed out after connecting to the terminal. The assignment now disables new connections during a status change. A closing socket clears only its own panel.

The final JavaScript run passed **17 of 17** tests. The four AI and spacing tests passed again after the retrieval and article search changes. Use `ALLSAFE_OPS_BROWSER_TESTS=1 .venv/bin/python -m unittest discover -s tests -p test_ai.py -v` to repeat those checks.

| Check | Evidence |
| --- | --- |
| Spacing | Chromium checked the last filter and first lab card at 320 and 1366 pixels. It also checked the roadmap, Settings, article library and lesson notes. The filter still changes the results. |
| Layout | An additional check inspected 37 routes at 360 and 1366 pixels. It found no touching pairs among the selected form and panel elements. All 66 AI units fit at 320 pixels. |
| Curriculum | The tests check all 228 prompts, accepted keys and incorrect responses. They run the reviewed Python exports and compare the results with the examples and numeric predictions. |
| Progress | The API test finishes the infrastructure branch first. It checks locked reads and writes, retries, hints, 7/8 project passes, 66 drafts and progress after sign-in. The previous five pathway records stay unchanged. |
| Interactive labs | The browser checked downloads, predictions, chart reset, classifier training, failed release checks, simulated rollback and retrieval with expired evidence. JavaScript tests cover recall, cost, latency, permission filtering and missing sources. |
| Integration | A separate Chromium run resumed Topic 51 from the dashboard and Skill map. It checked the Service Desk filter, ticket notes, Workboard task and editable Knowledge Base draft. |

These checks used disposable data. They did not deploy a cloud runtime, use a physical GPU or change a learner VM.

## Career readiness pilot

These checks used temporary SQLite databases, synthetic learners and local Chromium.
All live provider and shift flags were disabled. No Proxmox API or external model was used.

| Area | Evidence |
|---|---|
| SQL grading | The Node suite passed all 17 tests in UTC, Asia/Manila and America/New_York. The generated files matched byte for byte. The SQL API journey passed in all three zones. |
| Migration | [Upgrade tests](../tests/test_progress_upgrade.py) cover versions 0–13, repeat startup, interrupted DDL and encrypted version 7 restore. The two-account fixture preserved all selected rows. |
| Recovery | [Evidence tests](../tests/test_readiness.py) restore a backup of the evidence ledger, verify session invalidation and compare the profile and history after sign-in. |
| Privacy and scoring | An administrator could not read another account's history through these routes. Injected providers earned no level. A synthetic pass across all 315 units earned no independent credit. |
| Navigation | [Chromium tests](../tests/test_navigation_browser.py) check both roles, the matrix, filtering, history retry, keyboard navigation and the offline lesson suggestion. Widths include 320, 360, 768 and 1280 pixels. |

The [pilot guide](learning/readiness-pilot.md) gives the reproduction commands and assessment limits.
Live guest verification and human accessibility review remain open.

## Practical placements

Use the [pilot test commands](learning/readiness-pilot.md#release-checks) with live provider tests disabled.
These checks use temporary data and synthetic accounts.

| Area | Evidence |
|---|---|
| Grading | [Placement tests](../tests/test_placements.py) exercise two fault types for each of five tasks across 20 seeds each. They check equivalent solutions, unsafe intermediate changes, failed diagnosis and a second SQL dataset. |
| Timing | A task opened early cannot earn level 4 by waiting. A failed independent attempt suspends credit. A fresh pass and delayed retest restore it. |
| Ownership | Tests cover simultaneous starts, stale edits, CSRF, administrator isolation, hint limits, surrendered attempts, pagination and sanitized Markdown. |
| Upgrade | [Migration tests](../tests/test_progress_upgrade.py) compare existing schema 8 observations before and after two startups. Encrypted backup and restore preserve an active draft and a closed result. |
| Browser | [Chromium](../tests/test_navigation_browser.py) saves and reloads a query, previews it, submits it and checks the role view. It then starts a guided variant and surrenders. Reflow checks cover 320, 360 and 1280 pixels. |

These checks do not validate a running service, a live database or a physical storage device.

## Incident Simulator

The [mock tests](../tests/test_incidents.py) use synthetic accounts and temporary databases.

- Verify the healthy baseline, plan approval and specific symptoms before ticket creation. Simulate failed gates.
- Test 50 generated instances of each fault type. Check alternate repairs and monitoring suppression.
- Reject guest provider names, unlisted operations, foreign IDs, stale edits and forged verdicts.
- Check simultaneous starts, repeated requests, emergency stop, quotas, expiry, hint counts and cancellation.
- Freeze each report. Check incorrect claims, partial recovery, runtime-only repairs and a corrected retry.
- Keep an inconclusive submission locked until reassessment. Reject an unsafe change even after reversal.
- Restore a paused incident from an encrypted backup. Confirm sign-in, draft, hints and timeline.
- [Upgrade](../tests/test_progress_upgrade.py) a populated schema 9 database twice. Compare the earlier placement draft and hint.
- [Chromium](../tests/test_navigation_browser.py) opens a ticket, attaches evidence, reloads a draft and pauses the clock.
  It resumes work, changes a setting, submits a report and opens the history. Widths include 320, 360 and 1280 pixels.

These tests do not exercise a hypervisor or a live provider.

## Proxmox rehearsal

[Contract tests](../tests/test_lab_rehearsal.py) use a local API double and temporary SQLite databases.

- Check disabled mode, unsupported inputs, capacity limits, token scope, identity mismatch and network policy drift.
- Race two accounts for one slot. Reject a stale lease generation and a learner request for administrator controls.
- Withhold a ticket on a stale agent response, timeout or mismatched task. Reverse a change after a failed post-check.
- Verify draft retention, paused time, reconnection, expired offline reservations, emergency stop and interrupted cleanup.
- Restore an encrypted backup. Require recovery on the copy. Check that the original lease remains active.
- Upgrade a populated schema 10 twice. Check the original incident, draft, submitted report and private model.
- Use [Chromium](../tests/test_navigation_browser.py) to rehearse an outage and resume work at narrow and desktop widths.

The live [commissioning tests](incident-simulator/lab-isolation.md#failure-policy-and-commissioning-tests) remain separate.

## Incident assessment

The [assessment tests](../tests/test_incident_assessment.py) verify all three synthetic fault types.
They check alternate repairs, unsupported claims, late observations, timing boundaries, unsafe changes and assistance.
They cover policy validation, immutable results, cross-account privacy, backup restore and recovery after a failed cleanup.
[Upgrade tests](../tests/test_progress_upgrade.py) preserve an active schema 11 rehearsal and its original restoration checks.
[Browser tests](../tests/test_navigation_browser.py) exercise linked evidence, a saved test plan, score details and skill history.

## Incident coaching

[Contract tests](../tests/test_incident_coaching.py) use synthetic evidence, a test adapter and a loopback HTTP double.
They check model identity, rejected choices, privacy, replay, limits, concurrent requests, interruption and emergency stop.
The encrypted restore test checks saved practice decisions and usage with inference disabled and enabled again.
The browser test selects a variation, requests help and checks private feedback after review.
[Migration tests](../tests/test_progress_upgrade.py) cover repeat startup from schema 12.
No external inference or guest is required. Real Ollama performance needs separate testing on an isolated training machine.

## Career and portfolio release

See [Phase 8 acceptance evidence](qa/career-release.md) for reproduction commands, measurements and human review.
The [project tests](../tests/test_career.py) cover all client briefs, scoring boundaries, cross-account access and private previews.
The [release drills](../tests/test_release.py) cover transaction failure, session recovery and concurrent dashboard reads.
