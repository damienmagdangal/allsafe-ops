# Disposable lab isolation and resource plan

[Architecture](../architecture/incident-simulator.md) · [Existing security rules](../SECURITY.md) · [Scenario specification](scenario-specification.md)

**Phase 4 status** — The [Proxmox rehearsal](proxmox-rehearsal.md) tests a subset of these rules against synthetic data.
The live architecture below remains a proposal. No Proxmox connection, guest operation or network change occurred.
Default all new live features off. If an operator cannot establish isolation, run the mock.

## Existing constraints

[AGENTS.md](../../AGENTS.md) requires synthetic records and prohibits attaching to an existing user VM.
Changed handlers need source review and a real guest test.
[compose.yaml](../../compose.yaml) gives the worker the Docker socket. It leaves the web service without that socket.
Treat the worker as privileged. Do not place it on the Proxmox host or an engine running family services.
[DockerLab](../../allsafe_ops/providers.py) uses a run label, no network, read-only root, limited capabilities and bounded tmpfs.
It sets 0.75 CPU, 256 MiB memory, 96 PIDs and a 25-second script timeout.
VirtualBox checks an approved template, clone UUID and path. It sets a private internal network, one CPU and capped memory.
These are implementation precedents. The Proxmox course in [proxmox.py](../../allsafe_ops/proxmox.py) uses recordings.
The [inventory API](../../allsafe_ops/inventory.py) describes assets. Never use imported items as an enrollment source.

## Proposed trust zones

~~~mermaid
flowchart LR
  Learner[Authenticated learner] -->|HTTPS| Web[Allsafe web]
  Learner -->|Short lived SSH| Relay[Training access gateway]
  Web --> Store[(Private local records)]
  Worker[Dedicated worker] --> Store
  Worker -->|Pinned TLS and scoped token| PVE[Management API]
  Worker -->|Mutual TLS| Agent[Reviewed lab agent]
  Relay -->|Assigned guest only| Guest[Disposable QEMU VM]
  Observer[Independent observer] -->|Synthetic client path| Guest
  Agent --- Guest
  Guest --> Fixture[Guest local app and test data]
~~~

No line to a family network is intentional. The gateway proxies an assigned connection. It never routes learner traffic.
The worker initiates control traffic. The guest cannot initiate a connection to the worker, API, family LAN or internet.
Keep the private scenario and scoring store outside the guest.
The observer uses a separately controlled process and synthetic identities. It receives no lifecycle token.

### Enrollment and rights

1. A human operator prepares a dedicated, offline training template and a **new disposable QEMU clone**.
   Do this only in a later authorized commissioning exercise. Never enroll an existing workload, LXC or host.
   Keep templates, credentials, disks and backup media separate from family workloads.
2. Record the approved endpoint certificate authority, cluster identity, node, dedicated pool, VMID, immutable enrollment generation,
   guest UUID, allowed MAC, storage and disk IDs, image version, network policy digest, resource limits and approved clean snapshot.
   Bind the agent certificate and a fresh per-run challenge to that registration. A name, tag, IP or VMID alone is inadequate.
3. Start with an operator-created standby clone and offline clean snapshot. Each lease starts and finishes with verified rollback.
   Generate fresh guest access keys per lease, outside the snapshot. Never reuse an active session restored from memory.
   Design one-use creation and destruction as a later, separately authorized provisioning role.
4. Use a dedicated privilege-separated expiring API token, restricted to the exact training VM path with a dedicated service account.
   Proposed privileges are VM.Audit, VM.PowerMgmt and VM.Snapshot.Rollback where required.
   Test effective rights against the exact installed API and storage. A broad role or cluster-root ACL fails commissioning.
   If an endpoint requires excessive rights, pre-stage that operation offline or keep the provider disabled.
5. Exclude host shell, unrestricted guest-agent execution, VM console, clone, allocation, disk changes, networking, migration and permission administration.
   A separate operator controls changes to the approved snapshot. The worker may reference only that snapshot.
   Restrict the API client to reviewed endpoint templates and allowed verbs. Verify task completion by provider task ID.
6. Store token material and gateway keys only in protected service credentials outside the repository, SQLite and environment examples.
   Rotate, revoke and test denial before enabling live work. Do not pass an API token to the browser, guest, notification sender or model.

The [official Proxmox access guide](https://github.com/proxmox/pve-docs/blob/master/pveum.adoc) documents privileges and token separation.
The effective set depends on both user and token ACLs. The proposed minimum has no live verification.
If the worker cannot verify the complete policy with scoped reads, require a fresh trusted operator attestation or deny the request.

### Enforcement before every operation

- Resolve the enrollment from a server-owned opaque lease. Lock the guest and compare the current fencing generation.
  Re-read identity, QEMU type, network, disk, snapshot and policy. Require exact matches before read-sensitive or mutating guest actions.
  Check the enrolled agent at each online operation. For offline lifecycle operations require provider identity and trusted offline metadata.
  An unavailable agent cannot justify a guest action.
- A separate virtual switch has no physical uplink, host IP, default gateway, DNS forwarding, NAT or bridge to family networks.
  Deny extra adapters, VLAN trunks, shared mounts, passthrough, host folders, arbitrary media and production storage.
  Use a preconfigured gateway with fixed proxy destinations and IP forwarding disabled.
- Enforce IPv4 and IPv6 policy outside guest control, including link-local paths and management endpoints.
  Permit only gateway-to-assigned-SSH, observer-to-test-service and worker-to-agent with scoped return traffic.
  Keep DNS, TLS test roots, packages, time sources and application dependencies local to the lab.
  No upstream downloads, family Pi-hole, pfSense changes or home monitoring integrations.
- Verify both positive and negative controls before readiness. Use approved synthetic canary endpoints and policy evaluation.
  Never test denial by contacting family services. Unknown routes or inconsistent controls stop admission.
- The agent uses fixed operation IDs, declared fixture paths, bounded files, expected preconditions and replay protection.
  Reject shell text, file paths supplied by a model, device access, command forwarding and unknown parameters.
  Administrative rights stay inside the disposable guest. No generic Proxmox guest command interface.
- Recheck the global stop and lease before each step. After every operation compare identity and expected state.
  If identity changes, revoke gateway access and quarantine the lease. Never stop, reset or delete the new occupant.

## Access, evidence and privacy

Prefer external SSH through the dedicated gateway for the first real VM pilot.
Issue a short-lived SSH certificate for one account, one assignment and one pinned guest host identity.
Block forwarding, tunnels, agent forwarding and unrelated targets. Revoke on logout, submission, timeout, lease change and emergency stop.
Terminate established streams too. A short credential lifetime cannot close an existing session.
Use a restricted training account with reviewed administrative actions. Treat a guest accessible as root as untrusted.

Keep the current [WebSocket terminal](../../allsafe_ops/api.py) for existing guest runs.
[worker.terminal](../../allsafe_ops/worker.py) redeems a single-use grant, monitors the session and enforces idle limits.
The browser terminal is a good optional later adapter. Its current grants join legacy runs.
Add a distinct incident-scoped grant and lease check. Require origin, owner, session and state at redemption and while connected.
Use authenticated encrypted transport across trust zones. Do not expose the worker WebSocket or host terminal.

Default recording off. Prefer structured learner-selected command summaries.
If enabled later, obtain explicit opt-in, show a persistent indicator and permit pause and deletion.
Redact before persistence. Discard uncertain lines, pasted secrets and unnecessary output.
Encrypt retained content, restrict it to the owner and explicitly assigned reviewer, and audit access.
Suggested retention is seven days with immediate deletion on request. Purge derived copies and exclude raw recordings from backups and exports.
Run metadata and a non-sensitive deletion event may remain. Explain backup retention for ordinary reports separately.

## Proposed M70q planning envelope

The user reports 32 GB RAM, 512 GB NVMe and a 1 TB secondary HDD. CPU SKU, current utilization,
storage layout, snapshots, thermal limits and free space are unknown. These are estimates to measure during a later pilot.

| Allocation | vCPU | RAM budget | Disk budget |
|---|---:|---:|---:|
| Web, worker, gateway and observer combined, preferably outside the family server | 1–2 | 1–2 GiB | 4–8 GiB with evidence retention |
| One basic disposable training VM | 2 | 2 GiB | 16 GiB guest maximum |
| One Compose and database VM instead of the basic guest | 2 | 4 GiB | 24 GiB guest maximum |
| Offline template and rollback headroom for one guest | 0 | 0 | Allow another 24 GiB template plus 24 GiB for changes |
| Local language model | 0 | 0 | Disabled. Size separately on another device if needed. |

With all control components co-located, budget up to four virtual CPUs, 6 GiB RAM and 80 GiB disk for the larger pilot.
This includes one template, one guest, one change allowance and 8 GiB for control data. Thin provisioning does not guarantee free space.
Keep at least 8 GiB uncommitted after measured peak family and host demand plus the proposed allocation.
For example, 18 GiB measured peak plus 6 GiB leaves 8 GiB on a nominal 32 GiB host.
Use actual usable memory in admission. Count cache and ZFS needs. Reject if free memory, thin-pool metadata, I/O or storage margin is unknown.
Reserve at least 20% free on the target store after projected growth. Do not count the HDD without explicit free-space evidence.
Use one guest, bounded I/O, one active lifecycle action and no memory overcommit. Never train on the host filesystem.
Prefer an isolated training host. A shared chassis cannot guarantee family availability through host or storage failure.
If this residual risk is unacceptable, keep Proxmox disabled and use an independent machine.

## Failure policy and commissioning tests

- Proposed starting limits are 5 seconds per health probe, 30 seconds per fixture action, 180 seconds per boot and 300 seconds per restore.
  Use a 10-minute terminal idle timeout, 15-minute renewable access and a two-hour guest lease with explicit extension.
  Timed assessment duration is a separate policy. Break long assignments into checkpoints.
- On interruption, release access, retain the reservation and check the provider task before any replay.
  Persist the last heartbeat, elapsed active time, revision and cleanup debt. A powered-off server cannot deliver an immediate rollback.
  Require reconciliation before re-admission. Use no automated wake, always-on schedules or external cloud fallback.
- On emergency stop, close streams and reject new work. Isolate a verified guest through approved controls.
  If control is lost, leave an operator alert. Acknowledge recovery explicitly before resuming.
- Automatic cleanup restores the approved offline baseline. Remove transient credentials, verify identity, application baseline,
  control files and network policy, then power off and release. If any step is uncertain, retain the lock.
- Before live use, verify denied operations for wrong UUID, stale generation, reused VMID, LXC, extra NIC, host path, unrelated disk,
  unapproved snapshot, over-budget request and expired token. Rehearse interrupted restore, stale worker and orphan cleanup on a mock first.
  Commission only a later approved disposable guest. Capture resource measurements, baseline, symptom, alternate repair and cleanup evidence.

## Offline commissioning worksheet

The [worksheet checker](../../scripts/commissioning.py) is an offline review aid. It cannot reach Proxmox or authorize operations.
Run from the repository root with the application dependencies installed. Keep working files outside the checkout.

```bash
python -m scripts.commissioning --template
python -m scripts.commissioning < /path/to/redacted-review.json
```

Use a timezone-aware ISO timestamp. Leave any check without operator evidence false.
The checker lists unresolved checks and returns a failing exit code for an incomplete worksheet.
It accepts only the listed fields. Never include credentials, endpoint names, MAC addresses, real inventories or client data.
The one-day freshness interval is a review recommendation. Repeat the checks after any change.
Capacity uses the rehearsal reserve. Retain at least 12 GiB of available memory.
After allocating 56 GiB for the guest, image, recovery growth and overhead, retain 20 percent of the store.
Use current free space on the chosen training store. Installed capacity cannot prove that these resources are available.

A complete worksheet is a human attestation only. The script always reports live access as false.
Keep the approved commissioning record separately. Do not infer permission to contact a host from this output.
Live integration still needs a separate isolated test environment, verified agent and observer, scoped transport and explicit authorization.
