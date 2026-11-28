# Architecture decisions
1. Start in the existing empty allsafe-ops Git repository. No legacy database was present. An unknown database is refused. Import a copy using a schema-specific migration after inspection.
2. Use FastAPI, standard-library SQLite transactions, versioned SQL migrations and a single provider worker. Explicit BEGIN IMMEDIATE and database indexes enforce reservation and daily ticket limits across processes.
3. Keep original, fixed operations in a private registry. Map imports to a reviewed handler and public objective set. Do not fetch code at run time.
4. Use an immutable Ubuntu image digest. Use OS-level exercises on a disposable VirtualBox clone of a dedicated, explicitly approved template. Docker exercises use a networkless, resource-limited guest.
5. Use a real terminal emulator, existing rich-text editing and native password hashing. Keep integration credentials outside the database. Deliver events asynchronously.

6. Deliver the first verified training path on Docker. The nine VirtualBox manifests retain their own provider requirements. Keep their live acceptance gate open until an enrolled host can run the fixtures and terminal checks.
7. Use an operator-approved endpoint and IP for outbound delivery. Keep credential rotation in the service environment or a separately protected optional secret file. n8n, Telegram and Discord remain manual learning exercises.
8. Keep compiled web assets and their notices in the repository. The learner can start the application without installing Node.js. Maintainers use npm ci and npm run assets when changing the editor, diagram or terminal build.
