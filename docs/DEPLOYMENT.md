# Allsafe Ops — Deployment and Administration Manual
Use Python 3.12, Docker Engine or Docker Desktop in Linux-container mode, and a browser. Allow one CPU and 256 MiB per Docker guest plus space for images, the application and the database. The Docker guest has no network. The web service listens on the loopback interface. Optional VirtualBox exercises need a separate offline template and more RAM and disk.

## Install and start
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
