# Security and operational boundaries
Use a dedicated training host. Run the web service without a Docker socket or hypervisor credentials. The worker holds provider access. Both processes trust the database directory and its operating-system owner. A database writer is a trusted operator. Keep this directory off shared drives and network filesystems.

Application passwords use scrypt with individual random salts. Browser sessions expire after eight hours. The cookie is HttpOnly and SameSite Strict. Changes require a session-specific CSRF token. The terminal checks the Origin, assigned analyst, active session and run state. Its worker grant expires in eight seconds and is consumed once. Closing a session revokes terminal access. Guest command output is streamed and is not automatically recorded. Review evidence manually before saving it. Redaction cannot identify every secret.

The Linux pathway uses a separate simulated terminal. It reads and writes synthetic files inside the learner’s SQLite record. It keeps the last 60 commands and up to 4,096 output characters per command. Never enter real credentials, sensitive data or production logs. Reset removes the current simulated machine. It leaves previous backups, saved KMS articles and ticket notes intact.

The browser runs the Bash exercises with a limited interpreter. No exercise sends command text to the operating system. The API checks prerequisites before it accepts a simulated terminal command for a lesson. Keep private curriculum files outside the static directory.

Docker guests have no network or bind mounts. They use a read-only image and bounded tmpfs mounts. The Docker provider sets CPU, memory, and PID limits. It restricts guest capabilities. A guest root account can change exercise fixtures. Assessment measures lab state and is suitable for practice, not high-stakes certification. Private handlers, grading fixtures and root causes live outside static routes. An operator with source access can inspect them.

When a worker stops during an operation, recovery holds the reservation. Inspect the worker and its owned guest. Clear the emergency stop, then select Recover lab as administrator. Recovery of a ticket rebuilds its guest. Stop the worker before external host maintenance. Never reuse an unrelated VM as a template.

The operator pins the webhook URL and IP address. The sender connects to the approved IP and verifies TLS identity for HTTPS. It refuses redirects. The worker logs status rather than headers or bodies. Keep shared secrets in a protected service environment. For LAN deployment, terminate TLS at a trusted local reverse proxy. Configure the approved hostname, secure cookies, and external origin handling. Test sign-in and WebSocket origin validation before you enable access. The supported quick start uses loopback.

The frontend lockfile and bundled library license inventory are included. The development audit identified low-severity advisories in esbuild and the transitive math dependency. Updating esbuild to 0.28.2 and pinning KaTeX 0.18.2 cleared all findings reported by npm audit. Recheck advisories before distributing a release.

A native operator can allow credential rotation by provisioning a dedicated private directory and setting ALLSAFE_OPS_WEBHOOK_TOKEN_FILE. The application replaces the file atomically with owner-only permissions on POSIX. Both services must run as the same credential owner or have equivalent operating-system access. On Windows, restrict the directory ACL. The secret stays outside SQLite and the application backup.

## Distribution package review, 29 November 2026
Trivy 0.76.2 scanned exported Linux amd64 Docker images. The vulnerability database was updated at 01:03:49 UTC on 29 November 2026. The scan counted findings per installed package and advisory. A single advisory may apply to several binary packages.

| Image after rebuild | Packages | Findings before → after | Remaining severities | Findings with a listed fix |
|---|---:|---:|---|---:|
| Ubuntu 24.04 training guest | 92 | 35 → 23 | 18 medium, 5 low | 0 |
| Debian 13 application image shared by web and worker | 87 | 229 → 226 | 53 high, 79 medium, 81 low, 13 unknown | 0 |

The build applies vendor packages through the signed APT repositories. The November guest used libc6 and libc-bin 2.39-0ubuntu8.12. The network pathway update pins both to 2.39-0ubuntu8.13. The scan above predates this rebuild. The application pins libzstd1 to 1.5.7+dfsg-1+deb13u1 and passwd and login.defs to 1:4.17.4-2+deb13u1. Rebuild the relevant images to pick up these updates. If a repository retires a pinned package, review the replacement version, rebuild and rescan.

The 23 guest findings represent 14 unique advisory identifiers. The 226 application findings represent 100 unique identifiers. Debian lists 182 package findings as affected and 44 as fix deferred. High findings include util-linux binary packages, SQLite and OpenSSL. Keep them in release risk review and repeat the scans as vendor fixes become available. The application uses SQLite directly, and the worker uses TLS for HTTPS delivery. The scan identifies findings in installed packages. Runtime exploitability needs separate review.

For reproduction, build the two images, export each with docker save, and scan the archive with a trusted Trivy binary. The reviewed scanner image digest was sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb.

```bash
docker save -o /tmp/allsafe-lab.tar allsafe-ops-lab:1
trivy image --input /tmp/allsafe-lab.tar --scanners vuln --pkg-types os --format json > /tmp/allsafe-lab-scan.json
docker save -o /tmp/allsafe-web.tar allsafe-ops-web
trivy image --input /tmp/allsafe-web.tar --scanners vuln --pkg-types os --format json > /tmp/allsafe-web-scan.json
```

The Windows CPython 3.12 x64 runtime lock resolved to 25 distributions. All 25 wheels downloaded, including pywin32 311. pip-audit on that explicit list reported zero known advisories. An actual Windows installation, named-pipe login to the Docker engine and VirtualBox execution still require a Windows host.

## Browser database training

- Use synthetic data only. The SQL editor runs in a browser worker. It has no connection to SQLite or a production database.
- Allsafe Ops stores query text, practice edits, mock interview responses, notes and assessment records for the signed-in learner. Include the SQLite data directory in protected backups.
- The worker uses local WebAssembly assets. Only its script response permits WebAssembly compilation. The service does not accept SQL for execution.
- The worker limits each query to five seconds after startup. It limits results and disposable edits to 600 rows. Large intermediate results can still consume browser memory. Reset the database to discard saved edits.
- The browser contains the drill solutions and generates result evidence. A modified client could submit matching evidence without solving the task. Pathway results cannot certify independent work.
- Import the downloadable package only into a separate disposable database. Its reset script checks the account and database before replacing training tables.

## Incident Simulator

The [mock API](../allsafe_ops/incidents/__init__.py) scopes every ticket, draft, submission and timeline to the authenticated owner.
Administrators can stop all mocks. The incident API does not let administrators read another account's report.
The generic audit records contain state names and opaque incident IDs. The private timeline also contains synthetic observations.
No mock enters the delivery outbox, guest provider queue, knowledge base or legacy guest assessment export.
An owner can request a separate [case study](learning/career-portfolio.md#export-safely) only after report validation, review and cleanup.

The server holds active configuration in a separate SQLite table. Protect database files and backups as private training material.
The public response models omit unrequested hints, hidden changes and ground truth before disclosure.
A submitted report cannot declare a pass. The observer checks the model using fresh synthetic requests.
The simulation accepts only enumerated changes. No incident route can run shell commands or connect to Proxmox.
The optional [coaching adapter](incident-simulator/local-coaching.md) uses a fixed loopback address for Ollama.
Operators must disable cloud access and restrict outbound traffic. The local model service has no built-in authentication.
Only structured training indicators and approved choices enter the prompt. No report text or credentials reach the model.
The server validates returned choices and renders reviewed text. Keep the private request ledger with the protected database.

The assessment service reads server-recorded facts and the frozen report. The browser cannot set a score or self-award credit.
Keep private probe facts, scoring records and backups outside static assets.
The learner receives score details only after review and cleanup. Failed attempts remain blind during retries.
An incident score cannot grant live competency credit.

The [Proxmox rehearsal](incident-simulator/proxmox-rehearsal.md) uses synthetic policy and agent replies.
It cannot attest to real isolation, access rights or physical capacity.
The browser cannot supply an endpoint, enrollment, shell input or token. Inventory records cannot enroll a guest.
Only administrators can simulate outages and recover leases. Their requests require a current generation, revision and CSRF token.
The emergency stop blocks cleanup until an operator clears it. A failed identity check blocks even a simulated power change.
Use the separate [isolation plan](incident-simulator/lab-isolation.md) for future commissioning.

## Practical placements

Use synthetic details in the workspace. The signed-in owner can save a draft, test a change or submit a result.
The web service checks the session, CSRF token, owner and revision on updates. Administrators get no cross-account access through these routes.
The [checkers](../allsafe_ops/placements/checks.py) evaluate bounded input in memory. They never run learner text as shell commands or SQL.
The server creates the small archives itself. It reads archive data in memory and accepts no uploaded files.

Keep the seed, grading logic and reference answers on the server. The active response includes only requested hints.
Testing returns observations. A closed attempt includes the solution.
The application clears the draft on closure. Earlier backups can contain draft text.
The audit events identify the operation and attempt. They omit the submitted work and note.
Markdown downloads contain verified synthetic facts. They exclude free text, account details and internal IDs.
The grader cannot detect outside assistance or judge prose quality. Treat independent status as a record of in-app help.

## Inventory and handover data

Use synthetic labels and notes. An inventory can describe internal infrastructure. Protect JSON downloads and include the SQLite data directory in your backup plan. The app treats addresses as text. It never scans the network or starts a remote session from the inventory.

Only the signed-in learner can retrieve their inventory and case history through the application. The KMS keeps new recovery and handover articles private until publication. Review each draft for sensitive details before publishing. A handover remains in shift history after you delete the KMS draft.

## Portfolio privacy

Only the authenticated owner can read and save workbooks. Writes require CSRF and the current revision.
Treat workbook prose as private data. Use synthetic examples. Keep the database and backups outside public directories.
The server builds Markdown from reviewed text, selected options and numeric results.
It omits learner prose, raw events, account details, attachments and reference commands.
Review the exact preview before download. There is no publishing endpoint.
A learner can self-report a completed project. This cannot create verified evidence or alter a scorecard.
