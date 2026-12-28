# Changelog

## Development build — 2026-11-28
Added a working Linux training workflow. Added native entry points, Docker Compose services, and branded navigation. The workflow uses real guest terminals and state-based validation. Added ticket reports, knowledge editing, planning, and outbound notification controls. Added reproducible live Docker, browser, control-plane and backup checks. Corrected concurrent schema initialization and terminal disconnect handling during acceptance. Windows and full-VM release verification remain open.

## 2026-11-29
Updated the Linux image builds with the published fixes identified by OS scans. Tightened VirtualBox clone ownership and network checks for machine-readable Windows output. Added terminal I/O and resize verification to the provider acceptance flow. Fixed mobile menu state, route focus, skip-link behavior and keyboard access to scrolling tables and board columns.

## Homelab Inventory and Night Shift

Added private inventories, CSV and JSON import, dependency maps and simulated recovery drills. Added five optional cases across the learning pathways. Learners can save recovery runbooks and handovers as KMS drafts. The skill map, lesson bookmarks and Service Desk filters help learners resume work. [Back up before upgrading to schema 7](docs/DEPLOYMENT.md#homelab-inventory-and-night-shift-update).
