# Allsafe Ops — n8n Infrastructure Automation Guide

Use this course when you want Allsafe Cybersecurity notifications in a private training chat. You can complete the Linux exercises without setting up n8n.

**Verification record, 28 November 2026.** The team checked the linked publisher documentation and the n8n release record on this date. Local checks parsed each Bash example and compiled both Python snippets. They validated the Compose file with `docker compose config --quiet` and parsed the JSON event. The team tested both message expressions with a synthetic title that contained markup and a mention. The deployment commands, workflows, network examples, restore drill and final assessment below are learner-operated procedures. Live n8n, Telegram and Discord delivery require manual verification. Record your installed versions and observations as you go. Use synthetic records throughout.

## 1. Follow an event through a workflow

**Objective.** Explain what each component does before giving it credentials. You need a browser and the event example in module 5.

1. Find `event_type`, `event_id` and `data` in the example. JSON represents named values, arrays and objects. The event ID identifies one occurrence. The ticket ID can appear in many events.
2. Trace a ticket change. Allsafe Ops saves an event with the change. Its delivery worker posts the event to an approved URL. A **webhook** is an HTTP endpoint that receives the POST.
3. Draw four boxes. Label them **Webhook**, **Edit Fields**, **Switch** and **Telegram**. Each box represents a **node**. The Webhook is a **trigger**. Edit Fields prepares data. Switch chooses a route. Telegram performs an **action**.
4. Connect the nodes in order. This connected set is a **workflow**. One run is an **execution**. An **expression** reads data from an item and puts it in a node field. A **credential** supplies a secret through n8n's credential store.
5. Mark the trust boundary. Allsafe Ops sends notifications out. n8n can format them and contact communication services. It needs no Allsafe Ops user account, shell, Docker socket, hypervisor access or ticket write access.
6. Check the edition before installation. Self-hosted Community Edition is free for personal training. n8n applies its Sustainable Use License to the community software. Enterprise files and third-party components have separate terms. Review the license before redistributing or offering a hosted service. [n8n glossary](https://docs.n8n.io/key-concept-glossary/) · [Edition comparison](https://docs.n8n.io/hosting/community-edition-features/) · [License](https://github.com/n8n-io/n8n/blob/master/LICENSE.md)

**Check your work.** You can name the trigger, action, authentication point and data owner. If you drew a command path back into a lab VM, remove it.

## 2. Install a private practice instance

**Objective.** Start one n8n Community Edition instance and preserve its state after a restart. You need Docker Engine with Compose v2, Bash, Python 3 and curl. Use Ubuntu Server locally or WSL2 on Windows 11 with Docker Desktop integration. These commands use the same Bash syntax on both.

1. In your home directory, run the following commands. Choose a new directory. Keep it outside the Allsafe Ops repository. Record the output of both version commands. [Docker installation](https://docs.n8n.io/hosting/installation/docker/) · [Compose installation](https://docs.n8n.io/deploy/host-n8n/install-options/install-using-docker-compose.md)

   ```bash
   docker version
   docker compose version
   mkdir -m 700 ~/allsafe-n8n
   cd ~/allsafe-n8n
   umask 077
   python3 -c 'import secrets; print(secrets.token_hex(32))' > encryption.key
   chmod 600 encryption.key
   ```

2. Save the text below as `compose.yaml` in this directory. It pins n8n to a published version. The release record and stable channel listed 2.49.8 on the verification date. The service runs as the container's normal user. That user needs read access to the secret file. A local Linux engine can preserve your host UID on the secret mount. If startup reports a permission error, check the UID mapping. See the access check below. [Release 2.49.8](https://github.com/n8n-io/n8n/releases/tag/n8n%402.49.8) · [Encryption key](https://docs.n8n.io/hosting/configuration/configuration-examples/encryption-key/)

   ```yaml
   name: allsafe-n8n
   services:
     n8n:
       image: docker.n8n.io/n8nio/n8n:2.49.8
       restart: unless-stopped
       ports:
         - "127.0.0.1:5678:5678"
       environment:
         TZ: Asia/Manila
         GENERIC_TIMEZONE: Asia/Manila
         N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS: "true"
         N8N_ENCRYPTION_KEY_FILE: /run/secrets/n8n_key
         N8N_CONCURRENCY_PRODUCTION_LIMIT: "1"
         EXECUTIONS_TIMEOUT: "60"
         EXECUTIONS_DATA_SAVE_ON_SUCCESS: none
         EXECUTIONS_DATA_SAVE_ON_ERROR: none
         EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS: "false"
         EXECUTIONS_DATA_SAVE_ON_PROGRESS: "false"
       volumes:
         - data:/home/node/.n8n
       secrets:
         - n8n_key
   volumes:
     data:
       name: allsafe_n8n_data
   secrets:
     n8n_key:
       file: ./encryption.key
   ```

3. In `~/allsafe-n8n`, validate the file. Pull the image. Check secret readability without printing it. If this check fails, inspect the UID printed by `docker compose run --rm --no-deps --entrypoint id n8n`. Grant read access to this private file **only** to the mapped container user. On a local rootful Linux engine, you can use a file ACL. Recheck access before startup. Use your key manager to keep an encrypted recovery copy.

   ```bash
   docker compose config --quiet
   docker compose pull n8n
   docker compose run --rm --no-deps --entrypoint sh n8n -c 'test -r /run/secrets/n8n_key'
   docker compose up -d
   docker compose ps
   curl --fail --silent --show-error http://localhost:5678/healthz/readiness
   ```

4. On the Docker host, open `http://localhost:5678`. On a remote Ubuntu host, forward the loopback port with your existing authenticated SSH connection, then open localhost on your workstation. Create the first n8n owner account and choose a unique password. Leave public signup and public ingress outside this exercise. The owner account protects the editor. Module 4 protects the webhook separately.
5. Create a workflow named **Allsafe — Field Practice**. Add a Manual Trigger and an Edit Fields node. Add the string field `team` with value `Infrastructure Operations`. Execute and save. The output should contain one item with that value.
6. Inspect the last messages, restart, and sign in again. You should see the saved workflow. After a restart, allow time for database migrations before testing readiness. If the port is busy, select a free loopback **host** port in Compose and update your URL. [Readiness endpoint](https://docs.n8n.io/hosting/logging-monitoring/monitoring/) · [Execution settings](https://docs.n8n.io/hosting/configuration/environment-variables/executions/)

   ```bash
   docker compose logs --tail=40 n8n
   docker compose restart n8n
   curl --fail --silent --show-error http://localhost:5678/healthz/readiness
   ```

7. For a planned update, complete module 11 first. Read the release notes and choose an exact stable tag. Rehearse the upgrade on a restored copy. Change the image tag, run `docker compose pull n8n`, then `docker compose up -d`. Check readiness, owner login and a test event. If a database migration fails, return to the pre-update backup and its matching image.

**Check your work.** Record the image tag and digest from `docker image inspect docker.n8n.io/n8nio/n8n:2.49.8 --format '{{index .RepoDigests 0}}'`. Record a successful readiness check and the saved workflow name. If a new instance looks empty, inspect the mounted volume name before creating another owner.

## 3. Choose the sender's network path

**Objective.** Identify the exact address that the Allsafe Ops delivery worker can reach. You need module 2, the Allsafe Ops deployment location and its operator configuration. The practice items below are alternative topologies. Use the one you run.

| Where the delivery worker runs | How to reach n8n |
|---|---|
| A native process on the same Docker host | The published loopback address can receive a POST such as `http://127.0.0.1:5678/webhook/allsafe-events`. |
| A container on the same user-defined bridge | Use the n8n service's network alias and container port, for example `http://n8n:5678/webhook/allsafe-events`. Docker resolves the service name on that network. Two separate Compose projects normally have different networks. |
| A Docker Desktop container reaching a host service | Docker Desktop provides `host.docker.internal`. Check reachability from the sender and check which interface the service listens on. Its availability and binding vary with the engine and host. |
| A management process on a separate Ubuntu VM | Prefer a dedicated management path, private TLS and a firewall rule scoped to the sender. A host-only interface can connect selected VMs and the host. An internal-only VM network can connect selected VMs. A service bound only to host loopback cannot receive connections addressed to the host-only interface. |

1. Draw the sender, n8n listener and any forwarding boundary. Label each network interface. A container's `localhost` resolves inside that container. A VM's `localhost` resolves inside that VM. Host networking shares a host network namespace on supported platforms. This course can use a bridge or host-only management link.
2. For a container-to-container path, attach the delivery service and n8n to a dedicated user-defined management bridge through your two Compose configurations. Resolve the n8n alias from that network. Restrict its membership to management services. Learner guests have their own network restrictions.
3. Test the readiness path from the sender's network context with an available HTTP client. A 200 from the editor's workstation alone only verifies that workstation's path. On Windows, check the Windows Defender Firewall rule and Docker Desktop networking settings if a scoped connection fails. On Ubuntu, inspect the interface, listener and firewall. Preserve host security features.
4. Give the Allsafe Ops operator the exact scheme, hostname, port, webhook path and expected destination IP. Static private addressing or an explicitly reserved container address simplifies pinning. If a container address changes, verify its identity before updating the pin. The sender accepts its configured endpoint and rejects unrelated URLs and redirects.

**Check your work.** Record a readiness response from the correct context and explain which IP needs operator approval. If `n8n` fails to resolve, inspect the two network attachments and aliases. Keep chat-service internet egress on n8n. The webhook endpoint can stay private. [Docker bridge networking](https://docs.docker.com/engine/network/drivers/bridge/) · [Docker Desktop networking](https://docs.docker.com/desktop/features/networking/) · [VirtualBox networking](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/networkingdetails.html)

## 4. Receive the first authenticated webhook

**Objective.** Receive an Allsafe Ops test event, inspect its shape, and publish the receiver. You need modules 2–3, a running delivery worker and access to the Allsafe Ops operator configuration and administrator account.

1. Create **Allsafe — Event Intake**. Add a **Webhook** trigger. Choose **POST**, set Path to `allsafe-events`, choose **Header Auth**, and create a credential. Set the header name to `X-Allsafe-Token`. Generate a random secret of at least 24 characters with your password manager. Store one copy in this credential and another in the sender's protected configuration.
2. Choose **Using Respond to Webhook node** for the response behavior. Add **Respond to Webhook**, select JSON, set response code 200, and enter the fixed body `{"received":true}`. Initially connect the trigger directly to this node. An acknowledgement means n8n accepted the request. An individual chat message has its own delivery result.
3. Select the **Test URL** and choose **Listen for test event**. Its path usually starts with `/webhook-test/`. Test listeners are temporary. Map the displayed host to the verified sender address from module 3. Preserve the entire path.
4. The Allsafe Ops operator sets `ALLSAFE_OPS_WEBHOOK_URL` to the full test URL. The operator sets `ALLSAFE_OPS_WEBHOOK_IP` to the single approved destination IP. The operator sets `ALLSAFE_OPS_WEBHOOK_TOKEN` to the same header secret. Apply the settings to the app and delivery worker using the deployment procedure. In **Integrations**, enable the destination and include `integration.test` in subscriptions. Send a test event.
5. Open the Webhook node's output. Locate the event envelope inside the request. Record its field **names** and the `event_id`. Avoid copying headers, request dumps and credentials. Confirm the ID in the Allsafe Ops delivery history. If the sender reports a network failure, inspect server reachability and the IP pin. If it reports 401/403, check the credential name, value and selected authentication mode.
6. Save and **Publish** the workflow (older releases use **Activate**). Select the **Production URL**, normally under `/webhook/`. Update the operator-approved URL and apply it. Send a fresh test. The production URL requires a published workflow. If the endpoint returns 404, check method, exact path, publication and whether the test listener expired.

**Check your work.** Record a test event identifier, its sender acknowledgement and the published workflow version. An unanswered chat is expected at this point. [Webhook](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) · [Header Auth credential](https://docs.n8n.io/integrations/builtin/credentials/webhook/) · [Respond to Webhook](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.respondtowebhook/)

## 5. Map the event into notification fields

**Objective.** Produce a small item with known field names and a Manila time. You need one test receipt and an editor window. This example was checked against the application event emitter with a fixed clock and event ID. The ticket declares all required ticket fields. The test, recovery, draft and milestone events use a reference field in their data. Reports contain integer ticket and assessment counts. Compare it to the actual event for your scenario. Different event types have different `data` fields.

```json
{
  "schema_version": "1.0",
  "event_id": "5ae1a0ce-0b23-4f70-81f8-2b73073bb101",
  "event_type": "ticket.created",
  "occurred_at": "2026-11-28T01:00:00+00:00",
  "source": "allsafe-ops",
  "correlation_id": "INC-2026-0001",
  "data": {
    "ticket_id": "INC-2026-0001",
    "title": "Restore the shift handoff",
    "priority": "P2",
    "severity": "high",
    "hostname": "allsafe-files-01",
    "service": "Shift handoff",
    "status": "New",
    "assigned_team": "Infrastructure Operations"
  }
}
```

1. Insert **Edit Fields** after Webhook. Name it **Prepare notification**. In manual mapping, enable expression mode per field. Turn off **Include Other Input Fields**. On the expression editor's input tree, find the object that contains `event_id`. If the node shows it under `body`, the following paths apply. For a manually supplied envelope at the item root, remove `.body` in these expressions.
2. Map the following fields. Use strings for text and numbers for counts. Keep optional counts absent or null when there is no measurement. An observed zero has a different meaning from a missing count.

   | Field | Example expression for a Webhook item |
   |---|---|
   | source | `{{ $json.body.source }}` |
   | version | `{{ $json.body.schema_version }}` |
   | id | `{{ $json.body.event_id }}` |
   | type | `{{ $json.body.event_type }}` |
   | reference | `{{ $json.body.data?.ticket_id ?? $json.body.correlation_id ?? 'Unassigned' }}` |
   | title | `{{ $json.body.data?.title ?? 'Allsafe operations update' }}` |
   | status | `{{ $json.body.data?.status ?? 'No status supplied' }}` |
   | priority | `{{ $json.body.data?.priority ?? 'Unspecified' }}` |
   | severity | `{{ $json.body.data?.severity ?? 'unspecified' }}` |
   | hostname | `{{ $json.body.data?.hostname ?? 'Unspecified host' }}` |
   | service | `{{ $json.body.data?.service ?? 'Unspecified service' }}` |
   | team | `{{ $json.body.data?.assigned_team ?? 'Infrastructure Operations' }}` |
   | local_time | `{{ DateTime.fromISO($json.body.occurred_at, {setZone:true}).setZone('Asia/Manila').toFormat('yyyy-LL-dd HH:mm ZZZZ') }}` |
   | tickets (report) | `{{ $json.body.data?.tickets ?? null }}` |
   | assessments (report) | `{{ $json.body.data?.assessments ?? null }}` |

3. Add an **IF** node. Accept items with `source` equal to `allsafe-ops`, `version` equal to the string `1.0`, and a non-empty `id`. Send its false output to a separate **Respond to Webhook** node with a fixed 400 response. For true items, connect the existing 200 response. In module 9, move that success response after the durable decision.
4. Place a **Switch** node on the accepted route. Select **Rules** and compare `{{ $json.type }}` to explicit event names. Start with `integration.test` and `ticket.created`. Route unmatched events to a local review step. Keep the paths exclusive. Test the synthetic example by mapping its envelope in a separate, credential-free manual workflow. Inspect each node's input and output before publishing changes.
5. Send a fresh Allsafe test event. The prepared item should have its own ID and a readable time. A missing ticket-specific field should render its fallback. If a field contains literal braces, select **Expression** in its editor. If it shows undefined, inspect the actual input tree again.

**Check your work.** Capture only the prepared item, with identifying values redacted as needed. The synthetic timestamp converts to 09:00 in Manila. Headers and raw evidence should be absent from the item. [Edit Fields](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.set/) · [Switch](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.switch/) · [Date and time](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.datetime/)

## 6. Deliver a private Telegram alert

**Objective.** Send a message from **Allsafe NOC Bot** to the intended private training chat. You need a Telegram account, outbound HTTPS from n8n, a password manager and the prepared item from module 5. The following are manual steps.

1. In Telegram, open the official verified **@BotFather**. Use `/newbot`. Enter **Allsafe NOC Bot** for the display name. Choose an available username that meets Telegram's current rules. Store the token in your password manager. In n8n create a **Telegram API** credential and enter the token there.
2. Open a **private** conversation with your new bot, select **Start**, and send the unique text `Allsafe setup`. Confirm you opened the correct username. A bot needs this first interaction before it can send messages to you.
3. Find the chat ID. For a new dedicated bot, poll Telegram's supported `getUpdates` endpoint from a private local terminal. The following Bash command works from any directory on a management machine with Python 3. It asks for the token without echo, matches your setup message and prints only its numeric chat ID. Run it soon after sending the message. A previously configured Telegram webhook or another long poller can conflict with this method. Use a new practice bot in that case. [Bot setup](https://core.telegram.org/bots/tutorial) · [Telegram getUpdates](https://core.telegram.org/bots/api#getupdates)

   ```bash
   python3 - <<'PY'
   import getpass, json, urllib.error, urllib.request
   token = getpass.getpass("Training bot token: ").strip()
   try:
       with urllib.request.urlopen(
           "https://api.telegram.org/bot" + token + "/getUpdates", timeout=10
       ) as reply:
           updates = json.load(reply)["result"]
       chats = {
           msg["chat"]["id"]
           for update in updates
           if (msg := update.get("message", {})).get("text") == "Allsafe setup"
           and msg["chat"].get("type") == "private"
       }
       print(chats.pop() if len(chats) == 1 else "Check the chat and send a fresh setup message.")
   except urllib.error.HTTPError as exc:
       print("Telegram returned HTTP", exc.code)
   except (OSError, ValueError, KeyError):
       print("Check connectivity and the bot configuration.")
   PY
   ```

4. In a manual test workflow, add **Telegram**, select your credential, choose resource **Message** and operation **Send Message**. Enter your verified chat ID as a fixed field. Send fixed text `Allsafe NOC Bot • Notification test`. Check the private chat in Telegram.
5. On the critical route, connect Telegram after the prepared item. Select **HTML** parse mode. Build your message from an approved heading and small fields. Escape dynamic text before placing it in HTML. For example, use the expression below in **Text**. Substitute normalized fields from your own mapping. Disable link previews if available.

   ```js
   {{ ['<b>ALLSAFE OPS | Critical incident</b>',
       $json.reference, $json.title, $json.status, $json.local_time]
       .map((v, i) => i === 0 ? v : String(v ?? 'Unspecified')
         .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'))
       .join('\n') }}
   ```

6. Exercise one complete item and one without a title in the manual workflow. Expected display includes a ticket reference, headline, status and local time. If Telegram reports a parse error, compare the fixed-text test and the escaped dynamic fields. If Telegram returns “chat not found,” check the ID and first interaction. When a token is exposed, revoke it in BotFather and update the n8n credential before further tests.

**Check your work.** Record a message time and last four characters of the event ID. Keep the chat ID and bot token out of shared evidence. [n8n Telegram operations](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.telegram/message-operations/) · [Telegram sendMessage](https://core.telegram.org/bots/api#sendmessage)

## 7. Deliver a Discord notification

**Objective.** Route a routine ticket into a private operational channel and suppress unintended mentions. You need a Discord account with permission to manage your training server's webhooks and the n8n editor.

1. Create the private **Allsafe Operations** server. Create text channels for `#service-desk`, `#infrastructure-alerts`, `#critical-incidents`, `#daily-operations`, `#weekly-reports`, `#analyst-development`, `#knowledge-base` and `#automation-errors` as needed. Restrict channel membership to the training participants.
2. In the channel or server settings, open **Integrations** and create a webhook for `#service-desk`. Name it **Allsafe Operations Bot**. Copy its URL into a **Discord Webhook API** credential in n8n. Each channel webhook URL includes its own secret. Store additional channel webhooks as separate credentials. [Discord webhook setup](https://support.discord.com/hc/en-us/articles/228383668-Intro-to-Webhooks) · [n8n Discord credentials](https://docs.n8n.io/integrations/builtin/credentials/discord/)
3. Add a **Discord** node in a manual workflow. Select webhook authentication and the service desk credential. Choose **Send Message**. Start with the fixed text `ALLSAFE OPS | Service Desk delivery test`. Verify the message, display name and target channel.
4. Use this pattern for data from the event. It permits ordinary letters, numbers, spaces and selected punctuation. It removes mention characters, angle brackets, markup and URLs. Keep the destination credential static. With a workflow or node that exposes Discord's structured `allowed_mentions`, set it to `{"parse":[]}` as well. Never concatenate raw learner notes into the content.

   ```js
   {{ ['ALLSAFE OPS | Service Desk', $json.reference, $json.title,
       $json.priority, $json.status, $json.hostname, $json.local_time]
       .map(v => String(v ?? 'Unspecified').replace(/[^a-zA-Z0-9 .,|()_-]/g, ' ').slice(0, 140))
       .join('\n') }}
   ```

5. Try a rich embed. Select **Add Embeds** on the send operation when available. Use a fixed title, for example **Allsafe service update**. Put the sanitized reference and status into its description. Choose one fixed color for that route. A plain-text version can carry the same information. Example output is `INC-2026-0001 | Restore the shift handoff | P2 | New`.
6. Add separate send nodes on the appropriate Switch outputs. Select their channel-specific credentials. Use a dummy title containing `@everyone` in a private test. It should display as ordinary text and generate zero mentions. If the node reports 404, recreate or correct the credential. For 429, obey the service delay and retry from the ledger in module 9.

**Check your work.** Record the route and intended channel name for each test. A screenshot must omit the webhook URL. [n8n Discord node](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.discord/) · [Discord execute webhook and mention controls](https://docs.discord.com/developers/resources/webhook)

## 8. Build eight operational workflows

**Objective.** Reuse one authenticated entry workflow and send each supported event to its intended audience. You need modules 4–7, saved credentials, and either captured sanitized events or synthetic practice items. Enable each subscription only when its workflow is ready.

1. Retain **Allsafe — Event Intake** as the sole receiver of `POST /webhook/allsafe-events`. Organize the first seven destinations below as child workflows. Give each one its own **Execute Sub-workflow Trigger**. Define input fields for the normalized item. Keep credentials, raw headers and requests out of these inputs. Add the durable decision from module 9 at intake before enabling real subscriptions.
2. In intake, configure a **Switch** with explicit event types. For a ticket branch, add an **IF** that checks the synthetic severity field. Send a critical incident to workflow 02. Send routine ticket updates to workflow 01. The current generator assigns P2/high to incidents and P3/low to other ticket types. Use an expressly synthetic P1/critical item for the critical-route drill. Use a single action branch per message. Add an **Execute Sub-workflow** action to each route. Choose the fixed child workflow and map its inputs. Set the action to wait for the child workflow to finish. Child workflows return the outcome to intake. [Sub-workflows](https://docs.n8n.io/flow-logic/subworkflows/)
3. Build the following routes by hand. Each row describes the service trigger, data preparation and message action that you need.

   | Workflow | Node sequence and settings |
   |---|---|
   | 01 **Allsafe — Service Desk Notifications** | After authenticated intake routes a routine `ticket.created`, `ticket.assigned` or `ticket.status_changed` item, child trigger accepts it. Edit Fields builds “reference, priority, title, status.” Discord sends to `#service-desk`. |
   | 02 **Allsafe — Critical Incident Alerts** | Child trigger accepts the critical ticket branch. IF checks `severity = critical` and an incident reference. Telegram posts “critical, reference, hostname, service, status” to the private NOC chat. |
   | 03 **Allsafe — Daily Operations Report** | Match `report.daily`. Child trigger receives the reporting fields. Edit Fields formats “Daily Operations / local time / ticket count / assessment count.” Discord sends to `#daily-operations`. Display “not reported” for an absent count. |
   | 04 **Allsafe — Weekly Analyst Report** | Match `report.weekly`. Edit Fields formats the two period counts and date from the child input. Discord sends to `#weekly-reports`, or use the private Telegram credential for a personal report. |
   | 05 **Allsafe — Lab Recovery Alerts** | Match `lab.recovery_failed`. Child IF verifies that event type. Edit Fields builds “Recovery requires review / correlation reference / time.” Telegram alerts the NOC chat. Leave recovery actions inside Allsafe Ops. |
   | 06 **Allsafe — Knowledge Draft Notifications** | Match `documentation.draft_ready`. Child IF verifies the type. Edit Fields builds “Draft ready for review / reference.” Discord sends to `#knowledge-base`. Only the reference and review state belong in this notification. |
   | 07 **Allsafe — Learning Milestones** | Match `learning.milestone_completed`. Child IF verifies the type. Edit Fields builds “Milestone recorded / reference / local time.” Discord sends to `#analyst-development`. |
   | 08 **Allsafe — Automation Error Handling** | Start with **Error Trigger**. IF accepts failures from the named intake or child workflows and excludes the error workflow's own name. Edit Fields keeps only a fixed error label, workflow name and execution ID when present. Discord sends one notice to `#automation-errors`. Select this error workflow in the calling workflows' settings. |

4. Exercise each route with one synthetic, sanitized manual item. Prefix practice messages with **TRAINING TEST**. Where the application can emit the matching event, verify it separately from the actual sender. On the integration test route return the acknowledgement and record the event ID. Keep unsupported event types in a local review branch.
5. For the error exercise, route a dedicated test item in a separate active practice workflow to **Stop and Error** with fixed text. Trigger a production execution and confirm one error notice. Manual executions can differ from production error handling. Remove the test branch after the drill.

**Check your work.** Keep a table of event type, expected workflow, observed workflow, channel and time. If two workflows receive the same POST, inspect the registered method and path. If one event sends twice, inspect Switch settings and branch overlap. [Error workflows](https://docs.n8n.io/flow-logic/error-handling/) · [Conditional routes](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.switch/)

## 9. Handle retries and duplicate events

**Objective.** Detect redelivery after a restart and reconcile uncertain sends. You need module 8, a private n8n instance with Data Tables, and a practice destination. In this procedure one production entry workflow runs at a time. The Compose setting in module 2 enforces this on one regular-mode n8n instance. Do not run manual, CLI or parallel workers against the same practice ledger during the exercise. Those executions can bypass the production limit. [n8n concurrency](https://docs.n8n.io/hosting/scaling/concurrency-control/)

1. Open **Data tables** in your personal workspace. Create `allsafe_receipts` with string columns `event_id`, `route`, `state`, `execution_ref` and `seen_at`. The Data Table node supports persistent row operations. The feature is available for self-hosted Community Edition in current versions. Check your installed version and storage limit. Store identifiers and outcomes only. [Data Tables](https://docs.n8n.io/data/data-tables/) · [Data Table operations](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.datatable/) · [Edition availability](https://community.n8n.io/t/data-tables-are-here/192256?page=2)
2. After validation, choose a fixed route and look up the pair `event_id` + `route` using **Data Table → Row → Get**. Enable **Always Output Data** for an empty result. Use an **IF** node to test whether a stored row exists. After a lookup, refer to the normalized item by its node name, for example `{{ $('Prepare notification').item.json.id }}`. A Data Table node returns its own row data.
3. For a new pair, **Insert** a `pending` row with the event ID, chosen route, `{{ $execution.id }}` and `{{ $now.toISO() }}`. Keep one durable row per intended downstream message. Reattach the normalized fields to the child input and send once. On successful child return, **Update** the matching row to `sent`. Connect this success path to the 200 response.
4. If the pair exists with state `sent`, return 200 and skip the chat node. If the row is still `pending` or marked `review`, suppress another chat send and use a fixed 503 response. Open the row for operator review. For an unambiguous rejection, retain the row and reason code. A timeout after a remote service accepted a message leaves an uncertain outcome. Check that channel for the same reference and time. Mark the existing row sent if you confirm delivery. Otherwise retry once after review. Advance the row and acknowledge future retries only after recording the outcome.
5. Allsafe Ops can send the same event more than once. The event retains its ID. The worker accepts any HTTP 2xx and makes at most five attempts in the configured series. Delays after the first through fourth failures are 15, 30, 60 and 120 seconds. The sender uses a five-second socket timeout. A slow chat provider can outlast it. Preserve the ledger for up to and beyond the manual replay period you intend to support. Acknowledging before storing a durable decision can lose an event. Retrying without a durable decision can duplicate it.
6. Review the app delivery record, n8n execution status, receipt row and chat independently. Keep a workflow timeout. For a rate limit, honor the provider's retry interval, throttle bulk messages, then recover only the affected route. If automatic retries stop, fix connectivity or credentials, reconcile the receipt, and retry the failed record in **Integrations**. A new integration test produces a different ID and cannot verify duplicate handling.
7. For a duplicate drill, post the same synthetic event file twice to the published practice intake using the local sender in module 12. Check one `sent` row and one chat message. Restart n8n and post it again. Its row must persist. Use a fresh ID for the next independent drill.

**Fallback for older installations or concurrent workers.** Use a private PostgreSQL database and n8n's built-in Postgres node. A database administrator can create the following small ledger. Grant the workflow credential only the access needed to insert, read and update rows here. In **Execute Query**, bind the two item fields through **Query Parameters**. A database primary key makes the claim atomic. The returned boolean tells the caller which path to follow. The transaction covers the claim. Confirm chat delivery in a separate update, as above. [n8n Postgres node](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.postgres/)

```sql
CREATE TABLE allsafe_receipt (
    event_id uuid NOT NULL,
    route text NOT NULL,
    state text NOT NULL CHECK (state IN ('pending','sent','review')),
    PRIMARY KEY (event_id, route)
);
```

```sql
WITH claimed AS (
    INSERT INTO allsafe_receipt (event_id, route, state)
    VALUES ($1::uuid, $2, 'pending')
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT EXISTS (SELECT 1 FROM claimed) AS newly_claimed;
```

**Check your work.** Record the original receipt and the suppressed duplicate. Record the result of the lookup after restart. Record the operator decision after an ambiguous failure. If two Send nodes ran at the same time in the Data Tables exercise, check production concurrency and other writers. Use the atomic fallback for multi-worker deployments.

## 10. Protect the receiver and its secrets

**Objective.** Check who can reach the editor, authenticate a webhook and rotate a credential. You need a private management network, access to both configurations and a practice workflow.

1. Keep the editor on loopback or behind authenticated private HTTPS. Give each operator an individual login. Use a private link or TLS to carry shared secrets between machines. Limit access to webhook and editor ports at the host firewall. Use built-in n8n nodes for the course. Keep the Docker socket and all learner guests outside the n8n service.
2. Keep the Allsafe webhook token, n8n encryption key, Telegram token and Discord webhook URL separate. The n8n encryption key protects stored credentials. Restrict the data volume and its backups as well. Write an inventory of secret **names**, storage locations and rotation owners. Keep the actual values in the designated secret stores.
3. Check **Header Auth** on the POST trigger. With a fresh test listener, issue a POST from the approved management path **without** the token. Expect an authentication rejection and zero chat sends. Repeat with an authenticated Allsafe test through the real delivery worker. This also checks the sender's destination scope. Changing DNS requires checking the new IP before updating the operator pin. A redirect cannot introduce another recipient.
4. For installations that require message authentication in addition to Header Auth, configure a separate `ALLSAFE_OPS_WEBHOOK_HMAC` key. The sender uses `X-Allsafe-Timestamp` for Unix seconds and `X-Allsafe-Signature` for `sha256=` followed by a lowercase hex digest. Use HMAC-SHA256 keyed with the UTF-8 bytes of the secret. The exact signed input is the ASCII timestamp, one ASCII full stop, and the original request body bytes. Parsing and reserializing the JSON can change those bytes.
5. Configure a reviewed receiver or a restricted validating reverse proxy if you require signatures. Set the verifier to check the timestamp against its clock. For example, use a five-minute window. Compare the signature in constant time. Forward the request only if both checks pass. Retain Header Auth and the durable event ID check. Isolate the upstream intake so every request uses the verifier. The n8n Webhook node can supply **Raw Body** to the verifier. The verifier still needs to check the signature. Verify correct, altered and expired requests privately before enabling the signed path. The basic course uses Header Auth.
6. Inspect execution settings. Module 2 suppresses stored successful, failed and manual payloads to reduce retention of request headers. Use live node output in the editor for a controlled test. The receipt table stores minimal durable outcomes. The error workflow stores only approved metadata. Restrict access to workflow editing and execution screens. Screenshots, pinned data and exported workflow JSON need their own review. [Execution settings](https://docs.n8n.io/hosting/configuration/environment-variables/executions/) · [Webhook raw body](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)
7. Rotate a test header token. Disable delivery, replace the n8n credential and the sender secret, restart the affected sender process, and enable delivery. Check rejection of the old token and acceptance of a new `integration.test`. For a compromised platform credential, revoke it at Telegram or Discord, then select its replacement in the affected node. If the n8n encryption key is lost, use the protected matching backup or re-enter credentials in a fresh installation. Changing the key without migrating stored credentials can prevent decryption.

**Check your work.** Record the two authentication outcomes, the date of rotation and the secret names. If a token appears in an export, stop sharing that file, rotate the secret and produce a sanitized copy. [Webhook credentials](https://docs.n8n.io/integrations/builtin/credentials/webhook/) · [n8n security audit](https://docs.n8n.io/hosting/securing/security-audit/) · [Encryption key configuration](https://docs.n8n.io/hosting/configuration/configuration-examples/encryption-key/)

## 11. Back up n8n and rehearse a restore

**Objective.** Recover the workflow, its credentials and the deduplication ledger on a separate volume. You need module 2, your original owner login, Docker, GnuPG and sufficient encrypted storage. The following Bash commands assume the SQLite volume in module 2. Back up any external PostgreSQL ledger independently at the same maintenance point.

1. In the editor, open a learner-created workflow and select **Download** from its menu. Keep the original private. Make a **copy** for sharing. Remove pinned items, credentials references, private chat IDs, channel IDs, local hostnames, sample request headers, real execution URLs and any token-bearing URL. Inspect every node, including disabled nodes and expressions. A sanitized workflow can be imported through **Import from File**, then associated with newly created credentials. [Workflow export and import](https://docs.n8n.io/workflows/export-import/)
2. In `~/allsafe-n8n`, record the running n8n image and digest, Compose file and volume name. Put a protected copy of the encryption key in separate recovery storage. Keep the backup passphrase separately. Disable outbound delivery in Allsafe Ops, wait for in-progress workflow executions to finish, and review pending receipt rows before you stop n8n.
3. Stop the service and stream its complete volume contents straight into an encrypted archive. These commands assume a private terminal with a working GnuPG pinentry. Choose an unused archive name. Keep the original stopped container for the copy. If the pipeline fails, preserve the source volume, restart n8n and discard the incomplete archive after review. [Docker container copy](https://docs.docker.com/reference/cli/docker/container/cp/) · [Docker volumes](https://docs.docker.com/engine/storage/volumes/)

   ```bash
   cd ~/allsafe-n8n
   umask 077
   set -o pipefail
   stamp=$(date -u +%Y%m%dT%H%M%SZ)
   backup="n8n-$stamp.tar.gpg"
   instance=$(docker compose ps -q n8n)
   test -n "$instance" || exit 1
   docker compose stop n8n
   docker cp -a "$instance:/home/node/.n8n/." - |
     gpg --symmetric --cipher-algo AES256 --output "$backup"
   result=$?
   docker compose start n8n
   test "$result" -eq 0 || exit 1
   sha256sum "$backup" > "$backup.sha256"
   sha256sum -c "$backup.sha256"
   gpg --decrypt "$backup" | tar -tf - > /dev/null
   ```

4. Store the encrypted archive, checksum and deployment metadata in restricted backup storage. A full n8n volume can contain both encrypted credentials and local key material. The outer archive encryption protects that combined copy. A workflow export alone omits the credential store and ledger. Use an internal copy for the restore drill.
5. Restore to a **fresh** named volume. Use the `backup` and `stamp` from step 3 or set them to your selected archive and a new drill ID. Use the image tag that created the backup. The isolated temporary container uses the new volume. The two name checks prevent accidental reuse.

   ```bash
   cd ~/allsafe-n8n
   set -o pipefail
   drill="allsafe-n8n-restore-$stamp"
   volume="allsafe_n8n_restore_$stamp"
   image=docker.n8n.io/n8nio/n8n:2.49.8
   sha256sum -c "$backup.sha256" || exit 1
   if docker volume inspect "$volume" >/dev/null 2>&1; then exit 1; fi
   if docker container inspect "$drill" >/dev/null 2>&1; then exit 1; fi
   docker volume create "$volume"
   docker create --name "$drill" --network none \
     --mount "type=volume,src=$volume,dst=/home/node/.n8n" "$image"
   gpg --decrypt "$backup" | docker cp -a - "$drill:/home/node/.n8n" || exit 1
   docker run --rm --network none \
     --mount "type=volume,src=$volume,dst=/home/node/.n8n" \
     --mount "type=bind,src=$PWD/encryption.key,dst=/run/secrets/n8n_key,readonly" \
     -e N8N_ENCRYPTION_KEY_FILE=/run/secrets/n8n_key \
     "$image" unpublish:workflow --all
   ```

6. In a different private directory, copy `compose.yaml` and provide the original matching encryption key through the same protected mount. Use a **different project name**, loopback port (for example 5679), and the exact **restored volume name** from step 5. Verify those three settings with `docker compose config`. Keep outgoing routes blocked during inspection. Start the rehearsal service. All restored workflows should be unpublished.
7. Log in and inspect the workflow titles, expected intake node, saved credentials list, and the ledger row tested in module 9. Select a disposable practice credential and test its connection only when ready to allow private test traffic. If decryption fails, check the mounted key and version. Avoid plaintext credential export. Validate a restored workflow with a new isolated test destination before any planned cutover. For compromised credentials, revoke and replace them before resuming delivery.
8. Record which backup restored, what you checked, and the actual recovery time. Keep the production volume and its original workflows intact. Resume your selected original sender and confirm one new test receipt. [n8n Server CLI](https://docs.n8n.io/hosting/cli-commands/)

**Check your work.** Verify the archive checksum, a successful decrypt-and-list, a separate recovered volume, the original ledger entry and one controlled receipt. If a restored workflow starts sending unexpectedly, stop the rehearsal service and verify the chosen project, volume and publication state.

## 12. Practical assessment

**Objective.** Receive an authenticated incident and transform its JSON. Route critical incidents to Telegram. Route routine tickets to Discord. Handle a repeated event. You need a private practice instance, the two practice credentials, a durable ledger, and the prior modules' reference documents. Complete the tasks before opening the reference design below.

1. Create your own intake and choose an unused practice path. Keep Header Auth active. Prepare two separate synthetic ticket events based on module 5. Give each a new UUID. Set one incident to critical severity and P1 priority. Give the routine ticket another identifier. Keep every required ticket field. Also exercise the integration test event, which has a reference and omits ticket-specific fields. Use `python3 -c 'import uuid; print(uuid.uuid4())'` to create each event ID. Save the two envelopes in private JSON files under `~/allsafe-n8n`.
2. Build and publish the workflow. Send a real `integration.test` with the Allsafe Ops delivery worker. For the two synthetic branches, you may use the local practice sender below. It accepts a local JSON file, uses a fixed loopback destination, prompts for the test token and prints only the HTTP status. Edit **only the path literal** to match your isolated practice intake. Run it from `~/allsafe-n8n` on the Docker host. With signed intake, use your operator's approved signed test sender instead.

   ```bash
   python3 - routine.json <<'PY'
   import getpass, http.client, json, pathlib, sys
   raw = pathlib.Path(sys.argv[1]).read_bytes()
   json.loads(raw)
   conn = http.client.HTTPConnection("127.0.0.1", 5678, timeout=15)
   token = getpass.getpass("Practice header token: ")
   try:
       conn.request("POST", "/webhook/allsafe-assessment", raw,
                    {"Content-Type":"application/json", "X-Allsafe-Token":token})
       print("Webhook returned", conn.getresponse().status)
   finally:
       conn.close()
   PY
   ```

3. Run it with the critical event file. Then repeat the original routine file twice, including once after an n8n restart. For duplicate testing, leave its bytes and event ID unchanged. Finally send one event with an incorrect test token. Record the status without recording the token.
4. Verify the evidence below. Redact the credentials, chat IDs, endpoint tokens and message content outside the training case. Use actual delivery records for any claim about either platform.

   - [ ] One valid application test receipt shows the same ID at both ends.
   - [ ] One critical message reached the private Telegram chat with the correct ticket reference and status.
   - [ ] One routine message reached the intended Discord channel. The separate integration test item showed readable defaults for absent ticket fields.
   - [ ] The repeated event reached the webhook again. Its durable `sent` receipt prevented an additional message after restart.
   - [ ] A request with the incorrect token produced an authentication error and no message.
   - [ ] You can distinguish HTTP acknowledgement, ledger outcome and actual chat delivery.
   - [ ] You can recover an uncertain downstream result without changing a ticket or consuming training quota.

5. If a valid event reaches the wrong channel, inspect normalized values and exclusive IF/Switch rules. If a receipt disappears after restart, check the volume attachment. If both services are silent, first verify authenticated intake, then inspect the selected route, credential and chat permissions. Consult the actual service response code before retrying. [Webhook node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) · [Telegram Bot API](https://core.telegram.org/bots/api) · [Discord webhook response](https://docs.discord.com/developers/resources/webhook)

<details>
<summary>Reference design after your attempt</summary>

Use one authenticated Webhook, Edit Fields for normalization, and an IF for source and schema checks. Choose a single destination with the event type and severity. Look up the event-and-route pair. Claim a new pair, send its message, mark it sent, then acknowledge. A completed pair receives an acknowledgement with no additional send. Hold an uncertain pair for review. Compare the app outbox, receiver ledger and the actual message at the destination.

</details>

### Optional local credential rotation

For native services, set `ALLSAFE_OPS_WEBHOOK_TOKEN_FILE` to an absolute file path in a private directory. Give the web and worker service accounts access. Use a dedicated secret directory with restrictive operating-system permissions. This option takes precedence over ALLSAFE_OPS_WEBHOOK_TOKEN. In Integrations, enter a replacement token and select **Replace credential**. Configure the matching Header Auth credential manually in n8n. The worker reads the file on each delivery. Protect this file separately when backing up service secrets. If the container secret is read-only, rotate it through the deployment configuration.
