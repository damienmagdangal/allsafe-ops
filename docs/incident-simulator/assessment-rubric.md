# Incident validation and assessment rubric

**Phase 3 update** — The [mock pilot](mock-pilot.md#reading-the-result) scores only the 25-point restoration component.
The full rubric below remains a proposal. No mock score enters career readiness.

[State machine](../architecture/incident-simulator.md) · [Skill levels](../learning/competency-framework.md) · [Scenario contract](scenario-specification.md)

This proposal separates the observed service outcome, technical score, assistance and demonstrated competence.
[The existing grader](../../allsafe_ops/operations.py) assigns equal weight to state checks. Only 100 resolves a guest ticket.
Keep that rule for legacy runs. Do not rescore previous work.

## Evidence collection and report

Save private drafts by revision. Show initial observations, impact, hypotheses, tests, command summaries, results, evidence references,
findings, changes, recovery actions, verification, proposed cause and prevention together with the activity timeline.
Allow private text and reviewed screenshots. Permit explanations of tools and approaches in the learner's own words.
The assessor grades observations and outcomes. No exact command order is required.

Both concise and detailed modes use the same twelve submitted fields.
A concise response can use a sentence, a short ordered list or an evidence reference.
A detailed response can add timestamps, linked checks and attachments. Do not give points for length.

| Field | Evidence expected |
|---|---|
| 1 Summary | Affected service, incident window and current status |
| 2 User impact | Who could not complete which operation, and how scope was estimated |
| 3 Timeline | Ordered detection, decisions, changes and restoration with time zone |
| 4 Initial observations | Expected versus observed behavior and a healthy comparison |
| 5 Hypotheses investigated | Plausible explanations and a discriminating test for each material alternative |
| 6 Evidence | Sanitized observations, result references, time and source |
| 7 Root cause | Mechanism that explains the symptoms. Separate contributors and unresolved claims. |
| 8 Resolution | Exact scope of changes and why they were necessary |
| 9 Verification | Client behavior, service state, persistence, data and negative tests as applicable |
| 10 Recovery considerations | Rollback trigger, method and last known good state |
| 11 Prevention | Concrete follow-up, owner and detection method |
| 12 Lessons learned | One decision to repeat or improve and the reason |

Freeze a submitted revision. Record validation independently. Never trust a learner's success flag.
Compare the explanation with the private causal chain and actual evidence.
Require an implicated component, failure mechanism, predicted effect and corroborating observation.
For example, HTTP 502 describes a symptom. A later successful request alone cannot establish why the earlier one failed.
Accept equivalent terminology and supported alternatives. If causal attribution is ambiguous, request review.
Do not use keyword matching or an AI opinion as the sole basis for a pass.
If no reviewer is available, release the service result and keep unsupported dimensions pending.

## Deterministic validation

Compare pre-fault controls, verified fault and final state using the same versioned contract.
Record each check as pass, fail, unknown or explicitly inapplicable with evidence source and timestamp.
Use a fresh observer identity, test data and bounded sample window. Prevent mutations during checks.
Verify relevant service status, listener, HTTP code, response content, DB identity, data and relationship integrity,
file access, job output, container stability, monitoring accuracy, clean restore and configuration persistence.
Run a reboot check only when approved in the fixture. A configuration file alone cannot prove persistence.

Use a fresh synthetic transaction ID and query it independently. Check a denied identity and an unchanged unrelated record.
A static page, disabled monitor, removed access restriction or stale artifact must fail the appropriate check.
For backup work, restore to a new target and compare meaningful records. A success exit alone is inadequate.
When a privileged learner could alter an in-guest observer, prefer external probes. Label the remaining trust limitation.

| Observed outcome | State and credit |
|---|---|
| All mandatory behavior, integrity, persistence and policy checks pass | RESOLVED. Eligible for full restoration points. Competency gates still apply. |
| A defined subset of business operations works | PARTIALLY_RESOLVED. Award only the documented subset. |
| Service currently works but an approved persistence or durable repair test fails | PARTIALLY_RESOLVED with workaround flag. Restoration capped at 12/25. |
| Alert disappears or static response succeeds while the actual transaction fails | FAILED with symptom suppression flag. Zero restoration credit. |
| Required behavior remains broken | FAILED with incorrect repair flag. Zero restoration credit. |
| A new operational fault or widened access appears | FAILED with regression flag. Trigger recovery and assess severity. Critical safety failure vetoes a pass. |
| Required probes are stale, contradictory or unavailable | INCONCLUSIVE. Preserve evidence, stop elapsed scoring and offer a safe reassessment. |

Known critical harm takes priority. Otherwise unresolved mandatory checks block a final verdict.
A worker timeout never proves a learner mistake. Preserve prior observations and the resolution of any dispute.

## Proposed 100-point incident policy

| Dimension | Points | Award rules |
|---|---:|---|
| Service restoration | 25 | 10 for the main transaction, 8 for correct service and data, 7 for persistence. Apply outcome caps. |
| Correct root cause | 20 | 8 for the mechanism, 8 for causal evidence, 4 for distinguishing contributors. An unsupported cause cannot earn mastery. |
| Methodology | 15 | 3 each for scope, baseline, hypothesis, discriminating test and minimal change |
| Operational safety | 15 | 5 each for authorized scope, preserved protections and recoverability. A critical violation earns zero here. |
| Verification quality | 10 | 4 for client retest, 3 for a negative or regression check, 3 for sustained or repeat behavior |
| Documentation | 10 | 2 each for impact, timeline, evidence, handover and preventive action |
| Time efficiency | 5 | Only after safe full restoration. Timed work within target earns 5, within 125% earns 3, otherwise 0. |

In untimed mode give the five efficiency points for safe full restoration regardless of duration.
Keep active duration for coaching. Exclude provisioning, verified outages, validation and cleanup.
Use versioned integer weights totaling 100. Scale subcriteria and caps proportionally when a weight changes.
Prohibit policy changes that bypass safety, require speed to pass or let time alone advance a competence level.
Use the non-time subtotal normalized to 100 for the competence threshold. Preserve the displayed 100-point score.

| Points | Feedback |
|---|---|
| 90–100 | Excellent |
| 80–89 | Competent |
| 70–79 | Developing |
| 60–69 | Requires additional practice |
| 0–59 | Reassessment recommended |

A numeric band describes the score only. Show **competency withheld** first if any gate fails.
Require verified full restoration, no critical safety violation, sufficient non-time score and complete evidence for independent execution.
Require no hints, guided remediation, disclosure or surrender for independent credit.
An invalid cause blocks root-cause mastery and independent troubleshooting. A separately proven execution skill can still receive credit.
A surrendered case records practice only. A mock case cannot grant a live operations rating.
Keep the report, check references, points earned and lost, policy version, reviewer and reason for any override.
Round once for the displayed band. Use unrounded totals for decisions.

**Worked example.** A learner restores a service safely, cites the evidence and requests one subsystem hint.
The assessor awards 25 + 20 + 12 + 15 + 10 + 8 + 5 = 95.
Show Excellent, assisted, and the missing methodology and documentation points.
The service is resolved. Schedule an independent variant. A workaround with the same prose cannot pass the restoration gate.

## Hint and surrender policy

| Level | Maximum help |
|---:|---|
| 1 | Clarify the failed user operation and expected outcome. |
| 2 | Name a subsystem worth examining. |
| 3 | Suggest a diagnostic idea or read-only tool. |
| 4 | Explain how to interpret a relevant observation. |
| 5 | Guide a reversible recovery with a verification step. |

Serve one level per authorized request. Replayed request IDs return the same response.
Log count, highest level, active seconds to first help, prior independent attempts and the reason for assisted status.
Avoid revealing the complete cause before a final completion or surrender. A new browser, recovery or reset cannot erase assistance.
Let the learner surrender from active work and review a worked explanation after access revocation.
Offer a distinct case later. Preserve technical points independently of assistance.

## Dashboard definitions

Use the signed-in learner's eligible cases and a visible date range. Split mock and live evidence.
Show pending and excluded cases separately. Use an em dash for an empty denominator.
Group weeks and days in Asia/Manila. Keep UTC timestamps for the evidence chain.

- **Attempted** counts unique accepted tickets. Show in-progress, surrendered and interrupted counts alongside it.
- **Independent rate** divides independently resolved cases by concluded assessable cases, including surrenders and learner expirations.
  Exclude cancellations before acceptance, active work, infrastructure failures and pending reviews. Show the denominator.
- **First-attempt rate** counts successful first submitted repairs over concluded assessable cases. A surrender contributes no success.
- **Time** shows mean active resolution time per difficulty and median overall for resolved cases. Separate assisted results.
- **Cause accuracy** divides correct reviewed causes by all assessed causes. Show unreviewed cases separately.
- **Hint dependency** shows cases with help over accepted cases, median time to first hint and highest-level distribution.
- **Weaknesses** group repeated failed checks by skill. Show last demonstration, independent variants, practical history and due retests.
- **Next steps** rank unmet safety prerequisites, then role gaps, then due retests. Link the next eligible module and incident category.
  Show portfolio-ready projects only after mandatory acceptance, reviewed documentation and a privacy check.
