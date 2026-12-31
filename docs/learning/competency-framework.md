# Competency framework and Phase 1 proposal

[Decision record](../roadmap/allsafe-ops-career-readiness.md) · [Module audit](module-inventory.md) · [Pathway catalog](pathway-catalog.md) · [Incident rubric](../incident-simulator/assessment-rubric.md)

**Implementation update** — See the [Phase 1 evidence rules](readiness-pilot.md) and [Phase 2 placements](practical-placements.md).
[Phase 5 assessments](../incident-simulator/assessment-rubric.md) add simulation results to skill history without changing verified levels.
The original proposal follows. Current placement checks cover five work samples. Level 5 remains a proposal.
The remaining sections record the Phase 0 design.

The first release should answer one question for each skill. What has this learner demonstrated, under what conditions, and when?

## Existing evidence

[Pathway.grade](../../allsafe_ops/network.py) stores the first result, best current answers and retries.
A pass requires an answer to every question and at least 80% correct.
A three-question or four-question topic therefore requires every answer correct. This applies to 287 units.
Correct answers persist across retries. Study time, self-checks, ticket closure and evidence review are separate.
The direct route selects an assessment method. It does not verify independent execution.
[Skill map](../../allsafe_ops/static/night-shift.js) renders assessment progress and review suggestions.
[Guest attempts](../../allsafe_ops/operations.py) record actual check outcomes, elapsed time and hints.
[SQL interview readiness](../../allsafe_ops/static/adops/interview.js) uses a separate objective practice score.
Preserve all three views. None alone establishes role readiness.

## Proposed evidence rules

Keep content completion, knowledge results, practical execution, independent troubleshooting and professional delivery separately visible.
An evidence record names a skill, observation, source, assessor, environment, outcome, version, time and assistance.
Distinguish learner notes, browser work, server-graded knowledge, deterministic lab checks and reviewed client work.
A mock result can show reasoning. It cannot attest a real service repair.
An exercise on a simulated architecture can support design knowledge without establishing operational authority.

| Level | Meaning | Minimum evidence for that skill |
|---:|---|---|
| 0 | Not assessed | No qualifying evidence. Show failed or inconclusive attempts separately. |
| 1 | Understands | A mapped concept check or explanation meets its threshold. No inference from opening a page. |
| 2 | Executes with guidance | A trusted check verifies the actual task in an isolated environment. Record help and safety evidence. |
| 3 | Executes independently | A new variant passes without hints or supplied solution. Meet practical, safety and verification gates. |
| 4 | Troubleshoots independently | Resolve an unseen fault and a delayed independent variant. Support the cause with evidence and preserve service policy. |
| 5 | Designs, automates and maintains | Deliver a reviewed design, repeatable automation and handover. Demonstrate drift detection, rollback and a later maintenance change. |

**Decision rule.** Store the highest earned level and the current evidence status separately.
For new practical assessments use a configurable threshold of 80/100 and all mandatory checks.
One high aggregate cannot compensate for failed restoration or a critical safety violation.
Level 4 requires two distinct no-hint successes, including a delayed retest at least seven days later.
Level 5 also requires the level 4 evidence and a reviewed assignment. These are proposed defaults.
Schedule a retrieval check after seven days and a different practical variant after 30 days.
Flag independent evidence after 90 days or when the underlying contract changes. Preserve the historical level.
A failed required retest marks the skill for review immediately. Display the reason and prior evidence.
Version cadence, thresholds and weights. Never recompute old awards silently.

### Two rubrics with different jobs

For a practical module, score execution 35, troubleshooting 30, knowledge 15, documentation 10 and safety 10.
Each dimension scores 0–100. Multiply by its weight and divide the sum by 100. Keep full precision until display.
Require nonnegative weights totaling 100 and a named policy version. A missing mandatory dimension means pending evidence.
For example, 90, 80, 80, 70 and 100 yield 84.5. A failed mandatory access test still blocks a pass.
Use the [incident rubric](../incident-simulator/assessment-rubric.md) for a ticket instead. Do not average the two scores.
Map each verified outcome to its specific skill. A correct repair can support execution despite an incorrect causal explanation.

### Example of a skill with more than one learning source

Proposed skill `linux.access.effective` requires reading identity and permissions.
L8–11 teach account, group, mode and sudo. L31 adds ACL masks.
The existing Docker exercise `handoff-permissions` checks a reader under a team policy.
The VirtualBox exercise `team-acl` targets effective ACL rights. Live VM verification remains open.
A future placement test changes the synthetic identity and directory. The checker authenticates as the intended reader and a nonmember.
It checks original content, effective access and unchanged protections. Require a rollback note.
A passed L10 quiz supports knowledge. A checked repair with a hint supports guided execution.
A new independent repair can support level 3. A second diagnosis with mask interference can support level 4 after the delay.
Sharing this skill between paths 02, 05 and 09 never multiplies the evidence.

## Additive data design

Start with migration 008 only after approval. Keep the content definitions in reviewed, versioned files alongside the current courses.
Use stable text skill IDs. Reuse [db.py](../../allsafe_ops/db.py) transactions, foreign keys and schema checks.
The following are proposed logical records. Start with the first four groups. Defer richer projections until demand is measured.

| Records | Minimum contract and constraints |
|---|---|
| skill, skill_requirement | Stable key, version, description and required evidence class. Edges specify a minimum level. Reject cycles, unknown keys and self-links. |
| skill_source, role_requirement | Many-to-many map from track, public unit, question or guest check and version. Use a unique skill per role with weight, minimum, freshness and mandatory flag. |
| assessment_policy, assessment_session | Immutable policy versions. Store owner, opaque ID, source, variant family, attempt number, timing, mode and policy. Unique request key per owner. |
| skill_evidence | Append-only observations with owner, session, skill version, source reference, dimension, result, trust, assistance, timestamp and optional superseding event. Unique source event and skill dimension. |
| skill_state, retest | Optional rebuildable projection and due queue. Index evidence by owner, skill and time. Use one current due item per learner and skill. |
| learning_path, path_item, project_submission | Later overlays point to existing IDs. Track brief version, reviewed evidence, acceptance and export separately from course passes. |

Use owner-scoped foreign keys where records cross tables. Audit corrections using superseding decisions.
Do not retain raw commands or personal data in immutable evidence. Keep deletable artifacts in a separate store.

### Compatibility rules

- [Migrations 003–007](../../allsafe_ops/migrations/) store the old Network archive, shared records, labs, SQL practice, inventories and campaigns.
  Preserve public IDs, question positions, answer meaning, drafts and the account key.
- Network uses offset 0, Linux 1000, SQL 2000, Homelab 3000, Proxmox 4000 and AI 5000.
  Homelab uses 1–18 and 55–57. AI uses 1–66. Other active paths use 1–57.
  The Linux playground uses unit zero in its own table. Never allocate new IDs by scanning numeric gaps.
- Preserve the existing order, direct passes, previous Network grades and the AI dependency graph.
  The role graph may provide a separate route to a new assessment. It cannot bypass current lesson access checks.
- Initially read legacy evidence through a mapping. Count known question versions as knowledge only.
  Keep untrusted or unmapped records visible as historical. Never turn a completion date into a verified practical pass.
- Show prior guest attempts with provider, hints and checks. Only map individually reviewed, version-compatible checks.
  If version, safety or assistance data is incomplete, show the result and recommend a new placement.
  Missing records mean unknown. Preserve partial attempts and prior mistakes even after a later pass.
- Make any later backfill idempotent with a unique source reference and dry-run counts.
  Compare totals by account and track before and after. The [rollback plan](../roadmap/allsafe-ops-career-readiness.md) covers older binaries.

## Role dashboards

Proposed profiles group evidence into systems, access, storage, networking, hosting, containers, databases, observability, automation, virtualization, cloud, delivery, incident response and client work.
Expand each group into reviewed skill IDs. Deduplicate shared skills per role.
Use level 3 for independent tasks and level 4 for the named incident examples. Level 5 is optional for entry roles.

| Target role | Required groups | Example decisive evidence |
|---|---|---|
| Linux Systems Administrator L1/L2 | Systems, access, storage, networking, observability, automation, incident response | L1 restores a service and proves access. L2 diagnoses a recurring boot or storage failure. |
| Linux Application Support Engineer | Systems, hosting, databases, observability, incident response | Reconcile one failed transaction and correlate an application error with a DB event. |
| Infrastructure Support Engineer | Systems, networking, storage, virtualization, observability, incident response | Isolate a broken route and recover data without mixing guest identities. |
| Web Hosting Support Engineer | Hosting, databases, networking, access, storage, client work | Repair TLS and a dynamic site, then hand over a migration rollback. |
| Cloud Operations Engineer | Cloud, networking, access, observability, storage, automation | Distinguish policy denial from network failure and validate a budgeted restore. |
| Junior DevOps Engineer | Systems, containers, automation, delivery, observability, incident response | Repeat a deployment and roll back a failed release with protected data. |
| Freelance Linux Administrator | Systems, access, hosting, storage, incident response, client work | Deliver a scoped server job with acceptance, documented exclusions and recovery. |
| Infrastructure Security Engineer | Systems, access, networking, observability, recovery, incident response | Defensive extension. Verify a policy change and protected recovery. Map recovery to storage and incident response. |

Report **coverage** as the weight of requirements with applicable current assessments divided by total required weight.
Report **demonstrated readiness** as the weight meeting required level, evidence class, safety and freshness divided by total weight.
Use equal weights initially. A failed assessment counts as covered. Missing, stale and simulated-only operational evidence earns no ready weight.
For five equally weighted skills, four measured and three meeting target give 80% coverage and 60% demonstrated readiness.
Show the two gaps. A mandatory gap keeps the status incomplete regardless of percentage.
An empty role definition yields no score. Show counts, last date, evidence links and next exercise.
These percentages describe evidence against a published profile. They do not estimate employment probability.

## Standard for a new or revised module

1. State observable objectives, prerequisites, difficulty, time, job relevance and a real use case.
2. Teach the mechanism. Add a process diagram where useful. Explain command options, expected output and failure signals.
3. Show one worked example with hazards, rollback, common mistakes and official references.
4. Progress through a guided demonstration, assisted lab, independent variant, unfamiliar failure and client assignment.
5. Provide a knowledge check, separate practical validator, explicit completion criteria, related modules and a portfolio deliverable.

Pilot this format on permissions, service diagnosis, filesystem pressure and verified restore.
Require source review, alternative valid outcomes, an unsafe near miss, a clean reset and a retest before publishing a practical assessment.
