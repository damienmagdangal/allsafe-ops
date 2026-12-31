# Allsafe Ops architecture
```mermaid
flowchart LR
    Analyst[Analyst browser] -->|HTTP and authenticated WebSocket| Web[FastAPI]
    Web --> DB[(SQLite WAL)]
    Web -->|One-use terminal grant| Worker[Restricted provider worker]
    Worker --> DB
    Worker -->|Owned isolated container| Docker[Docker Engine]
    Worker -->|Enrolled template clone| VM[VirtualBox]
    Worker -->|Optional authenticated POST| Receiver[Operator-approved receiver]
```

SQLite stores run reservations, job state, counters, audit records, assessments, knowledge, planning and events. A transaction reserves each operational slot. The worker provisions the guest after the transaction commits. It records a clean checkpoint and checks the preconditions. It prepares the fixture and verifies the symptoms. It commits the ticket and its event in the same transaction. The event sender renews the lease on retry. It keeps the same event ID. A failed delivery keeps its own status. A scheduler and heartbeat run alongside the serialized lab processor. The worker holds an operating-system file lock for the data directory.

The web service authorizes article access before searching, linking, exporting or downloading attachments. A published run-linked article remains restricted until the reader passes that scenario. Source, visual and preview modes share Markdown storage. Revisions use optimistic version checks. A local draft key includes the account and article identifiers. Account-scoped portfolio exports include structured assessment fields.

The independent host worker owns Docker or VirtualBox privileges. Use Compose for Linux containers and a native worker for Windows VirtualBox. Docker resets restore the immutable image and bounded writable mounts. VM checkpoints use the hypervisor. If an operation stops early, the worker keeps its reservation for recovery.

## Incident Simulator

The [Phase 3 mock workflow](incident-simulator/mock-pilot.md) runs inside the web service.
The router authorizes the owner and validates request and response types.
The [lifecycle](../allsafe_ops/incidents/engine.py) records transitions and immutable report versions.
The [fixture](../allsafe_ops/incidents/fixture.py) generates a private, bounded service model.
The [observer](../allsafe_ops/incidents/observer.py) checks client behavior independently of the report.

Migration 010 adds private tables. A unique partial index allows one open model per account.
SQLite serializes starts and revision checks. Each mock operation completes inside a short local transaction.
The standard mock has no provider lease. The global emergency stop cancels standard mocks and blocks rehearsal operations.

Migration 011 adds an optional [Proxmox rehearsal](incident-simulator/proxmox-rehearsal.md).
The [lease service](../allsafe_ops/incidents/lab.py) reserves one synthetic slot across accounts.
The [adapter](../allsafe_ops/incidents/pve.py) checks a fixed enrollment before and after simulated operations.
A lease generation prevents stale operations. A model fingerprint checks continuity across interruptions.
Web requests and worker housekeeping share the same reconciliation logic. Unverified cleanup retains the reservation.
The [live architecture proposal](architecture/incident-simulator.md) requires separate isolation and identity checks before any live integration.

Migration 012 records a policy for each new incident and links typed observations to event revisions.
The [assessment service](../allsafe_ops/incidents/assessment.py) checks the frozen draft and relevant observations against the validated fault.
It saves one immutable score per verdict. A separate view limits practice history to reviewed, archived tickets.
The readiness service displays this evidence separately from proficiency. Older incidents retain their previous checks.

Migration 013 adds a private [reservation ledger](../allsafe_ops/migrations/013_incident_coach.sql).
The [inference adapter](../allsafe_ops/incidents/inference.py) runs outside database transactions.
[Coaching rules](../allsafe_ops/incidents/coaching.py) limit provider choices and interpret released assessments.
The server checks admission again before it prepares an incident. No model output enters a guest operation.
See [local coaching](incident-simulator/local-coaching.md) for the API, privacy rules and limits.

## Career and portfolio

The [career projection](../allsafe_ops/career.py) reads the signed-in account in a single SQLite snapshot.
It combines released simulation results, accepted ticket counts, placement history and project status.
The browser combines these with the existing role projection. A practice service outage leaves the competency matrix available.
Project and interview practice cannot write to the assessment ledger.

[Migration 014](../allsafe_ops/migrations/014_portfolio.sql) adds one workbook per owner, brief and brief version.
[Portfolio routes](../allsafe_ops/portfolio.py) commit the workbook and audit entry together.
The web service checks the revision before saving. Existing drafts retain their original assessment policy.
The browser renders a plain-text preview and downloads the same string after review.
See the [API contract](learning/career-portfolio.md#data-contract).

## Competency evidence

[Career readiness](learning/readiness-pilot.md) reads account-scoped evidence from SQLite.
The server grader and worker append observations inside their existing transactions.
Migration 008 keeps earlier data intact. The registry maps stable course IDs and guest checks to shared skills.
The browser requests history only when a learner expands a skill. The existing overview payload stays unchanged.

[Practical placements](learning/practical-placements.md) use a separate table in migration 009.
The web service generates an exercise and verifies the submitted change in memory.
The worker, guest providers and browser SQL engine have no role in this path.
The server stores the selected policy at the start. A transaction checks ownership and draft revision before each update.
The final update closes the attempt and clears the draft. SQLite triggers protect closed rows.
The readiness view groups placement evidence by skill, version, policy, assistance, outcome and level.
A failed retry suspends previous credit for that source. The history keeps the earlier peak.

## Network Administration

The home cards use the authenticated overview. The existing Linux roadmap stays at `#roadmap`. The network dashboard uses `#network`. Each network unit has a stable numeric ID. The number in `#network/55` identifies the first challenge. It follows Topic 18.

| Component | Responsibility |
|---|---|
| `allsafe_ops/pathway/` | Store the private curriculum, order, questions, answer keys, guided labs and hints. |
| `allsafe_ops/network.py` | Check account access, validate answers, enforce prerequisites and record practice activity. |
| `network.js` and `lesson.js` | Render the roadmap, lessons and assessment forms. |
| `diagram.js` and `practice.js` | Render SVG topologies and simulate decisions locally with example data. |
| `network-records.js` | Show statistics and practice tickets. Create Workboard tasks and KMS drafts through the existing services. |

Migration 003 stores the original network results in `network_progress`. Migration 004 leaves those records intact. It adds three tables.

- `pathway` stores one row per account and unit. Each answer stores the first result, current result and retry count.
- `network_attempts` stores the answer history. The server ignores repeat submissions for a correct answer.
- `network_tickets` stores the learner’s status and resolution notes. The unit ID selects the ticket description and evidence.

FastAPI calculates scores from the saved answers. It checks all previous completion dates before returning a lesson or accepting an update. A transaction records each attempt and any new completion date together. Checklist selections and practice ticket status cannot grant credit.

Keep unit and question IDs stable when updating content. Changing the meaning or position of an existing question requires a migration for saved answers. Regenerate the [public inventory](NETWORK_INVENTORY.md) after a change. Run the [acceptance tests](ACCEPTANCE_TESTS.md#network-administration-pathway) before deployment.

## Linux System Administration

The Linux dashboard uses `#linux`. The original guest roadmap stays at `#roadmap`. The client uses the same unit numbers in both pathways. Each API route names its track. The first challenge has ID 55 and follows Topic 18. Challenges 56 and 57 follow Topics 36 and 54.

| Component | Responsibility |
|---|---|
| `allsafe_ops/linux/*.lesson` | Store nine private modules with fixed questions, answers, explanations, lab evidence and references. |
| `linux/__init__.py` and `linux/records.py` | Read and check unit definitions. Prepare ticket details, competency mappings, diagrams and draft sections. |
| `network.py` | Register two instances of Pathway. Check all prerequisites and grade answers inside SQLite transactions. |
| `linux/sandbox.py` | Parse a bounded command language. Update a virtual filesystem and services. Preview cron schedules with zoneinfo. |
| `linux.js` and `linux-records.js` | Show the Linux dashboard, lessons, assessment shortcuts, references, drafts, practice records and statistics. |
| `lesson.js`, `diagram.js` and `network-records.js` | Share assessment controls, study timers, SVG diagrams and Service Desk controls across both tracks. |
| `linux-tools.js` | Render ten tools. Use local data for exercises and the authenticated API for terminal state and cron previews. |

Migration 005 adds completion method, assessment time and a draft link to `pathway`. It preserves existing records. Network keeps keys 1–57 in the shared progress, attempt and practice ticket tables. Linux adds 1000 to the unit ID in those tables. The separate `linux_labs` table uses the account ID and original unit ID. Unit 0 identifies the standalone playground.

The first Linux pass creates a private draft in the same transaction. Later review preserves that draft and the original completion method. A correct answer cannot lose credit. The current score is also the best score. References omit questions and private answer data. The combined project endpoint checks both pathways.

Run `python -m scripts.linux_inventory` after curriculum changes. Review the [public inventory](LINUX_INVENTORY.md) and run the [acceptance suite](ACCEPTANCE_TESTS.md#linux-system-administration-pathway).

## SQL and Database Support

The SQL dashboard uses `#sql`. The route loads `static/adops/home.js` on demand. The server reads nine private lesson files and generated examples from `allsafe_ops/sql`. Keep unit IDs and question positions stable when changing content.

| Component | Responsibility |
|---|---|
| `sql/course.py` | Load lessons, references and private assessment keys. Prepare editable KMS drafts. |
| `network.py` | Share prerequisites, grading, timing, retries and practice records across all three pathways. |
| `sql/__init__.py` | Store per-account practice items under `/api/adops`. |
| `adops/course.js` | Render the roadmap, lessons, challenges and statistics. |
| `adops/lab.js` and `worker.js` | Start browser PostgreSQL on demand. Enforce time limits and rebuild saved practice edits. |
| `adops/engine.js` | Compare result columns, row values, duplicate counts and required order. Check both reference datasets. |
| `adops/tools.js` and `diagnostics.js` | Render simulated plans, locks, topology, sample logs, terminals and metrics. |
| `adops/support.js` | Connect incident records, Workboard tasks, reference material and KMS search. |
| `scripts/adops.mjs` | Generate the downloadable package, schema preview and query metadata. |
| `scripts/sql_examples.mjs` | Run lesson examples and generate expected result digests for both dataset sizes. |

A worker creates three local schemas. The trainee role can change only practice tables. Checks use the baseline and alternate schemas. A new worker replays saved edits on the selected seed. Reset discards the edits and ends the worker. This design supports the same account on another browser. Avoid concurrent edits from multiple tabs.

The server compares a SHA-256 digest of submitted result data with a stored reference. It calculates progression and writes history in a transaction. The client controls the submitted evidence. These checks support practice only. See [Security](SECURITY.md).

## Homelab Engineering and the workspace

The web service reads `homelab.lesson` on startup. Keep this file outside `static/`. Each block defines a ticket, guided steps, observation, rollback, independent task, simulation and assessment. `homelab.py` loads those blocks and provides two views.

- The overview includes titles, progress and optional practice scenarios. It excludes graded questions and keys.
- The authenticated lesson endpoint checks the prerequisites before returning assessment prompts. The server checks the answers.

The `Pathway` class uses an explicit order for this shorter course. Its public IDs are 1–18 and 55–57. The shared tables store each ID plus 3000. The course awards no credit for optional practice on another pathway. Completing a unit creates one draft runbook in the learner's KMS.

`workspace.js` uses the current account's overview to build the search index. It includes only article titles and records visible to that account. Links use the same access checks as direct navigation. The server groups checked answers by Manila date. A check counts once when the grader writes a history row. The browser calculates streaks and achievements from that history and the saved results.

The browser stores panel visibility and sidebar width per account. Theme preferences stay in SQLite. Browser simulations use synthetic evidence and reset when the learner leaves the lesson. Ticket notes, answers and checklist items remain in SQLite.

## Proxmox VE Administration

`proxmox.py` reads `proxmox.lesson` at startup. Each block defines a ticket, two observations, guided steps, recovery instructions and fixed questions. The server interprets the optional `exact:`, `command:` and `ip:` answer types. The browser receives the question without its key.

The authenticated `/api/proxmox` routes use the shared `Pathway` class. The order is 1–18, 55, 19–36, 56, 37–54, 57. SQLite stores each unit ID plus 4000. The same offset separates answer history, progress and ticket records. A first pass creates a draft runbook. No schema change is necessary.

`homelab.js` renders both course layouts. `proxmox.js` supplies recorded output, alternative outcomes, calculators and three incident drills. The browser never sends a command to a hypervisor. Only fixed assessments unlock the next unit. The learner records optional hands-on checks separately.

## Homelab Inventory and Night Shift

Migration 007 adds `inventories` and `campaigns`. Each table has one row per learner. The existing pathway tables keep their IDs, assessment attempts and progress. The authenticated APIs use the existing CSRF checks. Each write compares the expected revision inside a SQLite write transaction. A stale revision returns HTTP 409.

- `GET /api/inventory` returns assets, types and a revision. `POST /api/inventory/preview` parses CSV or JSON without saving. `PUT /api/inventory` validates the complete graph before replacing one learner's inventory.
- `inventory.py` checks IDs, references and cycles. `inventory.js` draws required edges in dependency order. Physical links are undirected. A simulated outage follows all direct and indirect dependents. Recovery requires every affected prerequisite to pass first.
- The drill runs in browser memory. Saving a recovery draft sends asset IDs, types, requirements and check counts through the existing KMS endpoint.
- `GET /api/overview` includes the current case and completed case indexes. The Night Shift page requests `?shift_history=1` for the signed-in learner's handovers. `POST /api/night-shift` processes one decision or handover. The server selects the next available unit and checks the stored pass.
- A successful handover creates a KMS draft and closes the case in one transaction. The app retains up to 50 case reviews. It discards the oldest group of five before the next round. Removing a KMS article leaves the case review available.
- `study.js` uses the existing lesson sections and assessment events. Focus mode hides other sections without removing controls or restarting exercises. The bookmark key includes the account, pathway and unit. The skill map uses the existing server results.

No inventory or Night Shift action starts a guest, uses the live ticket quota or requires a provider. See [learning design](LEARNING_DESIGN.md) for the case sequence.

## Artificial Intelligence

`ai.py` reads the private lesson files at startup. It creates topic IDs 1–60 and project IDs 61–66. The shared `Pathway` class handles `/api/ai`. It adds 5000 to the public ID for progress, answer history and practice tickets. The AI pathway uses the shared course tables.

The dashboard and API both use the same prerequisite graph. The server checks every prerequisite before returning a lesson or accepting a write. Project 61 unlocks Topics 21, 31, 41 and 51. Projects 62–65 unlock Project 66 together. The other pathways retain their ordered prerequisites. The first AI pass creates a draft in the same transaction.

`ai_experiments.py` defines one reviewed function per unit. The service computes five sample outputs and builds the exercise downloads from the same Python source. Code submitted by a learner never runs on the host. The client renders the chart and generates local Python and Jupyter downloads. The server checks decimal answers with exact decimal comparison.

`ai-training.js` fits a two-feature logistic regression model in the browser. It uses separate, deterministic training and validation samples. `ai-retrieval.js` demonstrates source filtering and ranking with public synthetic records. Its permission labels are examples. No real authorization decision depends on client code. Neither lab uses external inference or private tickets.
