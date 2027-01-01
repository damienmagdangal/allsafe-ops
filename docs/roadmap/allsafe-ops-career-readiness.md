# Allsafe Ops career readiness assessment

> **Implementation updates** — See the [Phase 1 readiness pilot](../learning/readiness-pilot.md), [Phase 2 placements](../learning/practical-placements.md), [Phase 3 mock incidents](../incident-simulator/mock-pilot.md) and the [Phase 4 Proxmox rehearsal](../incident-simulator/proxmox-rehearsal.md).
> [Phase 5](../incident-simulator/assessment-rubric.md) adds incident scoring for simulations. Live commissioning remains separate.
> [Phase 6](../incident-simulator/local-coaching.md) adds private report feedback and optional local inference.
> [Phase 7](../learning/career-portfolio.md) adds eight role views, interview practice and private workbooks.
> [Phase 8](../qa/career-release.md) covers offline release testing and remaining checks.
> [Phase 9](curriculum-review.md) adds shared pathways, individual unit decisions and the proposed Phases 10–20.
> The audit below describes the original repository.

**Phase 0 · 30 December 2026 UTC · work at a504d1659ea3a8098c0315025f36387e1d8656d2**

## Executive decision

**Build the evidence model first.** Allsafe Ops already teaches Linux operations and runs assessed guest labs.
Its strongest next step is to show which skills a learner can repeat independently, safely and under changed conditions.
Start with Linux and application support. Make hosting and freelance delivery the first extensions.

The existing tracks contain 315 units and 1,070 questions. Only 352 are single-choice or multiple-select.
The more important limitation is that a fixed answer can complete a practical challenge without a repaired system.
The separate guest engine provides stronger evidence. It has 18 exercises, four incident scenarios and 40 state checks.
It can supply part of the evidence needed for a competency profile.

**Fix a grading defect before relying on placement.** Five SQL tasks rejected the supplied reference results under UTC.
They passed in Asia/Manila. This can block a correct learner at SQL topic 10. Preserve current grades during correction.

**Keep live infrastructure out of the first release.** The existing Proxmox pathway teaches administration through recordings and simulations.
The application has Docker and VirtualBox adapters. An isolated Proxmox provider requires separate identity, admission, network and recovery proof.
Start the new simulator with a deterministic mock. Keep paid inference optional.

This change set contains assessment documents only. No application code, schema, data, configuration or guest changed.
All proposed routes, tables, weights, scenarios, limits and estimates below need review.

## Reading guide

| Review question | Document |
|---|---|
| Which modules, challenges and exercises exist? | [Complete module inventory and individual recommendations](../learning/module-inventory.md) |
| What do job requirements and published technical sources support? | [Market evidence and gap matrix](../learning/job-market-gap-analysis.md) |
| How should 7–10 study hours per week be used? | [15 pathways, twelve-week pilot and 15 project briefs](../learning/pathway-catalog.md) |
| How do placement, prerequisites, history and role scores work? | [Competency framework and Phase 1 data design](../learning/competency-framework.md) |
| How do tickets, API contracts, storage, workers and optional AI fit? | [Incident simulator architecture](../architecture/incident-simulator.md) |
| What would a safe case contain? | [Scenario contract, 30 design cases and example ticket](../incident-simulator/scenario-specification.md) |
| How is a repair assessed? | [Validation, assistance, reports and scoring](../incident-simulator/assessment-rubric.md) |
| What is needed before a live guest? | [Proxmox isolation, access and hardware plan](../incident-simulator/lab-isolation.md) |

## Audit scope and evidence quality

The supplied working directory initially had no commits. The configured origin reported work as its default branch.
I fetched that branch and populated the empty checkout by fast-forward. The reviewed tree has 201 tracked files.
I inventoried the tree and inspected the first-party Python, browser modules, lessons, manifests, SQL migrations, documentation,
deployment files, helper scripts, tests and downloadable lab contents. I loaded all six course registries and counted every unit and question.
I treated generated bundles, WebAssembly, package locks and license records as distribution artifacts.
This review covers how the app builds and uses those artifacts. It does not audit third-party library internals or certify every lesson command.

[Repository instructions](../../AGENTS.md), [implementation status](../../IMPLEMENTATION_STATUS.md),
[decisions](../DECISIONS.md), [architecture](../ARCHITECTURE.md), [security](../SECURITY.md),
[upstream assessment](../UPSTREAM_EVALUATION.md) and [acceptance evidence](../ACCEPTANCE_TESTS.md) informed the review.
Source behavior takes precedence over old milestone summaries.
Tests ran on an isolated archive of the commit with fresh synthetic databases. No user database was available or required.
No production service, live Docker engine, VirtualBox guest, Proxmox endpoint or external AI provider was used.

The user supplied a targeted 50-listing Upwork summary. Its underlying HTML was absent.
Selected archived public hiring posts add examples, including worldwide work. The review could not confirm current Philippine job-board vacancies.
Automatic approval review rejected a broad network change. Publisher exam pages remain unverified.
The market document separates observed requirements, eligibility limits, first-party technical references and recommendations.
No certification equivalence or employment probability is claimed.

## Current architecture and features

~~~mermaid
flowchart LR
  Browser[Browser hash routes and ES modules] -->|Cookie and CSRF| Web[FastAPI and Uvicorn]
  Browser --> Local[Browser simulations and PGlite]
  Web --> DB[(SQLite WAL)]
  Web -->|One-use terminal grant| Worker[One serialized worker]
  Worker --> DB
  Worker --> Docker[Networkless Docker guest]
  Worker --> VBox[VirtualBox training clone]
  Worker -->|Optional event| Endpoint[Approved receiver]
~~~

| Area | Implementation evidence and behavior | Recommendation |
|---|---|---|
| Runtime | [CLI](../../allsafe_ops/__main__.py), [Python pins](../../requirements.txt), [FastAPI routes](../../allsafe_ops/api.py). Python 3.12, local users, Uvicorn and separately launched worker. | Keep the modular application. Add routers and Python services for evidence and incidents. |
| Browser | [Shell](../../allsafe_ops/static/shell.html), [app.js](../../allsafe_ops/static/app.js), [workspace.js](../../allsafe_ops/static/workspace.js) and [theme](../../allsafe_ops/static/theme.css). Dark and light themes, hash navigation, search, configurable panels, bookmarks, focus mode and responsive pages. | Extend Operations Center, Service Desk and Skill map. Put incident history and active work under the same desk. Keep deep links and keyboard access. |
| Assets | [Package pins](../../package.json), [asset builder](../../scripts/assets.mjs) and [editor source](../../web/editor-entry.js). Vendored xterm, Milkdown, Mermaid and PGlite allow local operation. | Preserve generated assets and notices. Avoid a frontend rewrite or a build-time dependency for ordinary learners. |
| Authentication | [security.py](../../allsafe_ops/security.py), [db.py](../../allsafe_ops/db.py) and [core schema](../../allsafe_ops/migrations/001_core.sql). Salted scrypt, hashed session lookup, eight-hour HttpOnly SameSite Strict cookie, CSRF, origin checks and login throttling. HTTPS flag controls Secure. | Keep account-level isolation. Administrator and learner are explicit checks. Simulated L2 is not blanket permission to read other learners' work. Test TLS and proxy origin before remote use. |
| Storage | [Seven migrations](../../allsafe_ops/migrations/), WAL, foreign keys, FTS5 and BEGIN IMMEDIATE. UTC timestamps and Manila quota dates. Version checks protect unknown databases. | Use additive, versioned evidence records and short transactions. Keep SQLite on a local filesystem. |
| Learning | [Shared Pathway](../../allsafe_ops/network.py), [study controls](../../allsafe_ops/static/study.js), [practice records](../../allsafe_ops/static/network-records.js). Server prerequisites, hints, timing, direct routes, answers, retries, checklists and practice tickets. | Preserve old passes. Add independent placement and reassessment alongside them. |
| Linux and Network | [Linux lesson loader](../../allsafe_ops/linux/__init__.py), [19 domain mappings](../../allsafe_ops/linux/records.py), [sandbox](../../allsafe_ops/linux/sandbox.py), [network units](../../allsafe_ops/pathway/__init__.py) and [practice tools](../../allsafe_ops/static/practice.js). Simulated files, cron, Bash, packet, subnet, VLAN, route and firewall tools. | Keep simulations for guided practice. Require trusted outcomes for operational evidence. |
| SQL and AdOps | [Course](../../allsafe_ops/sql/course.py), [study storage](../../allsafe_ops/sql/__init__.py), [browser worker](../../allsafe_ops/static/adops/worker.js), [interview](../../allsafe_ops/static/adops/interview.js). Browser PostgreSQL with two data variants, recorded vendor evidence, 20 support cases, 150 interview prompts and a six-hour course. | Fix time handling. Treat browser proof and self-ratings as practice. Use the [disposable PostgreSQL lab](../../lab/adops/README.md) for future restore validation. |
| Homelab and Proxmox | [Homelab](../../allsafe_ops/homelab.py), [Proxmox](../../allsafe_ops/proxmox.py) and [inventory](../../allsafe_ops/inventory.py). Manual or imported dependency graph, simulations, rehearsal and private drafts. No live provider is selected from inventory. | Keep family infrastructure outside the lab. Reuse the concepts and mock metadata. |
| Night Shift and Skill map | [Cases](../../allsafe_ops/night_shift.py), [skill map](../../allsafe_ops/static/night-shift.js) and [learning design](../LEARNING_DESIGN.md). Five linked cases, branching decisions, simulated time, badges, lesson gates and saved handovers. | Keep this option. Link missed checks to specific skills. Passing a linked lesson does not prove incident recovery. |
| AI and mentor | [AI graph](../../allsafe_ops/ai.py), [experiments](../../allsafe_ops/ai_experiments.py), [training](../../allsafe_ops/static/ai-training.js), [retrieval](../../allsafe_ops/static/ai-retrieval.js) and [mentor actions](../../allsafe_ops/operations.py). CPU examples, notebook downloads and deterministic hints. | Retain the optional course. Separate model teaching from any future inference adapter. |
| Operations | [Reservation and lifecycle](../../allsafe_ops/operations.py), [worker](../../allsafe_ops/worker.py), [providers](../../allsafe_ops/providers.py). Prerequisites, quotas, scheduling, health, checkpoints, preparation, symptom checks, validation, emergency stop, escalation, reset and restart recovery. | Reuse controls. Add explicit state guards, request replay protection, per-guest leases, offline resume and independent observation. |
| Terminal | [WebSocket route](../../allsafe_ops/api.py#L298), [worker grant](../../allsafe_ops/worker.py#L58) and [browser client](../../allsafe_ops/static/app.js#L635). Owner and Origin checks, eight-second single-use grant, continuous monitoring, idle timeout and streamed output. | Retain existing terminal. For new VM access, use a guest-bound SSH gateway first. Recording stays off by default. |
| Documentation and portfolio | [KMS](../../allsafe_ops/knowledge.py), [portfolio endpoint](../../allsafe_ops/api.py#L588), [Workboard](../../allsafe_ops/static/app.js#L925). Drafts, version checks, revisions, search, attachments, publication, Markdown download, task dependencies and assessment JSON. | Existing export returns article text. Add reviewed redaction and new project acceptance evidence before portfolio use. |
| Deployment and notifications | [Compose](../../compose.yaml), [app image](../../Dockerfile), [guest image](../../lab/Dockerfile), [deployment](../DEPLOYMENT.md) and [event sender](../../allsafe_ops/events.py). Web binds through host loopback. Only the worker mounts the Docker socket. Optional pinned webhook, token rotation, HMAC, retries and a manual [n8n course](../N8N_INTEGRATION.md). | Keep delivery external and optional. Keep secrets outside source. Review dependency pins, privileged worker placement and image scans before live release. |

### Learning inventory totals

| Track | Teaching modules | Topics | Challenges or projects | Questions | Choice plus multi | Listed time |
|---|---:|---:|---:|---:|---:|---:|
| Linux | 9 | 54 | 3 | 194 | 40 | 78 h |
| Network | 9 | 54 | 3 | 187 | 45 | 73 h 20 min |
| SQL | 9 | 54 | 3 | 206 | 63 | 45 h 55 min |
| Homelab | 9 | 18 | 3 | 69 | 24 | 18 h 45 min |
| Proxmox | 9 | 54 | 3 | 186 | 58 | 58 h 30 min |
| AI | 12 | 60 | 6 | 228 | 122 | 47 h 35 min |
| **Total** | **57** | **294** | **21** | **1,070** | **352** | **322 h 5 min** |

I grouped non-challenge units by their module field within each track. Challenges and projects count once in the separate column.
The [module audit](../learning/module-inventory.md) classifies the 78 modules and gates.
It recommends 14 Retain, 27 Improve, 23 Expand, 9 Consolidate and 5 Reorganize.
There is insufficient evidence to replace or deprecate an active module.
The 276 nonempty practice ticket fields represent opportunities, not completed incidents.
The old nine Network topics, guest roadmap, AdOps cases, interview study, n8n guide and Night Shift sit outside the totals.

### What scores currently mean

- [Pathway.grade](../../allsafe_ops/network.py#L360) accepts server-checked values or SQL evidence.
  Correct answers persist. Every question must be attempted. At least 80% must be correct.
  For 287 short units that means all answers correct, even across many retries.
  Checklists, independent tasks and practice ticket closure do not grant this credit.
- Only 47 questions use the SQL result contract. 316 use choice, 36 multi and 671 other fixed responses.
  AI uses 122 single-choice items out of 228. The more general risk is repeated recognition of static evidence.
  A challenge name, automatic draft or a correct command string alone gives no proof of operational independence.
- [Guest scoring](../../allsafe_ops/operations.py#L300) averages passed checks. A time overrun can zero the result.
  The clock starts at run creation. A 100 earns scenario completion and resolves the ticket.
  Closing a ticket also requires notes, summary, evidence and a published linked report.
  The [generated root cause section](../../allsafe_ops/knowledge.py#L130) awaits analyst input. There is no separate causal grade in that formula.
- Of 18 guest exercises, nine Docker entries define 17 state checks. Nine VirtualBox entries define 23.
  The modes are five changes, four incidents, three guided, three requests, two practical assessments and one ungraded shell.
  Scheduled selection rotates through eligible scenarios. Hints are fixed, generally two or three, and disabled for practical assessment.
  [Catalog verification](../../allsafe_ops/catalog/verify.py) tests the private stages. The repository records historical Docker acceptance.
  Full VirtualBox acceptance remains open. Several VM exercises depend on earlier Docker completions.
- The [overview](../../allsafe_ops/api.py#L135) reads all six tracks, runs, attempts and catalog entries.
  A fresh synthetic learner produced 266,418 bytes of compact UTF-8 JSON before compression in this audit.
  That is a size observation only. No latency benchmark was run. Avoid adding the full competency history to each refresh.

## Reproduced technical findings

### P0 · SQL proof changes with the runtime time zone

[The training schema](../../allsafe_ops/static/adops/schema.sql) uses timestamp columns without a time zone.
[The query engine](../../allsafe_ops/static/adops/engine.js#L11) serializes JavaScript Date values with toISOString.
[Proof generation](../../scripts/sql_examples.mjs) and [the grader](../../allsafe_ops/network.py#L360) depend on exact normalized results.
A successful client comparison can still fail the server's stored digest comparison.

I ran the 38 supplied queries against both baseline and alternate schemas at both seed sizes.
In UTC, tasks **4, 17, 21, 31 and 34** mismatched their stored targets on both sizes. In Asia/Manila all 38 matched.
For task 4, the first selected time serialized as 11:40Z in UTC and 03:40Z in Manila on 20 May 2026.
The same issue affects six assessment slots because task 21 is reused.

| Task | SQL unit | Effect |
|---|---|---|
| 4 | 10 | Ordered application log timestamps. The full API journey failed on question 3 with 66%. |
| 17 | 17 | Hourly grouping |
| 21 | 21 and 51 | Last successful job end time |
| 31 | 35 | First saturated sample |
| 34 | 40 | Indexed transaction time range |

**Recommended correction after approval.** Define how the training dataset treats wall-clock timestamps and instants.
Use one canonical representation for each type in generation, browser and API tests.
Regenerate versioned targets only after reviewing both datasets. Preserve existing passes and stored attempts.
Offer a fresh retry for affected failures. Never credit a failed attempt automatically.
Test UTC, Asia/Manila and a daylight-saving zone. Compare a known timestamp to its intended business meaning.
Changing only the process time zone would hide the portability defect.

### P0 · Progress and privacy boundaries

[The shared grader](../../allsafe_ops/network.py#L383) retains correct answers. A replay of that unit cannot establish a fresh independent retest.
[The SQL drill bank](../../allsafe_ops/static/adops/tasks.js) ships reference queries to the browser.
This is suitable for practice. A high-level claim needs independent outcome evidence.
[Overview](../../allsafe_ops/api.py#L135) includes handler IDs, objectives, instructions and initial state.
[Run detail](../../allsafe_ops/api.py#L236) returns scenario metadata and an audit timeline.
The private scripts are outside static routes. Nevertheless, the guided contract can identify the intended fault.
Use separate projections for blind cases. Never place secret keys or causes in static assets, report titles, logs or exports.

### P1 · Operational and curriculum limits

- [The scheduler](../../allsafe_ops/operations.py#L395) uses provider health and selection by ticket count.
  [Restart recovery](../../allsafe_ops/operations.py#L383) holds interrupted operations. It does not calculate active learning time through a homelab outage.
- [Core SQL](../../allsafe_ops/migrations/001_core.sql) permits a single operational run and one separate free session.
  A global unique open ticket and four tickets per Manila day constrain scaling. Preserve these limits until a quota decision.
- [db.py](../../allsafe_ops/db.py#L51) rejects versions beyond 7. A new migration without a coordinated reader update would break restart.
  [Compose](../../compose.yaml) gives its worker privileged engine access. Separate it from any engine hosting family workloads.
- [Linux Topic 19](../../allsafe_ops/linux/04.lesson#L16) needs a clearer distinction between a partition ID and filesystem UUID.
  [Topic 34](../../allsafe_ops/linux/06.lesson#L64) provides a useful example of masked failures. Turn that warning into a test.
  Version-specific Proxmox examples and [distribution pins](../../lab/Dockerfile) need periodic review.
  [The security scan](../SECURITY.md) predates a guest rebuild. It does not establish current patch exposure.
- A full browser overview should stay small. Paginate history, load role views on demand and measure lock wait under concurrent study.
  [db.transaction](../../allsafe_ops/db.py) takes an immediate write reservation even for many reads. Measure before redesigning persistence.

## Recommended delivery sequence

These are rough **engineering person-days** for one developer familiar with this application.
They include focused tests and review per phase. They exclude hardware acquisition, external approvals and waiting for live access.
They estimate bounded releases. A full course rewrite, all production-grade scenario handlers and continuing content maintenance need separate sizing.

| Phase | Priority and scope | Estimate | Acceptance gate |
|---|---|---:|---|
| 1A | P0. Reproduce and correct SQL timestamps. Capture legacy migration, progress and privacy fixtures. | 2–4 | Reference queries pass in three time zones. No saved credit or IDs change. |
| 1B | P0. Versioned skill map, prerequisite graph, evidence ledger, read-only history and two pilot role views. | 6–11 | No false practical promotions. Two users and shared skills stay isolated. Rollback rehearsed. |
| 2 | P0. Upgrade four pilot modules, placement and independent variants. Add the first handover brief. | 8–15 | Guided and independent evidence remain distinct. A new variant and delayed retry work. |
| 3 | P0. Private simulator records, mock worker, ticket, hints, report and three mock fixtures. | 12–20 | Duplicate starts are safe. Unverified faults never reach READY. Blind payload tests pass. |
| 4 | P1. Constrained Proxmox pilot with one approved disposable VM, agent, external probes, SSH and recovery. | 18–35 | Isolation and rollback proven on an authorized separate lab. Keep disabled until then. |
| 5 | P1. Expand independent validation, causal review, scoring, appeals, retests and skill updates. | 10–18 | Alternate fixes pass, superficial repairs fail and uncertainty stays visible. |
| 6 | P2. Optional structured provider adapter, fallback, redaction, cost control and feedback review. | 5–10 | No provider required. Invalid responses cannot affect a guest or final verdict. |
| 7 | P1. Remaining role views, project workflow, interview links and sanitized export. | 10–18 | Evidence denominators visible. Exports pass privacy review. No external publication. |
| 8 | P0 throughout. Dedicated release testing, recovery drills, accessibility, performance and learner acceptance. | 6–12 | Documented sign-off with failures and known constraints. |

Do not schedule every phase as one delivery. Each estimate depends on the prior pilot.
Plan a separate authoring queue for the 30 proposed cases. Measure actual time on three examples first.
A reasonable initial estimate is 1–3 extra days per straightforward reviewed handler and 3–6 for a multi-fault case.
Include alternate fixes, cleanup and guest acceptance. Re-estimate after the first live trial.

### Minimum viable product

Target a local Linux and application-support learner. Use the existing UI, FastAPI, SQLite and current guest evidence.
A learner can select either pilot role, see credited content and missing proof, and attempt a safe placement.
The first skill set covers identity and effective access, service diagnosis, filesystem pressure, verified restore, safety and handover.
Upgrade four representative lesson groups and give one scoped client assignment.
Add three clearly labeled deterministic cases, a private queue, a resumable report, five hints, surrender and a transparent review.
The mock must demonstrate partial, unsafe and inconclusive outcomes. It cannot confer live systems mastery.
Leverage already reviewed Docker results where the evidence qualifies. No new live provider, external AI, additional account or paid service is necessary.
Include minimum scoring, privacy and restart tests in the pilot. Phase 5 expands those rules after the live integration.
A useful first release spans 1A–3 with a focused review gate. Review each milestone separately.

### Compatibility and rollback

1. Before a future rollout, stop new starts, complete or safely quarantine active runs, then stop both processes.
   Record the application revision, content versions, operator settings and per-account counts.
2. Follow [backup and recovery](../BACKUP_RECOVERY.md). Verify an encrypted pre-upgrade backup by restoring it into a fresh directory.
   The [backup implementation](../../allsafe_ops/recovery.py) removes sessions and grants, pauses automation and marks unfinished runs for recovery.
3. Use additive migrations and update the allowed schema versions in the same release.
   Preserve the old Network archive, course offsets, public URLs, question positions, attempts, tickets, articles, attachments, campaigns and inventory revisions.
   Run migrations twice in staging and compare counts, sample records, foreign keys and exact completion dates.
4. Keep new views behind feature flags. Disable them first if a UI fails. Keep the compatible binary when the schema has advanced.
   Never lower user_version by hand. For a binary rollback, close writes, retain the upgraded data and restore the matching backup into a different directory.
5. A snapshot rollback can lose post-upgrade work. Keep writes closed during acceptance.
   If later writes exist, prefer a forward repair or an audited reconciliation before cutover.
   Confirm authentication, progress, private draft permissions and provider reconciliation before resuming schedules.
   Never automate guest changes based on a restored database alone.

### Risk register

| Risk | Impact | Mitigation and release condition |
|---|---|---|
| Wrong VM or path to a family service | Critical | Deny uncertain identity, extra adapters and routes. Require external policy, synthetic canaries and a verified clean baseline. |
| Duplicate action after timeout or restart | Critical | Durable action IDs, per-guest fencing, task reconciliation and quarantine until confirmed. |
| Shared storage or RAM exhaustion | High | One VM maximum. Proposed upper pilot budget is 4 vCPU, 6 GiB and 80 GiB including control services. Measure free capacity first. |
| Lost progress or changed grading meaning | High | Stable IDs, versioned evidence, parallel legacy reads, migration fixtures and tested recovery. |
| Leaked solutions or credentials | High | Explicit public fields, private store, owner checks, synthetic data, no raw session capture and reviewed exports. |
| False mastery from quizzes, copied proofs or guest tampering | High | Trust labels, independent observations, no-hint variants, reviewer adjudication and mandatory safety checks. |
| Offline lab creates a timeout penalty | High | Persist elapsed active seconds, pause for verified outages, retain drafts and reconcile before resume. |
| Paid model costs or unreliable advice | Medium | Off by default, explicit provider budget, schema enforcement, no tools, deterministic fallback and evidence-based grading. |
| Curriculum overwhelms available time | Medium | Placement, shared skill IDs, one primary route, 7-hour baseline and a 12-week review. |
| Overstated job alignment | Medium | Distinguish restricted and worldwide posts. Review local listings and official exam objectives before publishing mappings. |

## Testing and acceptance

### Checks run during Phase 0

Tests used Python 3.12.14, Node 24.22.3 and a separate copy of the tracked tree.
I installed missing test dependencies in scratch space. The first UTC discovery lacked the requests package for three provider-related imports.
A complete dependency retry corrected that setup issue. Live guest tests remained disabled.

| Check | Result |
|---|---|
| Manila default Python discovery | 74 discovered, 50 passed, 24 opt-in tests skipped |
| Manila browser-enabled Python discovery | 74 discovered, 70 passed, 4 live infrastructure tests skipped |
| Manila JavaScript tools | 17 of 17 passed with Node test isolation disabled for detailed reporting |
| UTC JavaScript tools | 16 of 17 passed. The reference proof assertion failed at [sql-tools.mjs line 54](../../tests/sql-tools.mjs#L54). |
| UTC SQL API suite | 2 of 3 passed on a complete dependency rerun. [Full journey](../../tests/test_sql.py#L164) failed at unit 10, question 3. |
| Targeted SQL comparison | All 38 reference queries on both seed sizes, each with baseline and alternate schemas. Five task IDs differed in UTC and zero in Manila. |
| Content inspection | Loaded six registries, public manifests and private check counts. Cross-checked the module inventory against server order. |

To reproduce these observations, use a disposable checkout with the test dependencies and Chromium.
Leave all live test flags unset. These commands assume Bash and the installed Node 24 test runner.

~~~bash
TZ=Asia/Manila ALLSAFE_OPS_BROWSER_TESTS=1 python -m unittest discover -s tests -v
TZ=Asia/Manila node --test --test-isolation=none tests/*tools.mjs
TZ=UTC python -m unittest discover -s tests -p test_sql.py -v
TZ=UTC node --test --test-isolation=none tests/*tools.mjs
~~~

The existing [acceptance record](../ACCEPTANCE_TESTS.md) describes prior live Docker checks.
This audit does not repeat or extend that claim. No live provider or end-user acceptance test ran.
The current test client also emits a Starlette deprecation warning. Track the supported HTTP test client before the next dependency update.

### Required future tests

| Area | Existing starting point | New acceptance condition |
|---|---|---|
| Schema and history | [Foundation](../../tests/test_foundation.py), [Network archive](../../tests/test_network.py), [Linux](../../tests/test_linux.py), [workspace](../../tests/test_workspace.py) | Upgrade representative versions 0–7, duplicate migration, interrupted write, concurrent startup, exact historical comparisons and rollback. |
| Learning and scoring | [SQL](../../tests/test_sql.py), [AI](../../tests/test_ai.py), [course tools](../../tests/linux-tools.mjs) | Acyclic prerequisites, no duplicated credit, unknown versus failed, thresholds, delayed variants, timestamp consistency and reproducible policy versions. |
| API and authorization | [Operations](../../tests/test_operations.py), [navigation](../../tests/test_navigation_browser.py) | Random other-user IDs, unauthorized role, CSRF, stale edit, logout, expired token, reused terminal grant and owner-scoped attachments. |
| Incident lifecycle | [Operations](../../tests/test_operations.py), [catalog](../../tests/test_catalog.py) | Invalid transition, duplicate start, bad baseline, wrong symptom, simultaneous claims, stop at each stage, repeated restore and offline resume. |
| Validation and privacy | [Verifier](../../allsafe_ops/catalog/verify.py), [editor](../../tests/test_editor_browser.py) | Alternative fixes, static response, suppressed monitoring, new damage, validator uncertainty, hidden markers and sanitized private downloads. |
| Integration and UI | [SQL browser](../../tests/test_sql_browser.py), [shift](../../tests/test_shift_live.py), [VirtualBox metadata](../../tests/test_vbox_metadata.py) | Mock-only full journey first. Then opt-in separate provider acceptance. Check keyboard, screen reader, 320/360 and desktop widths, loading and failure states. |
| Performance and recovery | [Worker](../../allsafe_ops/worker.py), [recovery](../../allsafe_ops/recovery.py) | Measure API p95, SQLite lock time, history payload, guest CPU, RAM, disk growth and cleanup duration under concurrent synthetic activity. Establish budgets from measurements. |
| Learner acceptance | [Release checklist](../RELEASE_CHECKLIST.md) | Learner can diagnose without prompts, surrender without promotion, explain a score, resume after shutdown and export a redacted handover. |

## Unresolved decisions and Phase 1 boundary

- **Deployment.** Assume one local operator with separate learner accounts. Hosting location and worker separation require confirmation before any integration.
- **Lessons.** Preserve linear prerequisites for all old routes. Pilot a parallel skill graph. Review mappings before issuing any new credit.
- **Grading.** Decide who can review narrative evidence and appeals. Keep subjective dimensions pending if there is no trusted reviewer.
- **Infrastructure.** PVE version, API permission granularity, storage backend, spare capacity, backup destination and isolation topology are unverified.
  Do not infer them from example inventory or VM numbers.
- **Privacy.** Confirm report and recording retention, deletion and reviewer access. Start with recording disabled.
- **Research.** Obtain a dated Philippine hiring sample and current publisher objectives before making stronger regional or certification claims.

**Recommended next approval** — Phase 1A and 1B only, estimated 8–15 engineering days.
Start with the UTC regression and preservation tests. Then introduce the evidence model and a read-only pilot for two roles.
Review the migrated fixture results, proficiency decisions and UI before authoring new lessons.
No incident execution, model calls or Proxmox work belongs in that approval.
