# Career readiness pilot

See the [eight current profiles and project guide](career-portfolio.md) for the Phase 7 extension.

Phase 1 adds a read-only view of your own evidence. It works with the web service alone.
See the [handbook](../USER_GUIDE.md#check-career-readiness) and the [upgrade procedure](../DEPLOYMENT.md#upgrade-an-existing-installation).

## What the numbers mean

The [registry](../../allsafe_ops/skills.py) maps 315 units and 40 guest checks to 56 skills.
Each unit has one primary concept. Several course units can contribute to one skill.
A guest attempt can support several skills. Multiple checks for one skill count once.
The ungraded free shell has no mapping.

| Profile | Required skills | Independent diagnosis at level 4 |
|---|---:|---|
| Linux Systems Administrator | 17 | Services, storage pressure and incident handover |
| Linux Application Support Engineer | 14 | Log analysis, database incidents and incident handover |

All other required skills have level 3 targets. The targets are recommendations for practice.
They draw on the [market gap analysis](job-market-gap-analysis.md). They do not predict a job offer.
Both profiles share the same observations. Switching profiles cannot create credit.

- **Coverage** counts skills with current, verified assessment results, including failed attempts.
- **Readiness** counts skills at the required level with current evidence. Every target has equal weight and is mandatory.
- Both percentages use the full number of role requirements as the denominator. An empty profile has no percentage.
- **All skills** shows coverage across the registry. It has no role target.
- One verified Linux shell quiz covers 1 of 17 administrator skills, rounded to 6%. It meets zero independent targets.

**Course and fixed guest checks alone meet no independent targets.**
Phase 2 introduced five samples. The [current catalog](practical-placements.md) includes 40. They can award levels 2, 3 and 4 for individual work samples.
Use coverage, evidence history, current level and review dates to plan your next session.
The [framework](competency-framework.md) describes the proposed level 5 design review.

### Gaps the pilot exposes

Expand a skill to see the highest level available in the current catalog.
This limit describes assessment support. It does not guarantee that a provider is online or the task is unlocked.

- Linux boot recovery has course checks and no mapped guest check.
- Application Support lacks guest checks for proxy and TLS work, application deployment, SQL queries, database transactions and database incidents.
- All mapped **Queries and reconciliation** units include browser proofs. These count as practice.
  The separate reconciliation placement can provide verified coverage for this skill.

A synthetic full-course fixture produced 283 course observations and 32 browser observations.
It covered 55 of 56 skills and earned no practical or independent levels.
The synthetic course fixture excludes placements. The separate query checker needs no database server.

## Grading and history

| Source | What the pilot records | Maximum level |
|---|---|---:|
| Page visits, ready button, self-checks and partial question sets | Existing learning records only | 0 |
| Earlier course completions | Completed unit counts and prior pass dates. The original records have no contract version. | 0 |
| Earlier or incompatible guest checks | Historical results, provider, hints and matching check counts for mapped scenarios | 0 |
| Browser SQL proof or injected test provider | Practice only, including mixed units that depend on browser proof | 0 |
| Server-graded unit, including a direct challenge | Every question attempted and at least 80% correct | 1 |
| Reviewed fixed lab in the existing worker | All expected checks pass and the overall attempt scores 100 within any time limit | 2 |

The level describes the observed task. A fixed lab does not certify independent diagnosis or a separate safety review.
A failure in one guest check prevents a pass for the whole attempt. The history shows the individual check counts.
An unknown import cannot issue a new level. Its existing result remains on **Competency Assessment**.
An old SQL failure remains in the original question history. Retry the affected query after refreshing the browser.

[Pathway.grade](../../allsafe_ops/network.py) records the complete question set on each failed submission and the first pass.
Earlier correct answers remain correct. A duplicate or optional correction after completion cannot renew the assessment.
[The worker](../../allsafe_ops/operations.py) records each validation. Only the built-in worker path can award guest credit.
The evidence writer and its source result commit together. A retry with the same source ID cannot add another award.

The [assessment policy](../../allsafe_ops/evidence.py) stores the cadence with each policy version.
Review knowledge after 7 days and practical work after 30 days. Evidence expires after 90 days.
A failed reassessment suspends current credit for that source. A quiz cannot renew guest credit.
An incompatible skill version requires reassessment. The peak level and original observations remain visible.
Opening a suggested lesson does not reset a review date. Existing completed quizzes cannot produce fresh retest evidence.
Review dates are reminders. Placements support independent retests with different faults.

The practical rubric has weights of 35, 30, 15, 10 and 10 for execution, troubleshooting, knowledge, documentation and safety.
The scoring helper returns no score for incomplete marks. Placements require at least 80 and all mandatory checks.
Current courses and fixed labs keep their existing grading rules. They do not supply all five marks.
Change the policy version when changing weights or review intervals. An existing version cannot be redefined.
Change a skill version when the meaning of a pass changes. Review both the lesson and guest mappings.
Record registry changes in source control with the matching release.

## Data and API

[Migration 008](../../allsafe_ops/migrations/008_competencies.sql) adds three tables and preserves the original progress tables.
It creates no awards for earlier records.

| Record | Purpose |
|---|---|
| `assessment_policy` | Keep the version and immutable policy definition. |
| `assessment_sessions` | Associate one owner and source attempt with a version, time, assessor, environment, hint count and overall result. |
| `skill_evidence` | Store the versioned skill, outcome, level and passed and total checks for a session. |

The database checks the owner against the original attempt. A second constraint checks the evidence owner against the session.
Triggers limit the levels each assessor can issue. The application cannot update or delete ledger rows.
No answer text, terminal output, provider scripts, notes or credentials enter these tables.
Historical observations stay in the original database. Backups contain the ledger and require the same protection.

The [read API](../../allsafe_ops/readiness.py) uses the signed-in account for every query, including administrator sessions.
The routes accept no learner ID and provide no write operation. Responses use the existing no-store policy.

| GET route | Contract |
|---|---|
| `/api/competencies` | Return the bounded skill registry and current summaries. Optional `role` filters by published profile. |
| `/api/readiness/linux-admin` | Return current and peak levels, targets, counts, percentages, gaps, review dates and suggested activities. |
| `/api/readiness/application-support` | Use the same evidence with the Application Support targets. |
| `/api/competencies/linux.shell/history` | Return 10 results by default. Use `limit` from 1 to 25. Send the returned `cursor` unchanged for the next page. Stop at null. |

History lists recorded observations first, then earlier guest attempts without a compatible version.
The first page also lists earlier course passes separately. The field `available_level` gives the catalog limit. The summary uses `level` for the peak and `current` for current credit.
The `missing` field lists advisory prerequisites without current level 1 evidence.
These suggestions leave every existing pathway gate and guest eligibility check in force.
If the worker or provider is unavailable, the browser prioritizes an unlocked study activity.
A lab link opens a brief. It does not reserve a guest.

## Release checks

1. Follow the [backup procedure](../BACKUP_RECOVERY.md) with the previous release. Keep that release available for rollback.
2. Upgrade a disposable copy first. Compare users, completed units by track, attempts, drafts and existing guest results.
3. Verify that a prior pass still unlocks its next lesson. Check that it adds no practical evidence.
4. Submit a new server-graded unit in a test account. Verify the level and history. Sign in with another account.
5. Confirm the second account cannot see the first account's results. Test navigation on a narrow screen.
6. Review the [source mappings](../../allsafe_ops/skills.py) and role thresholds before adding independent exercises.

The [upgrade tests](../../tests/test_progress_upgrade.py) exercise schema versions 0–8, interrupted migration and encrypted rollback.
The version 7 fixture retained two users, 12 unit rows, 12 question attempts and 12 practice tickets.
It also retained the Network archive, Linux lab state, draft, SQL practice, inventory, campaign, run and guest attempt.
Only the first account saw the six older completions and one historical guest attempt.
Neither account received a new award from migration.

The [readiness tests](../../tests/test_readiness.py) use synthetic accounts and fixtures. The browser checks use a local test server.
Run the following commands with the existing Python test dependencies, Node.js 24, npm packages and Chromium installed.
Leave live provider flags disabled.

~~~bash
TZ=UTC ALLSAFE_OPS_BROWSER_TESTS=1 python -m unittest discover -s tests -v
for zone in UTC Asia/Manila America/New_York
do
  TZ="$zone" node --test --test-isolation=none tests/*tools.mjs
done
~~~

## SQL proof version 2

The [query engine](../../allsafe_ops/static/adops/engine.js) keeps PostgreSQL DATE and TIMESTAMP WITHOUT TIME ZONE values as text.
A local JavaScript Date conversion can change a wall-clock time or remove fractional seconds.
TIMESTAMP WITH TIME ZONE still represents an instant. PostgreSQL sessions use UTC.
The generator writes [worked examples and target digests](../../allsafe_ops/sql/examples.json) for both seed sizes.
The client and server still use the existing proof format. Refresh older tabs to load the matching engine.

The affected task IDs were 4, 17, 21, 31 and 34. The affected course units were 10, 17, 21, 35, 40 and 51.
A retry follows the ordinary answer route. No migration changes answers, scores or unlocks.
