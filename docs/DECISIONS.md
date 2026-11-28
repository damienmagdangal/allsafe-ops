# Architecture decisions
1. Start in the existing empty allsafe-ops Git repository. No legacy database was present. An unknown database is refused. Import a copy using a schema-specific migration after inspection.
2. Use FastAPI, standard-library SQLite transactions, versioned SQL migrations and a single provider worker. Explicit BEGIN IMMEDIATE and database indexes enforce reservation and daily ticket limits across processes.
3. Keep original, fixed operations in a private registry. Map imports to a reviewed handler and public objective set. Do not fetch code at run time.
4. Use an immutable Ubuntu image digest. Use OS-level exercises on a disposable VirtualBox clone of a dedicated, explicitly approved template. Docker exercises use a networkless, resource-limited guest.
5. Use a real terminal emulator, existing rich-text editing and native password hashing. Keep integration credentials outside the database. Deliver events asynchronously.
