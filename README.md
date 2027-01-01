# Allsafe Ops

Allsafe Ops is an unofficial training environment for Linux, networking, database support, Proxmox VE, homelab engineering and artificial intelligence. Learners work in the fictional Infrastructure Operations department at Allsafe Cybersecurity. It has no affiliation with a television production or real organization.

Run a local Service Desk shift. Investigate an isolated Linux guest and validate its state. Publish the incident report. The control plane uses FastAPI and SQLite. Docker and VirtualBox run separately from the web service. AI, hosted accounts and n8n are optional.

Start with [Deployment](docs/DEPLOYMENT.md), [Analyst handbook](docs/USER_GUIDE.md), [acceptance evidence](docs/ACCEPTANCE_TESTS.md) and [implementation status](IMPLEMENTATION_STATUS.md). See [upstream evaluation](docs/UPSTREAM_EVALUATION.md), [architecture](docs/ARCHITECTURE.md), [security](docs/SECURITY.md), [backup and recovery](docs/BACKUP_RECOVERY.md) and the [n8n course](docs/N8N_INTEGRATION.md).

## Explore learning pathways

Open **Operations Center → Explore pathways** to find lessons by work goal.
The [15 pathways and optional AI track](docs/learning/pathway-catalog.md) reuse your existing course progress.
See the [unit review](docs/learning/unit-audit.md) and [delivery record](docs/roadmap/delivery.md).

## Check career readiness

Open [Career readiness](docs/learning/career-portfolio.md) to compare verified evidence with eight infrastructure roles.
Review incident performance, practice a technical interview and choose one of 15 client assignments.
Use **Portfolio projects** to save workbooks and download private Markdown summaries.
Select [Practical placements](docs/learning/practical-placements.md) for 40 randomized offline work samples.
They cover the 38 role targets and two additional skills. Readiness measures training evidence only.
Rehearse a PHP or USD proposal inside a portfolio project. Only your saved scope retains the appended proposal.
Each exercise works without a guest. Save a draft, return for a different variant and download a verified training handover.
[Back up with the previous release](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before upgrading to schema 14.

## Investigate a mock incident

Open **Incident Simulator → Start incident** to investigate a private ticket without a running lab.
Select **Full rotation** under Category for 30 synthetic cases. Use the original exercises for familiar practice.
The [mock guide](docs/incident-simulator/mock-pilot.md) covers probes, evidence, persistent changes, report submission and review.
The [100-point assessment](docs/incident-simulator/assessment-rubric.md) checks your diagnosis against recorded observations.
Open a completed review to inspect earned points and missing evidence. Simulation scores do not raise live skill levels.

Open [Practice feedback](docs/incident-simulator/local-coaching.md) after review for a report check and a follow-up exercise.
Local model assistance is off by default. All exercises still work offline.

Enable the optional [Proxmox rehearsal](docs/incident-simulator/proxmox-rehearsal.md) to practice outages, recovery and cleanup.
It simulates one disposable QEMU guest in SQLite. It never connects to your homelab.

## Run a simulated shift

Open **Homelab Inventory** to map assets and rehearse a service outage. Use the editable M70q example or [import your own records](docs/USER_GUIDE.md#map-your-homelab). The app leaves your devices unchanged.

Select **Open briefing** in Operations Center to [start Night Shift](docs/USER_GUIDE.md#start-night-shift). Investigate five connected cases and write a handover. Use **Skill map** to find your next lesson. See the [learning design](docs/LEARNING_DESIGN.md) for the sources and design decisions.

## Learn Artificial Intelligence

Open **Operations Center → Artificial Intelligence → Start Lesson**. The [AI pathway](docs/AI_INVENTORY.md) includes 60 topics and six projects. Train a small classifier in your browser. Download Python examples and notebooks for local or optional cloud practice. Follow the [learner guide](docs/USER_GUIDE.md#start-artificial-intelligence) to start without a GPU or API key.

## Learn Linux System Administration

Open **Operations Center → Linux System Administration → Start Lesson**. Choose **Attempt Assessment** to use the accelerated route. The [Linux pathway](docs/LINUX_INVENTORY.md) includes 54 topics, three challenges and ten learning tools. The [learner guide](docs/USER_GUIDE.md#start-linux-system-administration) explains the simulated terminal and practice tickets.

## Learn Network Administration

Open **Operations Center → Network Administration → Continue Learning**. The [network pathway](docs/NETWORK_INVENTORY.md) includes 54 topics and three practical challenges. Follow the [web-only setup](docs/DEPLOYMENT.md#learning-pathways-without-a-provider) to use the simulations without a guest provider.

## Learn SQL and Database Support

Open **Operations Center → SQL and Database Support → Start Lesson**. Or open [Introduction to Databases](http://127.0.0.1:8000/#sql/1) after sign-in. The [SQL pathway](docs/SQL_INVENTORY.md) includes 54 topics and three practical challenges. Run PostgreSQL in your browser or download the [AdOps practice lab](allsafe_ops/static/adops/allsafe-adops.zip).

See the [SQL learner guide](docs/USER_GUIDE.md#start-sql-and-database-support) for query checks, troubleshooting tickets and the optional six-hour interview course.

## Learn Proxmox VE Administration

Open **Operations Center → Proxmox VE Administration → Start Lesson**. Compare a VE 9.2 installation with VE 9.3. No upgrade or cluster is necessary. The [course inventory](docs/PROXMOX_INVENTORY.md) lists all 54 topics and three practical challenges. Follow the [learner guide](docs/USER_GUIDE.md#start-proxmox-ve-administration) to run your first simulation.

## Learn Homelab Engineering

Open **Operations Center → Homelab Engineering → Start Lesson**. Map the management path before changing a guest. The [homelab guide](docs/USER_GUIDE.md#start-homelab-engineering) covers 18 topics and three recovery drills. Use **Ctrl+K** to find a lesson, ticket or article.

## Start a local shift
On Ubuntu with Python 3.12 and Docker installed, run `./scripts/install.sh` from the repository root. Create a training account with `.venv/bin/python -m allsafe_ops add-user analyst01 --role Learner`. Run `.venv/bin/python -m allsafe_ops serve` in one terminal. Run `.venv/bin/python -m allsafe_ops worker` in a second terminal. Open http://127.0.0.1:8000 and select **Infrastructure Lab → Restore the shift handoff**. The deployment manual includes Windows and Compose procedures.

The catalog contains 18 scenarios covering 40 L1 competencies. All nine Docker scenarios have live acceptance evidence. The VirtualBox catalog requires host verification. See [competency coverage](docs/COMPETENCIES.md), [VirtualBox enrollment](docs/VIRTUALBOX.md), [technical decisions](docs/DECISIONS.md), [branding](docs/BRANDING.md), [third-party notices](THIRD_PARTY_NOTICES.md) and the [release checklist](docs/RELEASE_CHECKLIST.md).
