# Phase 9 · Curriculum review and shared pathways

Open **Operations Center → Explore pathways**. Start with Linux fundamentals.
Choose **Available** to find unlocked work. Use **Career readiness** to check individual skills.

The [unit review](../learning/unit-audit.md) covers all 315 units from the six original courses.
It adds an individual decision and a practice task to the [Phase 0 module analysis](../learning/module-inventory.md).
The [pathway catalog](../learning/pathway-catalog.md) describes the target curriculum. Some target skills still require new teaching and assessment.

See [subsequent implementation](delivery.md) for changes since this snapshot.

## Scope and decisions

The baseline is `62faa48`. This phase adds a second way to find existing lessons.
Each unit has one primary pathway. Another pathway can share the unit.
There are 249 infrastructure and database units, 66 optional AI units and 109 additional references.
Professional readiness combines seven existing units with role interviews and client projects. It has no dedicated course yet.

| Decision | Units | Author action |
|---|---:|---|
| Retain | 80 | Keep the teaching example. Use the extra task to check transfer to another case. |
| Improve | 103 | Correct a weak assumption or add interpretation, negative evidence or verification. |
| Expand | 68 | Teach the missing skill and add an independent task with observable outcomes. |
| Consolidate | 49 | Teach the common concept once. Keep the different operational contexts and original IDs. |
| Reorganize | 15 | Move the conceptual introduction earlier or connect it to the correct work goal. Preserve all existing gates. |

No decision deletes a unit. The practice task states the desired change for the next content review.
It is an ungraded prompt. Some tasks require learners to prepare synthetic examples.
The review does not certify every command against every distribution or validate any live infrastructure.

## Findings that affect teaching

- **Foundations.** [L6](../../allsafe_ops/linux/01.lesson#L115) correctly groups sorted input before counting adjacent matches.
  The lesson warns about repeated spaces. Add a failing example with mixed whitespace and unreadable input.
  Require separate counts and error evidence. Teach the boot sequence early. Keep L37 for recovery after L56.
- **Prerequisites.** L19 requires L55 after L18. Topic number alone gives the wrong order.
  A61 opens four branches. A66 requires A62 through A65. The [course engine](../../allsafe_ops/network.py) still enforces every ancestor.
- **Depth.** All 315 units have steps, verification, rollback and a reference. These fields do not establish practical ability.
  The Proxmox theory field averages about 27 words. Inspect the diagnostic console and extension before adding more text.
  Of 57 network units, 18 have a populated case field. Convert selected missions into symptom-first tickets.
- **Overlap.** Twelve prompt groups repeat after case and whitespace normalization. Ten involve SQL.
  S15, S55 and S57 repeat a prompt. Change the data and acceptance checks before treating a retry as independent.
  Keep different recovery contexts for L24 and P45. Compare request routing across L47 and N43.
- **Containers.** L44 covers LXC identity mapping. L45 covers Docker. Both feed the broad container skill.
  Preserve that history. Require Docker-specific persistence and health checks before a Docker assignment can prove competence.
- **Assessment.** The courses contain 1,070 questions. Of these, 352 use single or multiple selection.
  The AI track contributes 122 of those 352 questions. Exact commands and numeric answers also permit recall.
  A passing course assessment gives at most level 1. The 32 units with browser SQL checks give practice evidence only.
  The [evidence rules](../../allsafe_ops/evidence.py) keep course passes separate from independent placement evidence.

## Practical evidence backlog

The [role registry](../../allsafe_ops/skills.py) uses 38 distinct targets across eight profiles.
Five have [placements](../learning/practical-placements.md). Fixed guest checks provide at most guided evidence.
Fifteen targets lack both kinds of mapping. Simulation history and portfolio work can still support practice.

| Phase | Targets with neither mapping | First proof to add |
|---|---|---|
| 10 | linux.boot | Diagnose a failed boot stage. Verify persistence after a synthetic restart. |
| 11 | web.proxy, net.segmentation | Verify dynamic content and an allowed route. Keep the denied path closed. |
| 12 | db.diagnosis, db.restore, db.transactions, ops.availability | Recover a known transaction and measure service behavior during a monitoring gap. |
| 13 | net.security | Preserve management access and show permitted and denied traffic after a policy change. |
| 14 | app.orchestration, app.release, infra.backup, infra.cloud, infra.network, infra.virtual, ops.config | Verify a reversible staged rollout, isolated restore and repeatable configuration. |

Revisit the other 18 targets with guest checks but no placement. Use changed inputs, independent verification and a safety veto.
The [market study](../learning/job-market-gap-analysis.md) is a targeted sample. This ordering is a teaching recommendation.
Start with Linux support, diagnosis, monitoring, access and restores. Include shell work from week one.

## Study plan for an on-demand lab

The six courses list 19,325 minutes, or 322 hours and 5 minutes, counted once per unit.
Excluding AI leaves 274 hours and 30 minutes. At 7–10 hours per week, allow about 28–40 weeks for that material.
This estimate excludes extra practice, retests and portfolio assignments. Individual pathways overlap and can require earlier units outside the list.

1. Spend two hours on unlocked Linux lessons. Write one hypothesis before using help.
2. Spend three hours on a synthetic exercise and a changed example. Use a placement when available.
3. Spend one hour on a short incident report. Record conflicting evidence, a rollback trigger and final verification.
4. Spend one hour on recall after a delay. Use up to three extra hours for a client workbook.
5. If the lab is off, use browser simulations, offline evidence and report review. Leave live checks pending.

## Implementation and checks

[The authenticated API](../../allsafe_ops/curriculum.py) reads only the signed-in learner's completed unit IDs.
`GET /api/curriculum` returns progress and planned time by pathway.
`GET /api/curriculum/{key}` accepts 01–15 or AI. It returns unit summaries and related activities.
A locked unit points to its first unmet prerequisite and has a null task.
The [browser](../../allsafe_ops/static/curriculum.js) links to the original lesson, project, placement or simulator.
Neither request changes scores, creates a lesson attempt, provisions a guest or calls an AI service.

Run these checks from the repository root with test requirements installed.

```bash
python -m scripts.curriculum_audit --check
python -m unittest discover -s tests -v
ALLSAFE_OPS_BROWSER_TESTS=1 python -m unittest discover -s tests -p test_navigation_browser.py -k test_curriculum -v
TZ=Asia/Manila node --test tests/*.mjs
```

The [API tests](../../tests/test_curriculum.py) check owner isolation, route coverage, locks, report drift and accepted non-SQL key formats.
The JavaScript SQL tests compare task results with stored proof digests on two datasets.
These checks cannot establish that every explanation is technically correct.
After an editorial change, update the source links and decisions. Run `python -m scripts.curriculum_audit` and inspect the diff.
Keep lesson files and the author report outside the static assets directory.

## Proposed phases after Phase 9

These phases extend the [career roadmap](allsafe-ops-career-readiness.md). They are separate from the original platform milestones.

| Phase | Work | Acceptance evidence |
|---|---|---|
| 10 | Linux fundamentals and system administration | Independent shell, permissions, service, scheduling and boot cases. Preserve earlier grades. |
| 11 | Storage, networking and hosting | Restore data and access. Diagnose DNS, TLS and upstream failures using a changed fixture. |
| 12 | Containers, databases and observability | Recreate a service, reconcile data and detect a false health signal. |
| 13 | Defensive security, automation and scripting | Verify recovery access, input handling, error status and a safe second run. |
| 14 | Virtualization, cloud and DevOps | Assess an isolated restore, drift, rollout, cost limits and teardown in models. |
| 15 | Full incident catalog | Reach 30 reviewed templates. Prove baseline, symptom, recovery and cleanup for each. |
| 16 | Independent validation | Accept alternative repairs. Reject temporary fixes, lost controls and superficial passes. |
| 17 | Live Proxmox commissioning | Require separate authorization and an isolated disposable guest. Prove identity, containment, stop and recovery. |
| 18 | AI enhancements | Evaluate bounded variations, feedback quality, budget limits and deterministic fallback. |
| 19 | Professional and freelance readiness | Assess scoping, estimates, handover, portfolio evidence and interview performance. |
| 20 | Platform QA and release | Repeat upgrade, privacy, accessibility, load and recovery tests. Document live acceptance limits. |

**Phase 10 plan at review time.** Start with L1–7 and the L37 boot introduction.
Test a changed log fixture before expanding service recovery. Preserve Linux IDs, challenge order and earlier evidence.
