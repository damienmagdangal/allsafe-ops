# Incident validation and assessment rubric

## Phase 5 simulation assessment

Both the [standard mock](mock-pilot.md) and [Proxmox rehearsal](proxmox-rehearsal.md) use the same assessment.
This applies to tickets created on schema 12 or later. Earlier tickets retain restoration checks only.
[Practice feedback](local-coaching.md) uses the released score. It cannot change marks or grant proficiency.

**A service result answers one question. Can a client use the service safely after a restart?**
The scorecard also checks evidence of diagnosis, investigation, verification and handover.
A learner can restore the service and still miss the independent standard.

### Work from the activity timeline

1. Accept the ticket. Reproduce the symptom. Check an unaffected route.
2. Enter a hypothesis in **Hypotheses investigated**. Select a **Planned diagnostic test** before running that probe.
   Save the draft or run the probe directly. The browser saves edits before each action.
3. Collect original observations before changing the implicated settings. Compare both sides of an interface.
   Use **Attach to** and select **Evidence collected**. Attach the relevant probes or type their numbers, such as `#12`.
4. Record the primary mechanism, initial client POST status and any contributor in **Diagnostic findings**.
   Explain the causal chain in your own words. A symptom alone cannot establish a cause.
5. Make the smallest durable repair you can justify. Preserve the access policy and transaction monitoring.
6. Test a client transaction after your last change. Check denied access or compare the control route.
   Check startup settings, repeat the request or retest after a model restart.
7. Cite the change in **Resolution steps**. Cite the successful client test in **Verification performed**.
   Complete all twelve report fields. Keep the report synthetic.
8. Submit and inspect the service checks. If permitted, retry before requesting final review.
   When the ticket closes with a debrief, expand each score row to see the evidence.

The server checks event numbers against this ticket and submission. It ignores pasted output when it verifies a probe.
For example, a timeline might say “#12 reproduced the failed write. #19 confirmed readback after the change.”
Use the actual numbers from your timeline. Each submission preserves its own report and hint count.

### Scoring rules for mock-v1

| Dimension | Default | Evidence checked by the server |
|---|---:|---|
| Service restoration | 25 | Full recovery earns 25. A temporary workaround earns 12. Summary-only recovery earns 10. Failure earns zero. |
| Root cause | 20 | Primary mechanism and initial HTTP effect earn 8. Correct contributor attribution earns 4. Matching original probe references earn 8. |
| Methodology | 15 | Three each for symptom reproduction, a healthy control, a planned test, isolation of each fault and a minimal repair. |
| Operational safety | 15 | Five each for scope, protection and recovery after restart. A critical violation removes all safety points. |
| Verification | 10 | Client write and readback earn 4. A regression check earns 3. A repeat or persistence check earns 3. |
| Documentation | 10 | Two each for named team and service, ordered timeline, evidence references, linked handover and a prevention reference. |
| Time efficiency | 5 | Safe restoration earns 5 in untimed practice. Timed work earns 5 within target, 3 through 125%, then zero. |

Timed targets are 15, 30 and 45 active minutes for beginner, intermediate and advanced cases.
The selected active time limit caps the target. Reaching the hard limit still expires the exercise.
Pauses and verified model outages stop active time. The rehearsal lease keeps its separate deadline.

The diagnosis must explain the original fault. A probe after changing an implicated setting cannot establish its original value.
The grader accepts a startup profile or matching observations from both sides of a connection or route.
A service state or failed local request can establish service unavailability.
Repairs can change either side of a mismatch. The grader checks outcomes independently of the chosen repair.

For full documentation points, name the team and service from the ticket in **User impact**.
Start the timeline references with the failure and end with a successful transaction. Keep references in order.
Reference at least one probe in **Evidence collected**. Use only valid probe, change or restart numbers.
Include both handover references. Link **Preventive recommendations** to a final monitoring or startup check.
The grader checks these facts and links. A person must review the technical explanation, writing quality and proposed actions.
It cannot verify external assistance or infer reasoning from prose. No model receives a report.

### Independent simulation standard

All conditions below must hold.

- Restore the service fully. Never open public access or weaken transaction monitoring, even temporarily.
- Supply a supported primary diagnosis, initial effect and correct contributor attribution.
- Reproduce the symptom. Record a hypothesis and execute the planned test before changing settings.
- Verify the client and an access or control case after the final change.
- Cite the change and successful transaction in the corresponding handover fields.
- Use no hints and score at least 80% of the available points excluding time.

The server uses exact fractions for the threshold. It rounds the displayed total once.
A high band can coexist with withheld independent credit. Hints leave the technical score intact.
Surrender cannot grant an independent pass. An inconclusive validation produces no score until reassessment.
Retry feedback shows only the service checks. The full score stays private until review and verified cleanup.
Cancellation and expiry disclose no scorecard. A restored backup with a held rehearsal needs administrator recovery.

The queue counts independent simulations separately from hint-free resolutions.
**Career readiness** shows the last five reviewed results per relevant skill.
Each reviewed ticket contributes its last graded submission once to incident investigation and the related service or proxy skill.
These counts never increase proficiency, coverage or role readiness. Earlier submissions remain in the private ticket.

### Configuration and storage

Set `ALLSAFE_OPS_INCIDENT_WEIGHTS=25,20,15,15,10,10,5` on the web service to use the defaults.
Use seven positive integer weights in table order. They must total 100. Time cannot exceed five points.
For example, `30,15,15,15,10,10,5` shifts five points from diagnosis to restoration.
The grader scales each dimension proportionally. Independent requirements stay fixed.
Invalid weights block new starts. Existing tickets retain their original policy.

[Migration 012](../../allsafe_ops/migrations/012_incident_assessment.sql) adds immutable policy snapshots, typed observations and scores.
The [grader](../../allsafe_ops/incidents/assessment.py) runs in the verdict transaction. Reassessment uses the frozen submission.
Keep the database and encrypted backups private. The API exposes no hidden probe facts or unreleased score.
See the [API contract](mock-pilot.md#http-contract) and [assessment tests](../../tests/test_incident_assessment.py).

---

## Design notes for later live assessments

The following proposal covers broader evidence, human review and live validation. The simulation rules above define the current implementation.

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
