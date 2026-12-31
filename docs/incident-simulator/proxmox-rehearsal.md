# Proxmox rehearsal

Use this optional mode to practice an incident on one simulated QEMU guest.
All state stays in SQLite. The adapter has no network transport, SSH access, API credentials or paid dependency.
No resource is allocated on the M70q. No check in this mode measures a physical host.

## Start a session

1. [Back up with the previous release](../DEPLOYMENT.md#upgrade-an-existing-installation) before running any new command on an existing installation.
2. Use the [local web service](../DEPLOYMENT.md#learning-pathways-without-a-provider) with an existing training account.
   For a local Bash session, start the service with the following command.

   ```bash
   ALLSAFE_OPS_PVE_MOCK=1 ALLSAFE_OPS_PVE_LEASE_MINUTES=120 python -m allsafe_ops serve
   ```

3. Open **Incident Simulator**. Select **Environment → Proxmox rehearsal**. Check the lease duration before you start.
4. Select **Start incident**. Open **Recent lab operations** to check the preparation steps.
   Use the [incident workflow](mock-pilot.md) to accept, investigate and submit the ticket.
5. Finish the review or cancel the incident. Check for **Released** in the incident history.
   This confirms that the model passed its cleanup checks.

The default environment is **Standard mock**. Only the exact flag value `1` enables the rehearsal.
For an existing Compose installation, set both variables in the Compose environment. Apply them to web and worker together.
The web service alone supports all rehearsal actions. No Docker socket or worker is required for this mode.
Finish outstanding rehearsals before disabling the flag. Re-enable it to recover a held reservation.

### Two time limits

The lease starts during preparation. It lasts 120 minutes by default. Choose an integer from 5 through 120.
An invalid duration blocks new reservations. Existing deadlines stay fixed.
The lease includes reading time, pauses, simulated outages and server downtime. It also applies to untimed tickets.

The optional exercise timer counts investigation time. A simulated outage pauses this timer.
Pause manually before shutting down the web service. An unexpected server shutdown does not simulate an outage.
The next relevant request checks the deadline. An enabled worker also checks during its housekeeping cycle.
No cleanup runs while both services are off.

## Rehearse an outage

The administrator controls affect the shared model. Agree on a time with the active learner first.

1. Accept a ticket. Save a short synthetic draft. Return to the queue.
2. As an administrator, select **Simulate outage** and confirm. Refresh the ticket.
3. Check for **Paused offline**. Record the active time. Save another draft while the web service is available.
   Probes, changes and submissions remain locked.
4. Select **Reconnect model** in the administrator queue. Refresh the ticket.
   The server checks the lease, identity, agent reply and saved model fingerprint.
5. Check the saved draft and elapsed time. Select **Resume investigation**.
   Other states, including an unaccepted ticket, return to their previous state.

A reservation stays exclusive until the model passes cleanup. Another account can still use the standard mock.
Both modes share one open incident per account and the daily [mock allowance](mock-pilot.md#operator-notes).

## Recover a reservation

| Observation | Operator action |
|---|---|
| Offline | Reconnect the model. An expired or cancelled reservation needs recovery. |
| Emergency stop active | Keep the stop active until the operator has reviewed all affected labs. Clear it through the existing automation control. |
| Recovery required | Check the recent operations. Select **Verify and recover** when the simulated guest is online. This closes the held incident. |
| Blocked or repeated failure | Keep the reservation. Check the matching application version and synthetic enrollment. Preserve a backup for investigation. |
| Stale control or ticket | Refresh and inspect the current state before acting again. |

Never clear a lease with SQL or change the enrollment to match an unknown guest.
An emergency stop blocks simulated mutations, including cleanup. It also affects the existing guest workflows.
Use **Cancel incident** to end one exercise. Cancellation during an outage retains the reservation.

An encrypted backup puts an open rehearsal into recovery on the backup copy alone.
The original session continues. After restore, recover the copy before starting a new rehearsal.
The saved draft and previous submissions remain available. Recovery discards the working model.
For release rollback, restore the pre-upgrade backup with the previous code in a fresh data directory.

## What the model checks

The [adapter](../../allsafe_ops/incidents/pve.py) uses a local API double with normalized synthetic records.
It models selected Proxmox operations. It cannot speak the live wire protocol.

| Stage | Required result |
|---|---|
| Admission | Exact QEMU enrollment, approved snapshot, scoped rights, expected network policy, healthy storage and enough free capacity |
| Reservation | One unreleased lease with an incident ID, increasing generation and fixed deadline |
| Preparation | Powered-off rollback to the approved baseline, boot, matching task IDs and a fresh agent challenge |
| Fault | Healthy original fixture, approved plan and independent reproduction of the intended symptoms before ticket issue |
| Investigation | Current generation, unchanged identity and checkpoint, active access and matching revision |
| Cleanup | Revoke access, stop if running, restore, boot, verify the clean application, stop and check power before release |

The enrollment fixes the node, pool, VMID, UUID, image, disk, adapter, snapshot and agent identity.
The policy rejects LXCs, extra devices, uplinks, forwarding and outbound IPv4 or IPv6 access.
Synthetic checks cover gateway, observer and worker access plus denial of management, LAN and internet traffic.
No test sends traffic to those destinations.

The basic guest profile fixes two vCPUs, 2 GiB RAM, a 16 GiB disk and 20 MiB/s disk throughput.
Admission requires 12 GiB free RAM. This covers the guest, 2 GiB for control services and 8 GiB spare.
The store must retain 20% free after 56 GiB of projected use.
This allows three 16 GiB allocations for guest, template and changes, plus 8 GiB for control data.

Only start, stop and rollback to the named snapshot can change simulated provider state.
The adapter checks elapsed time after local calls. Limits are five seconds for guards and 30 seconds for faults and stops.
Boot allows 180 seconds. Rollback allows 300 seconds.
An unknown task result or failed check retains the reservation. A failed post-check reverses an uncommitted learner change.
These checks model time budgets. A live transport would need enforced I/O deadlines and durable asynchronous task reconciliation.

## Storage and API

[Migration 011](../../allsafe_ops/migrations/011_lab.sql) assigns existing incidents to `mock`.
It adds `lab_device`, `lab_leases` and an append-only `lab_actions` log.
The [lease service](../../allsafe_ops/incidents/lab.py) stores the seed and checkpoint privately until release.
One transaction covers each simulated action. On interruption, SQLite rolls back incomplete changes.
After restart, reload the ticket before retrying. A restored backup always requires separate recovery for an outstanding lease.

Use the [incident HTTP contract](mock-pilot.md#http-contract) with `"mode":"pve_mock"`.
The normal start key, CSRF and ticket revision rules apply. No request can select a VMID, address or command.

| Route | Contract |
|---|---|
| GET `/api/incidents/options` | The `rehearsal` flag indicates whether the feature is enabled. |
| GET `/api/lab/health` | Authenticated users receive availability, reservation status, duration and `live: false`. Only administrators receive operator fields. |
| POST `/api/admin/lab/actions` | Administrators send `action`, `generation` and `revision` with CSRF protection. Use the latest operator values. |
| GET `/api/incidents/{id}` | The owner receives the deadline, lease state, last 12 operations and draft availability. |

The operator actions are `disconnect`, `reconnect` and `recover`.
A stale control returns 412. A conflicting reservation returns 409. Disabled starts return 503.
Inspect the returned state after every operation. An accepted recovery request can still leave the slot reserved.
No response includes provider tasks, credentials, checkpoints or the private fixture.

## Scope of the evidence

[Rehearsal tests](../../tests/test_lab_rehearsal.py) exercise the contract with synthetic records.
[Browser tests](../../tests/test_navigation_browser.py) cover the learner and operator controls.
The three existing mock faults remain the only supported incident types. Results grant no live skill credit.

A real provider needs a separate [commissioning review](lab-isolation.md#failure-policy-and-commissioning-tests).
That work includes a scoped API identity, verified isolation, a dedicated disposable guest and independent observation.
It also requires an authenticated guest agent, an SSH gateway, real resource measurements and interrupted task tests.
No environment setting in this release enables a live Proxmox connection.
