# Network pathway implementation

- [x] 1. Inspect the FastAPI routes, SQLite migrations, dashboard, assessment code, KMS, Service Desk and regression tests.
- [x] 2. Reserve unit IDs 1–54 for topics and 55–57 for practical challenges. Preserve the earlier course and results.
- [x] 3. Build the roadmap.
- [x] 4. Build lesson components.
- [x] 5. Add assessment and progression logic.
- [x] 6. Add interactive diagrams.
- [x] 7. Add practice tools.
- [x] 8. Write Easy topics 1–18.
- [x] 9. Write INC-NET-001.
- [x] 10. Write Medium topics 19–36.
- [x] 11. Write CHG-NET-001.
- [x] 12. Write Hard topics 37–54.
- [x] 13. Write PRJ-NET-001.
- [x] 14. Connect practice tickets, KMS drafts and analytics.
- [x] 15. Run automated tests and inspect the app.
- [x] 16. Update deployment and learner instructions.

## Coverage

| Stage | Topics | Questions | Required challenge | Challenge questions |
|---|---|---:|---|---:|
| Easy | 1–18 | 60 | INC-NET-001 | 5 |
| Medium | 19–36 | 56 | CHG-NET-001 | 5 |
| Hard | 37–54 | 56 | PRJ-NET-001 | 5 |
| Total | 54 | 172 | 3 | 15 |

The [inventory](NETWORK_INVENTORY.md) lists each lesson, question and reference. Run `python -m scripts.network_inventory` after a curriculum change. The API checks the required sequence across all 57 units. Migration 004 preserves the earlier nine-topic records in a separate archive.

The 18 practice tickets use the existing Service Desk, Workboard and KMS. The app records practice separately from Linux guest sessions. Each assessment checks supplied evidence. Each hands-on checklist records the learner’s own observations.

## Verification

- The final Docker and Chromium run passed 42 tests in 135.715 seconds. Only the live VirtualBox test skipped.
- A separate browser run passed 39 tests. It skipped four tests that require live providers.
- All four JavaScript tests passed. A separate Chromium check rendered a saved topology in the KMS preview.
- The generated inventory matched the inventory file. All 57 units had independent hints.
- See [acceptance tests](ACCEPTANCE_TESTS.md) for run details, including the Linux image rebuild.

## Technical checks and limits

The examples use published guides and sample evidence. Source checks included the Proxmox VE bridge guide, Windows 11 WSL networking and Netplan YAML. Other checks included Linux 6.12 bonding, HAProxy 2.8, FRRouting 10.2, Prometheus 3.0 and Kubernetes NetworkPolicy. The pfSense documentation snapshot available for review was from September 2020. Confirm menu names against the installed release.

The lab uses synthetic addresses. No test connected to the learner’s Proxmox host, VM 100, switches, access points or cloud accounts. Verify firmware, physical NICs, local routes and backups before optional equipment exercises. The [learner guide](USER_GUIDE.md) explains simulated work and manual checks. The [deployment guide](DEPLOYMENT.md) explains the upgrade.

## Remaining release checks

Run the existing live VirtualBox catalog on an enrolled host. Verify Windows and WSL behavior on the target workstation. Repeat the guest package review for the rebuilt image. Keep n8n setup manual.
