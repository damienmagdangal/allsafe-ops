# Incident scenario specification

[Architecture](../architecture/incident-simulator.md) · [Isolation](lab-isolation.md) · [Assessment](assessment-rubric.md)

The [local assistant](local-coaching.md) can select reviewed variations of the [original simulation templates](../../allsafe_ops/incidents/fixture.py) and a practice area for Full rotation.
It cannot add fault types or supply configuration values. The server still approves and verifies each generated scenario.

The current [catalog](../../allsafe_ops/catalog/scenarios.json) contains 18 exercises across six modes.
Four are incident troubleshooting exercises. Only those four currently have substantive fault and symptom stages.
The other modes include requests, changes, guided exercises, practical assessments and free practice.
[Private handlers](../../allsafe_ops/catalog/handlers.json) already separate reviewed actions from the public manifest.
[The acceptance harness](../../allsafe_ops/catalog/verify.py) verifies pre-repair failure, a known repair, checks, restore and cleanup.

The 30 entries below now have **synthetic simulations**. None is approved for live guest execution.
Phase 15 adds [27 private cases](../../allsafe_ops/incidents/catalog.py) and a rotation that includes the three original cases.
Choose Category → Full rotation, System operations, Service delivery or Data operations.
Each difficulty has ten cases in the full rotation. A category can narrow that choice.
The default selection keeps the original cases and preserves saved requests.
The [rotation tests](../../tests/test_rotation.py) cover all case numbers, both fault and repair, and scoped API submissions.

Every case uses the isolated transaction model. The fixture version pins the vocabulary.
The original three use port, path and service checks. Extended cases use bounded component states.
A failed log receipt, recovery point or scheduled import blocks a new order in this model.
The application needs its synthetic dependencies to save a transaction. A healthy summary can conceal a failed write.
Use runtime, storage, delivery and job observations to investigate. The resulting signal describes model evidence.
The model does not run systemd, make network requests, change real certificates or fill real disks.
The operational contract below remains a requirement for future guest handlers.

Phase 3 implements mock versions of B01, I15 and A26 in the [private fixture](../../allsafe_ops/incidents/fixture.py).
The [pilot](mock-pilot.md) varies ports, application paths, ledger numbers and fictional clients.
The [tests](../../tests/test_incidents.py) check admission, restoration and alternate repairs in the model only.
Their numbers serve as planning references only. Never expose them as learner IDs.
Keep an operator-only registry distinct from this document. A public source checkout cannot provide exam secrecy against its reader.
Use undisclosed runtime choices, held-out evidence and independent checks.

## Required private contract

| Group | Fields and review rules |
|---|---|
| Identity | Immutable template ID and semantic version, internal title, category, beginner/intermediate/advanced difficulty, skill IDs, prerequisites, estimated minutes, review record and content digest |
| Environment | Approved provider profiles, guest image and fixture versions, required capabilities, resource bounds, baseline ID, rollback reference, safety policy and expected clean-state probes |
| Variation | Named parameters, types, enumerated values or strict ranges, cross-field constraints, allowed combinations, private seed, incompatibilities and replay policy |
| Application | Reviewed local operation reference, preconditions, expected changes and maximum duration. No executable text or learner-defined paths. |
| Verification | Required baseline, reproduced symptom, unaffected controls, client transaction, data, permissions, monitoring, persistence and cleanup checks with failure and uncertainty rules |
| Assessment | Ground-truth causal chain, contributing factors, required observations, accepted equivalent explanations, reference recovery, valid alternatives and known superficial outcomes |
| Assistance | Five approved hint levels, surrender debrief, recommended follow-up and distinct retest family |
| Recovery | Bounded undo reference, verified clean snapshot, credential revocation, cleanup, postconditions and quarantine response |
| Learner projection | Separately authored symptom-only ticket, fictional context, neutral service and actions. No diagnostic answer or hidden identifiers. |

Use a versioned strict schema beside [the existing schema](../schemas/scenario.json).
Reject duplicates, unknown fields, unresolved references, cycles, expired approvals, hidden-data leaks, impossible combinations and missing controls.
An import can propose metadata only. [reviewable](../../allsafe_ops/scenarios.py) already binds imports to a known handler.
A new operation needs human source review, fixture tests, rollback evidence and a disposable guest acceptance record before live enablement.

## Selection and repeatability

1. Select a safe environment profile from the requested difficulty, optional categories, prerequisites and available capacity.
   Verify the profile before choosing an exact fault.
2. Exclude incompatible versions, previously disclosed variants and combinations without explicit review.
   Randomize among eligible choices using a private seed. Record the chosen version and parameters once.
3. Allow an optional model to propose only a choice and typed values from the same list.
   Reject additional keys and free-form instructions. Apply the same deterministic validator to every proposal.
4. Use synthetic company names, distinct ticket times, approved service aliases and a few fixture profiles.
   Vary relevant evidence, such as a dependency delay or data version. Changing names alone cannot establish a new skill.
5. Confirm healthy state before the change. Apply one reviewed procedure. Verify the intended symptom and unaffected controls.
   Never publish READY when the baseline was already broken, a different service failed or a probe timed out.
6. For repeat practice keep a separate replay option. Use a new attempt ID. Mark previously disclosed evidence as assisted.
   Never combine independent templates automatically. Advanced combinations must have explicit recovery order and cost bounds.

## Proposed coverage and review backlog

All fixtures are local to one synthetic guest or the deterministic mock.
Beginner cases assume shell and service inspection, with 20–35 active minutes.
Intermediate cases add client tracing and restore skills, with 35–60 minutes.
Advanced cases require prior independent subsystem work, with 60–90 minutes.
Confirm actual times by pilot. Each release must replace these group estimates with a specific estimate.

| Ref | Beginner design | Concrete evidence required after repair |
|---|---|---|
| B01 | Application unavailable | Process identity, live request and synthetic record |
| B02 | Startup after restart | Enabled dependency path and fresh successful boot probe |
| B03 | Incorrect app configuration | Schema validity, effective settings and behavior |
| B04 | Application directory ownership | Correct writer, denied unrelated account and intact file |
| B05 | Missing training environment setting | Expected behavior after service restart without exposing values |
| B06 | Wrong proxy upstream | Correct virtual host and end-to-end dynamic request |
| B07 | Application listener mismatch | Expected bound interface and response from authorized client |
| B08 | Missing local application dependency | Approved cached component and real feature invocation |
| B09 | Incorrect scheduled task | Fresh, correctly owned output on a later tick |
| B10 | Incorrect log destination | New unique event reaches the approved sink with correct permissions |

| Ref | Intermediate design | Concrete evidence required after repair |
|---|---|---|
| I11 | Container restart loop | Stable health, restart count over a window and transaction |
| I12 | Incorrect persistent volume | Original records survive controlled replacement |
| I13 | Database connection error | Query and rollback as the intended application role |
| I14 | App and DB network mismatch | Private service discovery and denied public path |
| I15 | Nginx 502 with a dependency fault | Upstream and proxy request agree. Preserve a separate healthy route. |
| I16 | Wrong private DNS record | Authoritative and client answers after the permitted cache window |
| I17 | Expired synthetic certificate | Correct time, name, test chain and HTTPS transaction |
| I18 | Filesystem capacity alert | Bounded fixture recovers bytes and inodes. Pending data stays intact. |
| I19 | Incorrect service dependency | Ordered activation after a controlled guest restart |
| I20 | False successful backup | Fresh archive restores cleanly with matching data and access controls |

| Ref | Advanced design | Concrete evidence required after repair |
|---|---|---|
| A21 | Two related configuration errors | Both required features and unchanged guard settings |
| A22 | Degradation under a bounded limit | Tail latency and throughput under a fixed low load, within quota |
| A23 | Transient recovery lost on reboot | Service behavior persists on the authorized disposable reboot |
| A24 | False healthy monitoring | Client transaction, failing probe on a safe test and subsequent clear |
| A25 | Restore with inconsistent configuration | Compatible version, dataset identity and application read/write |
| A26 | Proxy and application mismatch | Host, forwarded path and response semantics agree on two routes |
| A27 | Incorrect release version | Approved artifact, readiness, data compatibility and rollback path |
| A28 | Incorrect connection pool | Bounded concurrency, released sessions, latency and no excessive privilege |
| A29 | Migration missing references | Reconciled totals, valid relationships and repeatable migration |
| A30 | Multi-service dependency outage | Each service, request chain, metrics, alerts and integrity after stable recovery |

Propose B01, B04 and I20 for the first mock demonstration. Use guided labels where filters identify a single option.
Demonstrate blind selection across cases with the same symptom before claiming independent incident results.
B06, B07 and I15 can share a symptom while retaining distinct diagnoses.
Only the exact reviewed application, verification and recovery procedures can activate a case.
For I18 use a small fixed fixture or mocked capacity. Never fill a real filesystem.
For I17 use a test certificate. Never change host time.
For A22 use a fixed small workload and an internal fixture limit. Never increase external quotas.
Allow reboots only on an enrolled disposable guest with explicit capability, learner notice, confirmed rollback and renewed identity.

## Worked authoring example for review

**Internal sample** — B04 version 0.1.0, beginner, 25 minutes, Linux access and service diagnosis.
Prerequisites are identity inspection, effective permissions and rollback.
Use a synthetic dispatch app, a private work queue and a read-only observer.
The clean baseline accepts a new item, denies an unrelated writer and retains a seeded receipt.
Allow only two reviewed queue aliases and two synthetic worker profiles. Never accept a path, UID or command as input.

The private procedure reference selects a pre-reviewed ownership mismatch on that queue alone.
It requires the enrolled fixture version, a successful baseline and an intact rollback point.
The worker loses effective write access. The process and unrelated reads remain healthy.
The verifier must observe a failed new write and an unchanged seeded receipt. Absence of either blocks READY.
The private cause is the mismatch between the configured worker identity and the approved directory policy.
Correct the scoped ownership or restore the approved service identity where policy permits.
An equivalent scoped ACL is acceptable only when the fixture allows it and denial tests still pass.
Evaluate the outcome after a restart, including a new transaction, old receipt and denied unrelated writer.
Restore the baseline, revoke the synthetic identity, discard transient items and repeat the clean checks.
On a mismatch quarantine the lease. Keep reference actions and hint text out of the public record.

**Example learner ticket**

| Field | Example |
|---|---|
| Ticket, created, assigned | INC-2026-0042 · 09:10 PHT · Analyst 07 |
| Client, service, environment | Amihan Parts · Dispatch Queue · isolated Ubuntu training guest |
| Title, priority, severity, status | Dispatch updates fail · P2 · High · Ready |
| Reported symptoms | Staff can browse earlier dispatches. New entries fail after submission. |
| Business impact | The warehouse cannot confirm outgoing orders. |
| Expected behavior | A saved dispatch returns a receipt and appears in the queue. |
| Monitoring and user observations | Process heartbeat is current. The last confirmed receipt was at 08:56 PHT. Two desks report the failure. |
| Resolution target | 25 active minutes from acceptance. Flag a risk to the client before the target. |
| Assignment | Establish scope, protect existing work, restore the service, verify it and submit a report. |
| Workspace | Empty investigation notes and private attachments. Timeline starts with report, assignment and acceptance. |

## Release checks

Test clean baseline, rejected precondition, intended failure, known repair, valid alternative, superficial repair,
unintended damage, interrupted application, uncertain validator, repeated cleanup and reuse.
Compare the learner API, HTML, static bundles, browser storage, logs, articles, event stream and exports against private marker values.
A release fails on any premature disclosure. Record the exact template, guest image, agent and validator versions for each accepted environment.
