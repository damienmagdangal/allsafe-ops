# Allsafe Ops — Deployment and Administration Manual
Use Python 3.12, Docker Engine or Docker Desktop in Linux-container mode, and a browser. Allow one CPU and 256 MiB per Docker guest plus space for images, the application and the database. The Docker guest has no network. The web service listens on the loopback interface. Optional VirtualBox exercises need a separate offline template and more RAM and disk.

## Career update through Phase 20

The updates after Phase 9 use schema 14. They add no runtime dependencies or paid services.
Include the full placements and incidents packages, Linux lesson files and static assets. Reload cached pages after upgrading.
Keep all placement builders and the incident catalog outside the static directory.
Verify an existing pass, an unlocked lesson, a placement draft and the incident queue with the matching application build.
The Proxmox option remains a rehearsal. No live provider can be enabled by the commissioning worksheet.

Before rolling back, finish or cancel new simulations and check for held leases. Keep a verified encrypted backup.
An older build cannot interpret new module slugs or rotation state. Retain the matching application and data together.
Restore the pre-upgrade backup into a separate directory if an earlier build is necessary.
Keep the newer directory for recovery. Restoring the old copy alone omits later progress.
Do not delete new rows or rewrite the migration version.

## Phase 9 pathway update

Upgrade the web service and static assets together from Phase 8. Include `allsafe_ops/curriculum.lesson` in the application package.
The Dockerfile copies this file with the rest of the package. Keep it outside the public asset directory.
No new service, secret or database migration is required on schema 14.
Open **Explore pathways** and compare your passes with the course view.
To roll back this update, redeploy the previous schema 14 build and reload the browser.
Keep the data directory in place. See the [review](roadmap/curriculum-review.md) for maintenance checks.

## Learning pathways without a provider

All six pathways use the existing FastAPI web service, local accounts and SQLite database. A browser runs the simulations. You can study all six pathways without starting Docker, VirtualBox, the worker or n8n. You do not need Node.js for normal use.

On a fresh installation, use Python 3.12 from the repository root.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m allsafe_ops init
python -m allsafe_ops add-user analyst01 --role Learner
python -m allsafe_ops serve
```

Open http://127.0.0.1:8000/#linux/1 for Linux, http://127.0.0.1:8000/#network/1 for networking or http://127.0.0.1:8000/#sql/1 for SQL. Sign in with your learner account. For another port, use the port from your service configuration.

Deploy the complete `allsafe_ops` directory. Include both private curriculum directories in `allsafe_ops/linux` and `allsafe_ops/sql`, all migrations and the static modules. Serve only the existing static directory as browser assets. Never publish the private curriculum files. Refresh open browser tabs after upgrade.

The web service needs write access to its SQLite data directory. Cron previews use Python zoneinfo. Install the operating system time zone database or the Python tzdata package when IANA zones are unavailable. The existing backup must include the upgraded database. It now contains simulated terminal history and KMS drafts.

### Incident Simulator update

Back up with your previous release before running any new command. Use the [upgrade procedure](#upgrade-an-existing-installation).
[Incident coaching](incident-simulator/local-coaching.md) works offline. Optional local inference is off by default.
Use the test adapter with Compose. A local Ollama model requires an isolated native deployment.

Include migrations 010 through 014, the private `allsafe_ops/incidents` package and both `incidents.js` and `incidents.css`.
Serve only static assets. The default mock workflow uses no provider or external service.
Set `ALLSAFE_OPS_MOCK_DAILY` on the web service to change the 12-start default per account.
Use zero to disable new starts. See [mock operator notes](incident-simulator/mock-pilot.md#operator-notes).

Set `ALLSAFE_OPS_INCIDENT_WEIGHTS` on the web service to configure the seven assessment weights.
Use the [scoring rules](incident-simulator/assessment-rubric.md#configuration-and-storage). The default is `25,20,15,15,10,10,5`.
Only new tickets use the new weights. Refresh open browser tabs after deployment.

The [Proxmox rehearsal](incident-simulator/proxmox-rehearsal.md) is off by default.
Set `ALLSAFE_OPS_PVE_MOCK=1` for the web service and any worker.
Set `ALLSAFE_OPS_PVE_LEASE_MINUTES` to 5–120. The default is 120.
No Proxmox endpoint, credential, SSH key or VM is needed. Finish rehearsals before disabling this mode.

### Career readiness update

Back up before starting **any** command from the new release. Even the backup command applies pending migrations.
Use the previous version for the pre-upgrade backup. See [Upgrade an existing installation](#upgrade-an-existing-installation).
Keep the server, worker, browser assets and SQL proof targets on the same revision.
Include migration 014 and the private Python modules `career.py`, `briefs.py` and `portfolio.py`.
Include `career.js`, `portfolio.js` and the updated readiness, incident and application assets.
[Career and portfolio practice](learning/career-portfolio.md) requires no new dependency or account.
Refresh all open tabs. Retry any affected SQL failures after the refresh.
Keep the private `allsafe_ops/placements` package outside the static directory.
Include migration 009, `placements.js` and `placements.css`.
The [placement guide](learning/practical-placements.md) describes the checks. No provider, token or new runtime dependency is required.

### Artificial Intelligence update

Use the [existing installation upgrade steps](#upgrade-an-existing-installation). On the `work` branch, follow the [backup and Git commands below](#homelab-inventory-and-night-shift-update). Keep the current service account, data directory and `ALLSAFE_OPS_HOSTS`. Use the same startup command after the update. You do not need a new account.

Deploy the entire application together. Keep `ai.py`, `ai_experiments.py`, `ai.lesson` and `ai_projects.lesson` inside `allsafe_ops` outside the static directory. The service reads Python source for the downloads. Include the new browser files in `allsafe_ops/static`. The AI pathway uses the shared tables. The readiness pilot adds migration 008. Practical placements add migration 009. Mock incidents add migration 010. The rehearsal adds migration 011. Incident assessment adds migration 012. Local coaching adds migration 013. Project workbooks add migration 014.

Refresh the browser. Sign in and check **Operations Center** for six cards. Check an earlier score. Open `/#ai/1` and `/#ai/train`. In **Infrastructure Lab**, check the gap between **Competencies** and the first scenario. No provider setup, cloud credential, n8n installation or GPU configuration is necessary.

### Homelab Inventory and Night Shift update

Use the existing web service, account and SQLite data directory. This update adds no dependencies. The simulations need no worker, guest, n8n installation or access to your equipment.

For a clean Git checkout on the `work` branch, stop the web service and any worker. Keep your current environment settings. From the repository root, run these commands as the service account. Store the backup outside the checkout.

```bash
. .venv/bin/activate
python -m allsafe_ops backup "$HOME/allsafe-before-workspace.bin" && git pull --ff-only origin work
```

Enter a new backup passphrase when prompted. Stop if the backup fails. Choose a new filename if the archive already exists. For a deployment without Git, replace the application files after the backup.

Restart the web service with your existing host, port and `ALLSAFE_OPS_HOSTS` settings. Startup applies pending migrations through 014. Restart the worker if you use guest labs. Refresh open tabs. Sign in with your existing account.

1. Check a previous assessment in **Skill map** at `/#skills`.
2. Open `/#inventory`. Check that **Add asset** opens the editor. Select **Cancel**.
3. Open `/#shift`. Confirm that the briefing or your saved case appears.

See [Upgrade an existing installation](#upgrade-an-existing-installation) for rollback instructions.

### Proxmox VE Administration update

Follow [Upgrade an existing installation](#upgrade-an-existing-installation). Keep the same account, data directory and host allowlist. Deploy `allsafe_ops/proxmox.py`, `allsafe_ops/proxmox.lesson` and the updated static files together. The private lesson file contains answer keys. Never serve it as a static asset.

For a clean checkout on the `work` branch, run `git pull --ff-only origin work` after the backup. Restart the existing web service. Refresh the browser. Sign in and open `/#proxmox/1`. Confirm that the previous pathway scores still appear.

Allsafe Ops needs no Proxmox API token, SSH key, hypervisor upgrade or additional node. No new provider or worker is required.

### Homelab Engineering and workspace update

Use the existing web service. Deploy the complete checkout, including `allsafe_ops/homelab.lesson` and the static assets. Keep the lesson file outside the static directory. It contains assessment keys.

Follow the upgrade steps below. Keep your existing data directory, startup account and host allowlist. Restart the web service and refresh the browser. Verify all six cards and open http://127.0.0.1:8000/#homelab/1 on the server. Check that earlier pathway scores still appear. The drills never connect to your equipment.

For a private LAN, include the server IP in `ALLSAFE_OPS_HOSTS`. Use the server address without the port. Keep access restricted to trusted devices. Use HTTPS to protect credentials.

### Browser PostgreSQL

Use a browser with WebAssembly and module workers. Keep the files under `static/vendor` and `static/adops` together. The initial worker downloads about 16 MiB of data and WebAssembly. The mobile seed reduces record counts after startup. Serve `.wasm` as `application/wasm`. Preserve the application Content Security Policy when using a reverse proxy. Keep `sql/examples.json` and the lesson files outside the public assets.

No PostgreSQL service, external API, paid subscription or n8n setup is needed. For a separate lab, select **Download PostgreSQL lab** and follow the included README. Use only the dedicated training database and account. Keep that instance separate from Allsafe Ops.

#### Rebuild SQL assets after source changes

Use Node.js 24, npm, Python 3.12 and the installed application requirements. Run these commands at the repository root. The first build command also updates the shared vendor bundles.

```bash
npm ci
npm run assets
node scripts/adops.mjs
node scripts/sql_examples.mjs
PYTHONPATH=. .venv/bin/python scripts/sql_inventory.py
node --test tests/*tools.mjs
bash scripts/test_adops_lab.sh
```

The last command requires Docker and the PostgreSQL 17 image. It creates a temporary container with no external network access. Review generated changes before deployment. Keep the seed SQL, generated outputs, validated result digests and archive in the same release.

### Upgrade an existing installation

1. Finish any Proxmox rehearsals. Pause timed standard mock incidents. Finish or pause active Linux sessions. Stop the worker and web service. Follow [Backup and recovery](BACKUP_RECOVERY.md).
2. Keep the existing data directory and ALLSAFE_OPS_DATA setting. Back up the database with the previous release before switching versions.
3. Deploy the updated application files together. Start the new web service against the same database. Do not initialize another account.
4. Startup applies migrations in order. Migration 003 retains the original network table. Migration 004 adds pathway progress, assessment attempts and practice tickets. Migration 005 adds Linux lab state, the assessment method, assessment duration and the KMS draft link. Migration 006 adds private SQL practice records. Migration 007 adds private inventories and Night Shift records. Migration 008 adds assessment policies, sessions and skill evidence. Migration 009 adds practical placements. Migration 010 adds private mock incidents. Migration 011 adds the simulated guest, leases and action history. Migration 012 adds private incident assessments. Migration 013 adds local inference requests. Migration 014 adds portfolio workbooks. Startup accepts schema versions 0 through 14.
5. Verify a previous guest lab result. Open **Linux System Administration** and test the simulated terminal. Then open **Network Administration → Progress and Statistics**. Review any earlier networking records. Open **SQL Playground** and run `SELECT count(*) FROM advertisers`. Expect 18 on the clean seed. Open **Career readiness**. Verify earlier completions, assessment history and all eight role views. Open **Portfolio projects** and check for 15 briefs. Open **Practical placements**. Confirm that 40 work samples appear. Open **Incident Simulator** and check the queue. Restart the matching worker if you use guest labs.
6. To roll back, stop both processes. Restore the pre-upgrade backup in a fresh directory with the previous version. A release that supports only schema 13 cannot open schema 14. Keep the upgraded database separately. Reconcile any writes since the backup before switching back. Never lower the schema number manually.

The earlier nine-topic sequence has different objectives and prerequisites. The new pathway preserves its results separately. Every learner starts the new assessments at Topic 1.

The Linux lab image now pins Ubuntu libc6 and libc-bin to 2.39-0ubuntu8.13. Rebuild the image for Linux labs after you finish active sessions. All six learning pathways need only the web service. See [acceptance evidence](ACCEPTANCE_TESTS.md) for the build results.

## Install and start Linux labs
In Bash on Ubuntu, from the repository root, run these commands. Use an account authorized to manage the training Docker engine for the image build and worker. Keep the web service account outside the Docker group in a multi-user deployment.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
docker build -t allsafe-ops-lab:1 lab
python -m allsafe_ops init
python -m allsafe_ops add-user analyst01 --role Learner
python -m allsafe_ops serve
```

Open a second terminal at the same repository root. Activate the same environment and run the worker.

```bash
.venv/bin/python -m allsafe_ops worker
```

On Windows 11, in PowerShell from the repository root, use the equivalent commands. This host path requires manual verification.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
docker build -t allsafe-ops-lab:1 lab
.\.venv\Scripts\python.exe -m allsafe_ops init
.\.venv\Scripts\python.exe -m allsafe_ops add-user analyst01 --role Learner
.\.venv\Scripts\python.exe -m allsafe_ops serve
```

In a second PowerShell window in the same directory run `.\.venv\Scripts\python.exe -m allsafe_ops worker`. Windows Docker named-pipe transport requires the Docker SDK Windows dependencies.

1. Open http://127.0.0.1:8000/health and check for **ok**.
2. Sign in at http://127.0.0.1:8000. Wait for the worker heartbeat and **docker Ready** on the Operations Center.
3. Open Infrastructure Lab and start **Restore the shift handoff**. Follow the analyst handbook. Work through this incident before configuring optional services.
4. If the image is missing, build it in the Docker engine used by the worker. If the database looks empty, check that both services use the same absolute ALLSAFE_OPS_DATA directory. Its default is ./data relative to the process working directory.
5. Use Allsafe Automations to pause new sessions. Emergency stop also revokes terminal access and requests cleanup. Close active work and press Ctrl+C in each service terminal for normal shutdown.

## Docker Compose
From the repository root on Linux, use the following alternative. The named volume stores the database. Only the worker receives the socket. On rootless Docker set ALLSAFE_OPS_DOCKER_SOCKET to the actual Unix socket path.

```bash
export ALLSAFE_OPS_DOCKER_GID=$(stat -Lc %g "${ALLSAFE_OPS_DOCKER_SOCKET:-/var/run/docker.sock}")
docker build -t allsafe-ops-lab:1 lab
docker compose build
docker compose run --rm --no-deps web init
docker compose run --rm --no-deps web add-user analyst01 --role Learner
docker compose up -d
docker compose logs worker
```

Run `docker compose down` to stop the services while retaining records. Verify a backup before an update. Stop both services, install the reviewed version, initialize the database to run migrations, then restart both services. To uninstall, stop both services and retain the data directory or named volume and backup archive.

- Enroll a VirtualBox host. [VirtualBox enrollment](VIRTUALBOX.md)
- Back up or restore data. [Backup and recovery](BACKUP_RECOVERY.md)
- Set service permissions. [Security](SECURITY.md)
- Run a practice shift. [Analyst handbook](USER_GUIDE.md)
- Set up optional notifications by hand. [n8n course](N8N_INTEGRATION.md)


If your Docker builder uses a TLS-inspecting proxy, supply the approved CA bundle as a temporary build secret. From Bash on Ubuntu:

```bash
docker build --secret id=pip_ca,src=/etc/ssl/certs/ca-certificates.crt -t allsafe-ops-web -t allsafe-ops-worker .
docker compose up -d --no-build
```

Set up the first account as described above. The build secret stays outside the image. Port 8000 must be free. An existing installation can select another port with the native serve command.

For the 29 November image update, rebuild both the Docker training guest and the web/worker images before starting a new shift. The build needs access to the distributions' signed APT repositories to install the pinned security updates. Runtime Docker labs continue to use isolated networking.
