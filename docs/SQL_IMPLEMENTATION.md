# SQL and Database Support implementation

- [x] Inspect existing routes, progress storage, KMS, Service Desk and tests.
- [x] 1. Add navigation, AdOps, browser PostgreSQL, the editor and result checks.
- [x] 2. Verify seven independent study sessions, diagnostics, mock interviews, readiness and the PostgreSQL lab.
- [x] 3. Complete modules 1–3 and INC-DB-001.
- [x] 4. Complete modules 4–6 and INC-DB-002.
- [x] 5. Complete modules 7–9 and PRJ-DB-001.
- [x] 6. Add the visual tools, simulated diagnostic terminals, dashboard and error library.
- [x] 7. Connect KMS drafts, practice tickets, Workboard, cross-track references and study statistics.
- [x] 8. Run regression tests and update the deployment and learner manuals.

## Delivered content

| Stage | Topics | Topic questions | Challenge | Challenge questions |
|---|---:|---:|---|---:|
| Easy | 18 | 56 | INC-DB-001 | 10 |
| Medium | 18 | 60 | INC-DB-002 | 9 |
| Hard | 18 | 61 | PRJ-DB-001 | 10 |

The [inventory](SQL_INVENTORY.md) lists the 54 topics, three challenges, 38 query drills, 20 incidents and 150 mock interview prompts. Each unit includes a worked example, guided exercise, independent task, evidence and assessment. The 206 graded questions include 47 SQL submissions. Some challenges reuse earlier query drills.

The first checkpoint at `8141f62` included 26 drills and the independent six-hour interview course. The expanded course adds 12 queries for administration, monitoring and reliability. It retains the checkpoint's IDs. The full seed contains 13,502 rows across 17 tables.

## Verification and scope

The final regression run passed 56 tests. One VirtualBox test requires an enrolled template. The additional mobile tool test passed separately. All 13 Node tests passed.

- PostgreSQL 17.12 imported the [practice package](../allsafe_ops/static/adops/allsafe-adops.zip). All 38 reference solutions ran. Reset restored the seed and refused another database.
- PGlite executed 57 worked examples. The Node suite checked all query targets on both seed sizes. A mobile grading mismatch on NULL conversions required separate expected digests.
- The API journey covers every pass and retry, the exact 80% boundary, KMS draft creation and all prerequisites. The migration test preserves Linux and network progress.
- Chromium checked 320 and 1,280 pixel layouts. The mobile interaction check covers relationship navigation, monitoring, Oracle and MySQL recordings, joins, locks, plans, related references and alerts.
- See [acceptance evidence](ACCEPTANCE_TESTS.md#sql-and-database-support) for commands and run totals.

## Limitations

The browser uses PostgreSQL. MySQL and Oracle diagnostics, performance measurements, transaction concurrency and incident states use simulations. The case recordings represent separate snapshots. No live incident, privileged database operation, paid cloud resource or n8n workflow is required.

The server enforces progression. Browser-generated results support self-study and can be reproduced outside the editor. Do not treat this course as a proctored examination. The browser rebuilds practice edits by replaying statements. Use deterministic values and avoid simultaneous edits in multiple tabs.

Use the [learner guide](USER_GUIDE.md#start-sql-and-database-support) and [deployment instructions](DEPLOYMENT.md#browser-postgresql).
