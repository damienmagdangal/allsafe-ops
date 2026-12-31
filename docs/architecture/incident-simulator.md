# Incident simulator architecture proposal

**Phase 6 update** — [Local coaching](../incident-simulator/local-coaching.md) documents the implemented API and limits.

**Phase 5 update** — New simulation tickets use [evidence-based assessment](../incident-simulator/assessment-rubric.md).

**Phase 4 update** — The optional [Proxmox rehearsal](../incident-simulator/proxmox-rehearsal.md) models one guest locally.

**Phase 3 update** — The [mock pilot](../incident-simulator/mock-pilot.md) documents the implemented subset and HTTP contract.
The design below predates implementation. The pilot performs bounded local actions synchronously.
Live Proxmox, remote incident terminals and hosted models remain outside this implementation.

[Phase 0 decision record](../roadmap/allsafe-ops-career-readiness.md) · [Scenario contract](../incident-simulator/scenario-specification.md) · [Lab isolation](../incident-simulator/lab-isolation.md) · [Scoring](../incident-simulator/assessment-rubric.md)

Keep the FastAPI application, SQLite, browser modules and serialized worker.
Introduce a blind incident workflow beside the instructional catalog.
Start with deterministic synthetic state. Keep Proxmox and model integrations disabled by default.

## Why the current system needs an extension

| Existing mechanism | Reuse | Boundary to change |
|---|---|---|
| [api.py overview and run_detail](../../allsafe_ops/api.py) | Cookie session, CSRF, run ownership, provider health and asynchronous starts | Overview returns the catalog and scenario IDs. Detail includes the manifest, audit and check results. These are suitable for guided practice. A blind ticket needs an allowlist. |
| [operations.py](../../allsafe_ops/operations.py) | Reservation, validated prerequisite, queued work, symptom gate, attempts, report and failure recovery | Preparation combines stages. Ticket and run states have different meanings. Elapsed time starts at reservation. Close depends on a published article. |
| [scenarios.py](../../allsafe_ops/scenarios.py) and [manifest schema](../schemas/scenario.json) | Bounded inputs and reviewed handler references | Existing types allow beginner/intermediate and Docker/VirtualBox. A public handler identifier can disclose the task. |
| [worker.py](../../allsafe_ops/worker.py) and [providers.py](../../allsafe_ops/providers.py) | Directory lock, heartbeat, terminal grants, owned-guest adapters and bounded execution | The worker currently executes private scripts. Introduce a narrow operation protocol for the new provider. Only a fixed guest agent may handle it. |
| [knowledge.py](../../allsafe_ops/knowledge.py) and [events.py](../../allsafe_ops/events.py) | Article drafts, revision checks and durable notification outbox | The old draft includes the scenario ID. A published article with no linked run can be visible to others. Keep blind reports private and filter exports and events. |

### Logical components

These are responsibility boundaries. They do not require nine deployed processes.

~~~mermaid
flowchart LR
  UI[Operations Center and Service Desk] --> API[FastAPI incident routes]
  API --> DB[(SQLite tickets, events and evidence)]
  DB --> Worker[Serialized lab orchestration]
  Selector[Seeded selector or optional AI adapter] --> Gate[Private scenario approval]
  Gate --> Worker
  Worker -->|Approved lifecycle only| Provider[Mock or restricted PVE adapter]
  Worker -->|Operation ID and bounded parameters| Agent[Disposable QEMU guest agent]
  Agent --> Fixture[Synthetic application]
  Judge[Independent validator] -->|Client probes| Fixture
  Worker --> Judge
  Judge --> Score[Assessment and feedback]
  Score --> DB
  Gate --- Private[(Private scenario and assessment store)]
  Judge --- Private
~~~

1. Extend [app.js](../../allsafe_ops/static/app.js) hash routes with a simulator start form, queue filter, active workspace and history.
   Reuse [shell.html](../../allsafe_ops/static/shell.html), theme tokens, Workboard links and keyboard navigation.
   Keep Service Desk practice, live guest tickets and blind incidents visibly distinct. Show provider, elapsed active time and evidence class.
2. Add a FastAPI router following [inventory.py](../../allsafe_ops/inventory.py). Use strict request and explicit response models.
   Verify owner, session, role, version and state on every operation. Hiding a control is only a usability feature.
3. Let the selector propose a private catalog reference and allowed parameters. The approval service checks the exact version and environment.
4. Let the worker claim one durable action, commit, perform I/O, then record the verified outcome in a new transaction.
   It holds provider credentials separately from the web process. The mock worker receives none.
5. The disposable guest agent accepts only reviewed fixture operations. A separate observer checks behavior using its own synthetic identity.
6. The assessor consumes immutable observations and a submitted report revision. Record uncertainty and permit review.
   Publish only the approved result fields to the owner. Notification delivery cannot change a score.

## Proposed state machine

Persist each transition, actor, timestamp, reason code, expected revision and correlation ID.
Keep the service outcome, review availability and cleanup status separate. Archiving must preserve the verdict.
Only the server can change state. The learner sends intent.

| From | Successful transition and guard |
|---|---|
| REQUESTED | PROVISIONING after idempotent reservation, quota, health, ownership and admission checks |
| PROVISIONING | BASELINE_VALIDATION after the isolated guest or mock instance matches enrollment |
| BASELINE_VALIDATION | SCENARIO_GENERATION after a signed fixture inventory, client checks and rollback point pass |
| SCENARIO_GENERATION | SCENARIO_VALIDATION after seeded or optional structured selection within the preselected environment profile |
| SCENARIO_VALIDATION | FAULT_APPLICATION after policy, parameter, compatibility, safety and healthy control checks |
| FAULT_APPLICATION | FAULT_VERIFICATION after one acknowledged, reviewed operation |
| FAULT_VERIFICATION | READY only after the specific fault is observed and unaffected controls still pass. Create the ticket and event atomically. |
| READY | IN_PROGRESS when the owner accepts the ticket. Start the active clock and issue access only now. |
| IN_PROGRESS | SUBMITTED after all report fields are present. Freeze the report, end editing and revoke access. |
| SUBMITTED | VALIDATING after confirming session revocation, guest identity and a stable observation window |
| VALIDATING | RESOLVED, PARTIALLY_RESOLVED or FAILED from deterministic checks. INCONCLUSIVE on unknown results. |
| INCONCLUSIVE | VALIDATING on a bounded, safe reassessment of the same submission. Otherwise request review or recovery. |
| PARTIALLY_RESOLVED or FAILED | IN_PROGRESS for a safe pre-disclosure retry with new attempt number, or REVIEWED at final hand-in |
| RESOLVED or SURRENDERED | REVIEWED after recording feedback. Only final completion or surrender releases the debrief. |
| REVIEWED | RESTORING immediately after saving review data. The learner may read the review later. |
| RESTORING | ARCHIVED only after verified clean baseline, credential revocation and lease release in one transaction |

**Exceptional paths**

- Accept cancellation from any nonterminal preparation or work state. Mark CANCELLED and route to RESTORING.
  Record EXPIRED on active or idle limits. Neither grants a pass or automatically releases an answer.
- A surrender ends the attempt, records learning credit and disables independent credit. A retry after disclosure needs a fresh variant.
- On provider outage enter PAUSED_OFFLINE with the previous safe state and accrued active seconds.
  Allow local report drafting where available. Stop the clock and revoke access. Never assume a powered-off guest is clean.
  If the whole app is off, use the last confirmed heartbeat as the end of the measured interval.
- At restart reconcile outstanding task IDs and actual identity before any retry. Resume an intact verified ticket with its prior assistance.
  If state is lost, preserve notes, mark the old attempt interrupted and create a linked fresh attempt after cleanup.
- Record ERROR for generation, preparation, verification or execution failures. Do not show an unverified ticket.
  Attempt bounded restore only after confirming identity. Unknown identity, lost acknowledgement or cleanup failure enters RECOVERY_REQUIRED.
  Keep the reservation and require authorized reconciliation. Stop automation and deny access while emergency stop is set.
- Emergency stop preempts new work. Revoke learner access immediately. Request a scoped stop only for a verified guest.
  Reconcile before permitting recovery. Keep the operator's out-of-band isolation procedure independent of web and worker uptime.
- An abandoned review must never hold a guest. After a bounded review window finalize the attempt without disclosure and clean up.
  Grade unavailable infrastructure as inconclusive. Do not charge learner time for system failures.

## Proposed persistence after Phase 1

[001_core.sql](../../allsafe_ops/migrations/001_core.sql) restricts runs.provider to docker or virtualbox.
It also has a global operational slot, a free slot, a unique open ticket and a four-ticket daily trigger.
Tickets reference runs. [api.py](../../allsafe_ops/api.py) and [scenarios.py](../../allsafe_ops/scenarios.py) repeat the provider restriction.
Inserting a new provider into the existing flow would require coordinated table rebuilds and contract changes.
Prefer additive incident tables. Reuse common reservation policy through one transaction for both workflows.

| New logical record | Contract and key constraint |
|---|---|
| incident | Opaque UUID, owner FK, optional unique public INC number, mode, state, revision, public ticket fields, time budget, prior state, active seconds, outcome, timestamps and policy version |
| incident_request | Unique owner and idempotency key, canonical request fingerprint, incident FK. Same key and body return the same incident. Different body returns conflict. |
| incident_event | Unique incident and sequence, actor, from, to, reason, UTC timestamp and safe metadata. Expose a smaller activity timeline. |
| lab_lease, lab_action | Unique active guest identity and shared operational reservation, fencing generation, expiry, desired operation, unique action ID, deadline, provider task ID and result |
| incident_report, incident_attachment | Owner, incident, revision, typed report fields, draft or frozen state, private evidence reference, approved MIME type, size and retention. Preserve submitted versions. |
| incident_attempt, observation | Unique incident and attempt number, frozen report version, independent outcome checks, safety flags, rubric, active seconds and reassessment reference |
| assistance | Append-only attempt, level, event time, active seconds to help, attempt count, source and disclosure status |
| Private scenario record | Restricted worker-side store keyed by opaque incident ID. Version, seed, variation, hidden cause, check references and debrief. Web reads only released, filtered feedback. |

Use `identifier(db, "INC")` for a shared Manila-year sequence. Charge the operational quota only on verified ticket creation.
Atomically check legacy and new active reservations in both start paths, the scheduler and both ticket-creation paths.
Preserve the four-per-Manila-day default across live tickets. A mock uses its own configurable limit and no real slot.
Keep the existing free slot for its current providers. Enforce a separate one-guest limit on Proxmox.
Treat leases as fences against stale workers. An expired lease never proves absence of a guest.
A restart must reconcile side effects before dispatch. Include new records in encrypted recovery and set live work to recovery on restore.
Keep credentials outside backups. If the private store cannot be reconciled, invalidate the attempt and quarantine its guest.

## Proposed HTTP contracts

These routes do not exist at the reviewed commit. Use [security.Input](../../allsafe_ops/security.py), forbid extra fields and validate returned objects.
All account routes require authentication. Writes require the existing CSRF header. Use opaque IDs and owner-scoped lookups.
Include a strong revision ETag. Require If-Match on edits and state-changing actions. Use request IDs for retries.
Return 401 for no session, 403 for role/CSRF, 404 for absent or unowned objects, 409 for state conflicts,
412 for stale revisions, 422 for invalid data, 429 for quota and 503 for an unavailable provider.
Use stable error codes, safe next actions and correlation IDs. Exclude raw exceptions.

| Method and path | Request | Result |
|---|---|---|
| GET /api/competencies | Optional role and cursor | Own skill summaries, evidence class, missing proof, versions and next activities |
| GET /api/competencies/{key}/history | Cursor | Own attempts and superseding reviews without answer keys |
| POST /api/placements | Skill key and mode | 202 with opaque assessment ID. Server selects the variant. |
| GET /api/readiness/{role} | Published role key | Coverage, demonstrated weight, denominator, mandatory gaps and dates |
| GET /api/incidents/options | None | Coarse eligible categories, difficulty, supported modes, quotas and safe health status |
| POST /api/incidents | Idempotency-Key, difficulty, optional categories, provider mode, optional minutes | 202 with incident ID, revision and polling URL. Omit all hidden configuration. |
| GET /api/incidents | Status, cursor, page size | Own queue and history. Include aggregate counts separately. |
| GET /api/incidents/{id} | None | Safe progress, ticket, actions, assistance count, learner notes and filtered timeline |
| POST /api/incidents/{id}/actions | Enumerated accept, hint, submit, retry, reassess, surrender, cancel or resume | 200 for the next approved hint or 202 for queued work. Reject arbitrary state requests. |
| PUT /api/incidents/{id}/report | Structured draft and revision | New revision. Submit references this exact revision. |
| POST /api/incidents/{id}/evidence | Bounded text or approved image | Private reference. Check owner and phase on retrieval and deletion. |
| POST /api/incidents/{id}/access | Approved SSH public key or terminal request | Short-lived guest-only access metadata after lease and ownership checks |
| GET /api/incidents/{id}/review | None | Safe outcomes before disclosure. Full debrief only when permitted. |
| GET /api/incidents/{id}/export | Reviewed revision | Private sanitized Markdown download. Block unresolved sensitive fields. |
| GET /api/projects/{id}/export | Reviewed submission | Sanitized project Markdown under the same rules |
| GET /api/lab/health | None | Safe service readiness. Restrict identity and capacity detail to operators. |
| POST /api/admin/lab/actions | Administrator, enumerated stop, reconcile or recover, reason and scope | 202 and audited operation ID. Use the existing global kill switch as a shared veto. |

Example creation body and initial response follow. Null minutes selects untimed practice. The safety lease still expires.

~~~json
{"difficulty":"beginner","categories":["application"],"mode":"mock","minutes":null}
~~~

~~~json
{"id":"1c5f92df-2718-4789-a799-175c3cce2a30","state":"REQUESTED","revision":1,"poll":"/api/incidents/1c5f92df-2718-4789-a799-175c3cce2a30"}
~~~

Do not put hidden records in the old catalog, overview, OpenAPI examples, links, search, browser storage, telemetry or n8n.
Do not expose a category so narrow that it identifies the only fault in a blind pool. Widen the pool or label the exercise guided.
Cross-check [knowledge.VISIBLE](../../allsafe_ops/knowledge.py) before linking any new draft. Keep blind reports in their own private store.
Do not change publication requirements on old tickets.

## AI options for Phase 6

The current [AI course](../../allsafe_ops/ai.py) and [experiments](../../allsafe_ops/ai_experiments.py) teach models using deterministic functions.
The [mentor](../../allsafe_ops/operations.py) uses reviewed hints. The [incident adapter](../../allsafe_ops/incidents/inference.py) supports a test double and optional local Ollama.
The hosted option and pricing controls below remain proposals.

| Option | Verified interface | Cost and conditions |
|---|---|---|
| Seeded local selector | Reviewed templates, bounded parameter sets and local rendering | Default. No API cost, no account or model needed. Works with a local mock. |
| Local Ollama | [Generate API with schema format](https://github.com/ollama/ollama/blob/main/docs/api.md) and [authentication](https://github.com/ollama/ollama/blob/main/docs/api/authentication.mdx) | Local API has no built-in authentication at localhost. Keep it isolated behind the adapter. Use only locally installed approved models. Budget RAM, electricity, storage and license review. Disable cloud routing. |
| Hosted OpenAI | [Official SDK and Responses API](https://github.com/openai/openai-python/blob/main/README.md) and [typed response example](https://github.com/openai/openai-python/blob/main/examples/responses/streaming.py) | Server-side API key in a separate secret. Requires a funded API account. Never assume ChatGPT credits. Confirm supported model, retention and current rates before enabling. |

The adapter accepts a sanitized skill target, capability profile and opaque eligible choices.
It returns a structured proposal. It has no tools, execution authority, network inventory, user identity, credentials or raw transcripts.
A deterministic gate rejects extra fields, invalid combinations, unknown versions and unapproved text.
Use approved symptom and hint text by default. Constrain optional report feedback to redacted evidence and a named rubric.
Store model ID, policy revision, usage, latency and decision codes. Exclude raw prompts and completions from logs.
Treat learner prose as untrusted input. An unavailable or invalid model falls back to deterministic selection before any guest change.
Never reroll during recovery. The validator owns service truth.

Start with a zero monthly hosted budget and explicit opt-in. Bound request count, input and output tokens, timeout and retries.
Reserve worst-case spend before a request. Charge actual metered input and output at the configured rates.
Include any applicable fixed charges and retry costs. Deny a call if rates are unknown or stale.
No live price was verified. The MVP requires no paid services. Select no paid provider during Phase 0.
