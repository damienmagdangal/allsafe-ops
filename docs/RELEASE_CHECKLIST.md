# Release checklist
- [x] Record upstream commits, source paths, licenses and runtime decisions.
- [x] Build pinned Ubuntu guest and run all Docker curriculum acceptance fixtures.
- [x] Exercise login, real terminal repair, validation, publication, closure and authenticated receiver delivery.
- [x] Exercise private article access, revisions, attachments and editor safety.
- [x] Exercise backup integrity and restore into a fresh directory.
- [x] Start the web and restricted worker in Docker Compose and inspect health.
- [ ] Run the native Windows 11 installation and Docker named-pipe checks.
- [ ] Enroll a clean VirtualBox template, verify its isolation and guest PTY, and run the nine VM exercises. Verify the optional Rocky variant on its own compatible template.
- [x] Verify keyboard routing and reflow across all 12 module landing pages at desktop and 320-pixel widths.
- [ ] Complete human screen-reader testing, including populated detail and editor views.
- [x] Review Windows runtime wheel advisories and scan the guest and application OS packages. Install the published fixes. Scan the images again.
- [x] Test the network upgrade, topic prerequisites, three challenges, practice records and KMS drafts.
- [x] Test the Linux pathway upgrade, 57 units, direct assessment, diagrams, simulations, practice tickets and KMS drafts.
- [ ] Check current certification objectives and validate the remaining distribution-specific commands. See the [Linux checklist](LINUX_IMPLEMENTATION.md).
- [x] Verify lesson and diagram layouts at 320 and 1280 pixels. See the [network checklist](NETWORK_IMPLEMENTATION.md).
- [ ] Repeat the Ubuntu guest package scan after the update to libc6 and libc-bin 2.39-0ubuntu8.13.
- [ ] Review remaining vendor advisories, n8n version-specific screens and final release evidence.

Telegram and Discord delivery requires the learner's separate manual configuration. The core acceptance suite uses an authenticated loopback HTTP receiver.

The latest Linux Python dependency and npm lock audits returned zero known findings. See docs/SECURITY.md for the separate OS scan counts and Windows wheel review.
