# Release checklist
- [x] Record upstream commits, source paths, licenses and runtime decisions.
- [x] Build pinned Ubuntu guest and run all Docker curriculum acceptance fixtures.
- [x] Exercise login, real terminal repair, validation, publication, closure and authenticated receiver delivery.
- [x] Exercise private article access, revisions, attachments and editor safety.
- [x] Exercise backup integrity and restore into a fresh directory.
- [x] Start the web and restricted worker in Docker Compose and inspect health.
- [ ] Run the native Windows 11 installation and Docker named-pipe checks.
- [ ] Enroll a clean VirtualBox template, verify its isolation and guest PTY, and run the nine VM exercises. Verify the optional Rocky variant on its own compatible template.
- [ ] Complete a manual keyboard, narrow-screen and screen-reader pass on all modules.
- [ ] Recheck dependency advisories, n8n version-specific screens, and final release evidence.

Telegram and Discord delivery requires the learner's separate manual configuration. The core acceptance suite uses an authenticated loopback HTTP receiver.

The latest Linux Python dependency and npm lock audits returned zero known findings. Remaining dependency review includes the guest OS images and Windows-only components.
