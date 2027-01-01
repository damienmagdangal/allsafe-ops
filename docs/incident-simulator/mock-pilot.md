# Incident Simulator — mock pilot

This guide describes the standard mock. The optional [Proxmox rehearsal](proxmox-rehearsal.md) adds a simulated guest lease and recovery checks.

Open **Incident Simulator** in the sidebar or use **Service Desk → Incident Simulator**.
The original exercises include three faults. Full rotation draws from 30 cases in the [expanded catalog](scenario-specification.md).
It works with the web service and SQLite alone. It needs no VM, worker, API key or paid model.

## Your first ticket

1. Select **Random** and **Untimed**. Select **Start incident**. The service verifies the healthy model and reproduces the fault first.
2. Read the user observation, impact and expected behavior. Select **Accept ticket** when you are ready to investigate.
3. Reproduce the symptom with **Test a client transaction**. Compare the summary, new entry and readback.
4. Write an initial hypothesis. Select a probe that could disprove it. Compare the result against a working control.
5. Use **Attach** beside an activity to copy its number, Manila time and observation into your evidence.
   Reference that entry when explaining your diagnosis. You can edit the copied text.
6. Record the original setting before you change it. Choose the setting, new value and scope. Select **Apply change**.
7. Test the client again. Check denied access, the unrelated route, monitoring and startup behavior.
   **Restart model** loads the saved profile and discards runtime changes. Allow five seconds for the observer to settle.
8. Complete the twelve report fields. Use short sentences or detailed notes. Each field accepts up to 1,400 characters.
   Record synthetic details only. Select **Save draft** before leaving.
9. Select **Submit report**. Review the frozen report and independent checks. The clock stops at submission.
10. Open **Incident queue** to revisit your history. A final review includes the cause, one repair and related study material.

The client request uses a temporary ledger entry. Each test starts with fresh data.
The app uses controls with fixed choices. It never sends commands to a guest or a host.

| Setting | Meaning |
|---|---|
| service | Process state on this model |
| listen | Application port |
| upstream | Destination port selected by the proxy |
| route | Application API prefix |
| forward | API prefix sent by the proxy |
| monitor | Transaction check, process check or silence |
| access | Access policy for untrusted visitors |

A runtime change lasts until restart. A persistent change updates the current model and startup profile.
A public access change records a critical safety violation, even if you later reverse it.

## Time and assistance

The clock starts at acceptance. Select **Pause** before switching off the server or leaving a timed incident.
**Resume investigation** restores your draft, settings, evidence and hint history.
An unpaused clock counts wall time, including browser closure and server downtime. Use untimed practice if availability is uncertain.
Active time excludes pauses, review and validation. The browser shows elapsed time. The server enforces the limit.
An unsaved edit can be lost at expiry. The application keeps the most recent saved draft.

You can request five hints in order. Each request records active time and stays in the history across retries.
The first hints help interpret the symptom. Later hints guide diagnosis and recovery.
**Surrender** closes the case and releases the debrief. **Cancel incident** closes it without revealing the answer.
Neither counts as a resolution. A fresh start generates a new case. Similar faults can recur.

## Reading the result

| Result | Evidence and next step |
|---|---|
| Resolved | All seven checks passed. The model is discarded and the debrief opens. |
| Partially resolved | A business operation still fails or the repair fails after restart. Retry or finish the review. |
| Failed | The service remains unavailable, a protection changed or monitoring is suppressed. Inspect the checks. |
| Inconclusive | The observer lacks a stable result. Wait and select **Reassess submission**. The frozen report stays unchanged. |
| Expired or cancelled | The last saved draft and timeline remain available. No debrief is released. |
| Error | Preparation failed or the private model became unavailable. No unverified ticket can reach Ready. |

Before disclosure, you can retry a safe repair. The limit is three submissions per ticket.
A critical safety failure ends retries. Select **Finish and review** to release the solution and close the case.
Each submission retains its own report, elapsed time, hint count and validation result.

A durable repair earns 25 restoration points on the original scale.
A temporary fix earns 12. Summary-only recovery earns 10. A failed repair earns zero.
New tickets use the [100-point assessment](assessment-rubric.md#phase-5-simulation-assessment).
Select a planned diagnostic test and save your hypothesis before running it.
Attach original observations to the evidence field. Cite the change and final client check in the handover.
Open the full score after final review and cleanup. Older tickets retain their restoration checks.
Simulation results stay separate from live competency levels.

## Operator notes

[Migration 010](../../allsafe_ops/migrations/010_incidents.sql) preserves earlier progress and introduces five tables.
The ticket stores the current draft. Other tables store the private model, timeline, frozen submissions and verdicts.
Each simulation change occurs in one SQLite transaction.
Optional [local coaching](local-coaching.md) reserves a request separately and releases the write lock before inference.
The server checks admission again before preparing a ticket.
A crash rolls back an incomplete operation. Reload the ticket to check the committed revision before retrying.
Archiving removes the private instance and verifies removal. Only final completion or surrender stores a released debrief.

- The default allowance is 12 mock starts per account per Manila day. Each unique start consumes one slot.
  Set `ALLSAFE_OPS_MOCK_DAILY` from 0 through 100. Zero disables new starts. An invalid value disables starts.
- One ticket can be open per account. Mock activity uses no guest slot, live quota, terminal grant or external notification.
- Stop automation with the existing emergency stop to cancel open mocks and block new starts.
  This control also affects existing guest labs. Use **Cancel incident** for a single mock.
- A ticket expires after 30 days or when its active time limit runs out.
  The server reconciles expiry on queue, detail, start or edit requests. No background process stays allocated.
- The app limits a ticket to 400 revisions before restricting further edits. Each status event advances the revision.
- Keep the private Python package and SQLite data outside static assets. Protect backups containing drafts and active models.
  A person with repository or database access can inspect the templates. This is a practice environment.

## HTTP contract

The [router](../../allsafe_ops/incidents/__init__.py) requires an authenticated account and the existing CSRF token for writes.
All identifiers are owner-scoped. Detail responses return a quoted revision in `ETag`.
Send the current value in `If-Match` for each report or action. Refresh after a 412 response.

| Method | Route under `/api/incidents` | Input or response |
|---|---|---|
| GET | `/options` | Available categories, allowance and stop status |
| POST | Base path | Supply an `Idempotency-Key` with 12–80 letters, digits, underscores or hyphens. Send mock options. |
| GET | Base path | Own summary and ten newest records. Use the returned cursor as `before` for the next page. |
| GET | `/{id}` | Ticket, draft, timeline, controls, requested hints, submissions and permitted review |
| PUT | `/{id}/report` | Replace the full private draft. Omitted fields become empty. |
| POST | `/{id}/actions` | Send one action. A probe needs a target. A change needs a target and value. Set `persist` to false for runtime scope. |

An example request to start an untimed case follows.

```json
{"mode":"mock","difficulty":"random","categories":[],"minutes":null}
```

The API accepts 5–120 minutes or null. The interface offers 15, 30, 45 and 60 minutes.
Use the same start key and options to recover a lost response. Conflicting options return 409.
Preparation and validation run synchronously. Each successful write returns the updated detail with HTTP 200.
Use `accept`, `probe`, `change`, `restart`, `hint`, `pause`, `resume`, `submit`, `reassess`, `retry`, `finish`, `surrender` or `cancel`.
No endpoint accepts a command, host, credential, verdict or scenario identifier.
The [architecture proposal](../architecture/incident-simulator.md) describes future integrations separately.

### Assessment fields

New ticket details include `weights` and `target_minutes`. The untimed target is null.
The draft PUT accepts the twelve text fields and an optional `diagnosis` object.
It replaces the previous draft. Send the complete diagnosis with each edit.

| Key | Accepted values |
|---|---|
| `test` | A probe key from the ticket or an empty string |
| `primary`, `contributor` | `service`, `ports`, `paths`, `access`, `monitor` or an empty string |
| `effect` | Initial POST status as a string. Use `201`, `403`, `404`, `502` or an empty string. |

Read `diagnosis` alongside `report` on the ticket and each attempt.
The attempt retains its original `result`. Its `assessment` is null until the reviewed ticket is archived.
The released assessment includes seven dimensions, the score, band, assistance, independent result and unmet requirements.
The queue returns an `independent` count. No write accepts points, gates or a verdict.
