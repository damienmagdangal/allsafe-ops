# Changelog

## Development build — 2026-11-28
Added a working Linux training workflow. Added native entry points, Docker Compose services, and branded navigation. The workflow uses real guest terminals and state-based validation. Added ticket reports, knowledge editing, planning, and outbound notification controls. Added reproducible live Docker, browser, control-plane and backup checks. Corrected concurrent schema initialization and terminal disconnect handling during acceptance. Windows and full-VM release verification remain open.

## 2026-11-29
Updated the Linux image builds with the published fixes identified by OS scans. Tightened VirtualBox clone ownership and network checks for machine-readable Windows output. Added terminal I/O and resize verification to the provider acceptance flow. Fixed mobile menu state, route focus, skip-link behavior and keyboard access to scrolling tables and board columns.

## Homelab Inventory and Night Shift

Added private inventories, CSV and JSON import, dependency maps and simulated recovery drills. Added five optional cases across the learning pathways. Learners can save recovery runbooks and handovers as KMS drafts. The skill map, lesson bookmarks and Service Desk filters help learners resume work. [Back up before upgrading to schema 7](docs/DEPLOYMENT.md#homelab-inventory-and-night-shift-update).

## Artificial Intelligence and workspace spacing

Added the [AI pathway](docs/AI_INVENTORY.md), six projects and 228 graded questions. Added browser labs for classifier training, simulated releases and evidence retrieval. Each unit includes a Python script and a Jupyter notebook.

Separated adjacent forms, filters, notes, cards and actions. Aligned the Infrastructure Lab buttons. Prevented a ticket refresh from replacing a newly connected terminal. Follow the [upgrade guide](docs/DEPLOYMENT.md#artificial-intelligence-update).

## Career readiness pilot

Added a [skill matrix and two role profiles](docs/learning/readiness-pilot.md).
Migration 008 preserves previous results and records new evidence separately.
Corrected SQL grading for wall-clock timestamps across time zones.
[Back up with the previous release](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before updating.

## Practical placements

Added [five work samples](docs/learning/practical-placements.md) with server checks, private drafts, assisted and independent results and delayed retests.
Successful learners can download a Markdown handover. Course progress and fixed guest checks keep their existing rules.
[Back up with the previous release](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before upgrading to schema 9.

## Incident Simulator

Added a [private mock queue](docs/incident-simulator/mock-pilot.md), three fault types, five hints and a resumable report.
Client probes verify service recovery, access policy and persistence. The pilot scores only restoration.
[Back up with the previous release](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before upgrading to schema 10.

## Proxmox rehearsal

Added an optional simulated QEMU guest to the Incident Simulator.
The rehearsal checks identity, isolation, capacity and fault symptoms. It retains the reservation if cleanup fails.
Administrators can simulate an outage, reconnect and verify recovery.
[Back up with the previous release](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before upgrading to schema 11.
The [rehearsal guide](docs/incident-simulator/proxmox-rehearsal.md) explains the limits. Live Proxmox access remains unavailable.

## Incident assessment

New mock and rehearsal tickets use a configurable [100-point rubric](docs/incident-simulator/assessment-rubric.md).
The server checks structured findings, original probes, safe repair, verification, handover references and timing.
The scorecard separates assistance from technical performance. Career readiness shows simulation history separately.
Earlier tickets retain their original checks. [Back up before upgrading to schema 12](docs/DEPLOYMENT.md#upgrade-an-existing-installation).

## Incident coaching

Added private report checks, recurring practice gaps and a recommended exercise after incident review.
The optional [local assistant](docs/incident-simulator/local-coaching.md) selects approved scenario options and prioritizes practice.
It uses a shared daily allowance. Offline rules remain the default. Scoring stays independent.
[Back up before upgrading to schema 13](docs/DEPLOYMENT.md#upgrade-an-existing-installation).

## Career readiness, portfolio and release checks

Added eight-role gap analysis, incident performance, interview rehearsals and project recommendations.
The [portfolio guide](docs/learning/career-portfolio.md) covers 15 private client workbooks and reviewed Markdown downloads.
[Back up with the previous release](docs/DEPLOYMENT.md#upgrade-an-existing-installation) before migrating to schema 14.
Added [release checks](docs/qa/career-release.md) for concurrent saves, interrupted upgrades, encrypted restore and large incident histories.

## Career readiness · Phase 9

Added a searchable pathway view to Operations Center and Career readiness.
The [review](docs/roadmap/curriculum-review.md) links existing lessons, placements, projects and incident practice.
Shared units reuse existing progress. No database upgrade is needed from Phase 8.

## Phase 10 · Linux administration

Expanded 23 Linux units. Added four private work samples for shell pipelines, accounts, calendar timers and boot recovery.
Earlier attempts and unlocks retain their original meaning.

## Phases 11–20 · Offline career training

Added work samples for infrastructure support, recovery, automation and operations. The searchable catalog now contains 40 samples.
Expanded the synthetic rotation to 30 incidents. Added transaction, persistence and safety checks.
Added optional practice recommendations, private proposal exercises and case studies based on verified repairs.
Kept schema 14. Added an offline Proxmox worksheet. Live commissioning still requires a separate isolated environment.
See the [delivery record](docs/roadmap/delivery.md) and [release checks](docs/qa/career-release.md).
