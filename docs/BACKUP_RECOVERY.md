# Backup and recovery
From the repository root with the virtual environment active, run `python -m allsafe_ops backup shift-backup.bin`. Enter and confirm a unique passphrase of at least 12 characters. Store the archive and its passphrase separately. The backup command refuses to overwrite an existing archive. SQLite uses its online backup API to capture a consistent snapshot. The snapshot includes accounts, learning records, competency evidence, assessment policies, workboard tasks, inventories and Night Shift history. The snapshot also contains open placement drafts and closed results. Lesson section bookmarks stay in the browser. It also includes articles, revisions, attachments, imports, tickets, assessments, and delivery history. AES-GCM authenticates and encrypts the archive with a scrypt-derived key.

Restore the same application version into an empty directory. From Bash run `ALLSAFE_OPS_DATA=./restored-data python -m allsafe_ops restore shift-backup.bin`. The command checks authentication, SQLite integrity and foreign keys before installing the database. Use the same data directory for both services. Sign in again. The restore pauses delivery and automation. Review retained reservations and provider ownership before recovery. Reconfigure environment secrets separately. Never operate the old database and its restored copy against the same lab at the same time.

Pause timed mock incidents before taking a backup. Active timers include downtime.
An encrypted backup includes private models, saved drafts, submissions, hints and activity.
Schema 12 backups also include private observations, scoring policies and released or pending scorecards.
Schema 13 adds private inference decisions and daily usage. Stop new requests and let pending work finish before backup.
Restore with inference off. A backup can omit later usage. Check remaining allowances before enabling the adapter again.
Schema 14 includes private project drafts, self-reviews, brief versions and assessment policy references.
After restore, sign in again. Compare the draft revision, completed projects and Markdown previews.
Interview rehearsal notes from the role page are temporary and stay outside the backup.
Verify a reviewed ticket against its original score after restore.
After restore, verify the queue and timeline with the original account. A paused standard mock requires an explicit resume.

An open [Proxmox rehearsal](incident-simulator/proxmox-rehearsal.md#recover-a-reservation) enters recovery in the backup copy.
The original session stays unchanged. A restored rehearsal cannot resume the original lease.
Enable rehearsal mode on the restored copy. Reconnect the model if offline.
Select **Verify and recover** as an administrator. Check the archived draft before starting another exercise.

After restoring a placement, check the saved draft, hint count and latest result under **Practical placements**.
For an upgrade, create the backup with the previous release. See [Upgrade an existing installation](DEPLOYMENT.md#upgrade-an-existing-installation).

Track the catalog, reviewed handlers, pinned dependencies and deployment files in source control at the same revision as the backup. Keep host configuration and secrets in separate protected storage. Live lab state and VM snapshots have their own lifecycle. Keep the archive passphrase. The application cannot recover it.
