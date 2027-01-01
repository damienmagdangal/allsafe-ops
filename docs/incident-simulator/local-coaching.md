# Incident coaching

The [Incident Simulator](mock-pilot.md) works offline. Every released assessment includes practice feedback, even when the assistant is off.
The optional assistant selects reviewed options for mock incidents and the [Proxmox rehearsal](proxmox-rehearsal.md).
It has no access to a guest, shell, credentials, scoring functions or arbitrary URLs.

## Try a practice cycle

1. Open **Incident Simulator**. Select a difficulty or leave it random. Keep **Offline rules** for independent practice.
2. If an administrator enabled an adapter, you can select it under **Scenario selection**. This uses one request.
3. Select **Start incident**. Check the source on the ticket. Record a prediction and a test before changing anything.
4. Request hints only when needed. Each of the five levels adds help for the current step.
   A selected style adds one question or checklist item. Hints use no more requests. The assessment still records assistance.
5. Submit a report. Cite the original observation, change and client test by number. Describe a rollback trigger.
6. After review and cleanup, open **Practice feedback → Report checks**. Compare the findings with the [scorecard](assessment-rubric.md).
7. If available, select **Prioritize** to spend one request on the next exercise. Reopening the ticket reuses the result.
8. Try the exercise on a fresh ticket without hints. Check if the same gap recurs.

Only tickets with a released score qualify. An active retry, an unassessed surrender or an older ungraded ticket has no coaching.
A critical safety failure always requires safety practice. Coaching cannot change a score, hint count, independence or skill level.

## Configure the web service

[Back up before the first upgrade command](../DEPLOYMENT.md#upgrade-an-existing-installation). Migration 013 adds a private request ledger.
Use the same settings for all web processes that share a database. Restart them after a change.

| ALLSAFE_OPS_INCIDENT_AI | Behavior | Dependencies and cost |
|---|---|---|
| off or absent | Offline selection and report checks | No model, account or API charge |
| mock | Test adapter selects the first allowed values | No network or API charge |
| ollama | Local Ollama on the native web host | Installed model, disk, RAM and electricity. No hosted API fee |

To exercise the controls on a test installation, run from the activated Python environment.

```bash
ALLSAFE_OPS_INCIDENT_AI=mock ALLSAFE_OPS_AI_DAILY=6 python -m allsafe_ops serve
```

Compose exposes these two settings on the web service. Use off or mock with the supplied Compose file.
Do not enable host networking or expose the model service to the LAN.

### Optional native Ollama

1. Use an isolated training machine. Exclude family services. Block outbound connections from the daemon.
   Keep the API at `127.0.0.1:11434`. The [local API](https://github.com/ollama/ollama/blob/main/docs/api/authentication.mdx) has no built-in authentication.
   Restrict local access and model changes to trusted operators.
2. Set `OLLAMA_NO_CLOUD=1` on the **Ollama service**. Restart it and verify `Ollama cloud disabled: true` in its log.
   Follow the [Ollama FAQ](https://github.com/ollama/ollama/blob/main/docs/faq.mdx). The application cannot verify the daemon setting.
3. Use an approved, locally installed GGUF model. Check the license and compare its manifest digest with your approved copy.
   Inspect `GET /api/tags` on loopback. The app never downloads a model.
4. Set these variables on the **web service**. Replace both example values before startup.

```bash
export ALLSAFE_OPS_INCIDENT_AI=ollama
export ALLSAFE_OPS_AI_DAILY=6
export ALLSAFE_OPS_OLLAMA_MODEL='approved:small'
export ALLSAFE_OPS_OLLAMA_DIGEST='<64 lowercase hexadecimal characters>'
export ALLSAFE_OPS_OLLAMA_OFFLINE=1
python -m allsafe_ops serve
```

The last flag records your confirmation of isolation. Use a lowercase name and tag without a namespace or the word `cloud`.
Before each generation, the adapter checks the name, digest, format and remote fields from the local catalog.
It uses [POST /api/generate](https://github.com/ollama/ollama/blob/main/docs/api.md) with a JSON schema, no streaming and immediate unload.
See the [Ollama response types](https://github.com/ollama/ollama/blob/main/api/types.go). There is no redirect, proxy, retry or remote fallback.
Check memory and latency with synthetic practice before regular use. A cold model can exceed the deadline.
Set `ALLSAFE_OPS_INCIDENT_AI=off` and restart the web service to disable new calls. Saved reviews remain available.

The [OpenAI Responses API](https://github.com/openai/openai-python/blob/main/README.md) would require a separate server credential and billing review.
This release has no hosted adapter. A ChatGPT subscription supplies no budget for this feature.

## Data and decisions

- **Start** sends up to three prior reviewed difficulty levels, independent results and hint-use flags.
  The model selects an eligible level, fictional team, variation and hint style.
  The server generates the specific configuration locally. It tries up to 128 seeds, then uses local random generation.
  The usual baseline, scenario approval and symptom checks still apply.
- **Review** uses the frozen report and recorded evidence locally.
  The server flags a cause copied from symptoms, repeated repair text in recovery or prevention, and unknown activity references.
  It ignores case and repeated whitespace for these comparisons. Read the full explanation to assess its technical accuracy.
  Only fixed indicators, eligible practice choices and counts from up to three prior reviews reach the adapter.
  The model selects a focus and whether to start with reflection or practice.
- Neither prompt contains the report, raw evidence, identifiers, hidden solution or inventory.
  The server rejects unexpected keys, duplicate keys and unapproved choices. It displays only reviewed text.
  Protect the database and backups. The ledger retains the owner, request fingerprints, provider, model, policy, decision,
  accepted choices, timing and available token counts. It stores no raw prompt or model response.

## Limits and recovery

Set `ALLSAFE_OPS_AI_DAILY` to 1 through 24. The default is six requests per account per Manila day.
Invalid settings disable inference. Starts and reviews share this allowance and a limit of 48 per database each day.
The separate mock start limit still applies. Each reservation counts, including a failed request.
One pending request is allowed per database. No SQLite write lock or guest lease is held during scenario inference.

The catalog check and generation share 15 seconds. The prompt limit is 1,536 bytes.
The context limit is 2,048 tokens. Generation allows 128 tokens and 512 characters. Each HTTP response has a 64 KiB limit.
Invalid, unavailable or over-budget requests use offline rules. A busy adapter returns a conflict. Wait or choose offline practice.
After a crash, the next reservation clears pending work at least 20 seconds old. The same key cannot trigger a second call.
Emergency stop discards pending decisions. It cannot guarantee that an independent daemon stops computing immediately.

## HTTP contract

- `GET /api/incidents/options` includes `assistant` with provider, daily limit and remaining requests, or null.
- `POST /api/incidents` accepts optional Boolean `use_ai` with the usual idempotency key. Omission preserves old request keys.
  The ticket exposes `scenario_source` for an opt-in request. Hidden choices stay private.
- `POST /api/incidents/{id}/coach` accepts an empty object and the current quoted revision in `If-Match`.
  Both writes require the owner's session and CSRF token. A stale revision returns 412.
  Coaching before release returns 409. A completed request returns the saved decision without another call.
  Ticket detail includes `coaching` after release. Reads never invoke a provider.

See [adapter](../../allsafe_ops/incidents/inference.py), [practice rules](../../allsafe_ops/incidents/coaching.py) and [contract tests](../../tests/test_incident_coaching.py).
The automated checks use a loopback test server and a local test adapter. They do not establish real model quality or performance.

## Full rotation

The optional adapter can select broad rotation, systems, data or delivery when the learner selects Full rotation.
It receives coarse practice counts from up to three recent reviewed assessments alongside difficulty and assistance flags.
The server chooses the specific case, parameter values and observations locally. A narrower category remains fixed.
The same request quota applies. An invalid selection falls back to offline rules.
After a scored review the coach can compare an unsupported diagnosis with the released cause.
It cannot verify unrestricted prose, access credentials, operate a shell or change a score.
Use the mock adapter for acceptance tests. The local model needs a separate offline quality evaluation.
