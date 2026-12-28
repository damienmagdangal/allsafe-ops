# Architecture decisions
1. Start in the existing empty allsafe-ops Git repository. No legacy database was present. The application rejects an unknown database schema. Import a copy using a schema-specific migration after inspection.
2. Use FastAPI, standard-library SQLite transactions, versioned SQL migrations and a single provider worker. `BEGIN IMMEDIATE` and database indexes enforce reservation and daily ticket limits across processes.
3. Keep original, fixed operations in a private registry. Map imports to a reviewed handler and public objective set. Do not fetch code at run time.
4. Use an immutable Ubuntu image digest. Use OS-level exercises on a disposable VirtualBox clone of a dedicated, explicitly approved template. Docker exercises use a networkless, resource-limited guest.
5. Use a real terminal emulator, existing rich-text editing and native password hashing. Keep integration credentials outside the database. Deliver events asynchronously.

6. Deliver the first verified training path on Docker. The nine VirtualBox manifests retain their own provider requirements. Run the fixtures and terminal checks on an enrolled host before marking live acceptance complete.
7. Use an operator-approved endpoint and IP for outbound delivery. Keep credential rotation in the service environment or a separately protected optional secret file. n8n, Telegram and Discord remain manual learning exercises.
8. Keep compiled web assets and their notices in the repository. The learner can start the application without installing Node.js. Maintainers use npm ci and npm run assets when changing the editor, diagram or terminal build.
9. Keep the former nine-topic results in network_progress. The expanded units have different objectives and prerequisites. Provide a read-only archive under Progress and Statistics. Never interpret the old topic numbers as new credits.
10. Store answers and first-attempt results on the server. Compute scores from one entry per question. Record attempts separately. Use the ordered unit IDs in allsafe_ops/pathway to enforce the full sequence on every read and write.
11. Display practice tickets in Service Desk and support a linked Workboard task. Use a separate practice table because operational tickets require a provider run. This avoids allocating Linux guests or consuming daily quota for simulations. Practice ticket resolution is independent of assessment completion.
12. Use the existing KMS draft and revision endpoints. Store Mermaid source with a human-readable lesson link and evidence. Keep network scenarios synthetic. The browser never executes commands or changes infrastructure.
13. Keep the original Linux provider labs and their verified results separate from the Linux pathway. Reuse the Network assessment engine. Reserve unit keys 1001–1057 for Linux in shared tables.
14. Use a separate synthetic filesystem for each learner and exercise. Never send simulated input to a guest, worker, host shell or external service. Use a bounded interpreter for Bash practice.
15. Create one editable KMS draft on the first Linux pass. Keep lab self-checks, practice ticket closure and assessment credit separate. Gate the optional combined project on both final assessments.

16. Use PGlite in a dedicated browser worker for SQL and Database Support. Keep the service database in SQLite. Run no learner SQL on the server. Teach MySQL and Oracle operations with labeled recordings.
17. Keep the existing pathway tables. Use unit numbers 2001–2057 for SQL records. Migration 006 adds independent practice state. Interview completion cannot grant access to a pathway assessment.
18. Grade query results with two deterministic data variants. Check the requested SQL construct when a drill requires one. Accept the verified full or mobile result. Keep free practice edits out of grading.
19. Store a private KMS draft on the first SQL pass. Reuse Service Desk, Workboard, article search and cross-track reference controls. Keep n8n manual.
20. Use one separate Homelab Engineering pathway and six optional practice exercises in each existing pathway. Keep the existing topic numbers, scores and unlock order.
21. Reuse the pathway tables with unit keys 3001–3018 and 3055–3057. Use a separate ordered list for the three shorter stages. Schema 6 needs no changes.
22. Keep simulation controls local to the browser. Require separate self-checks for real equipment. The app does not need access to Proxmox, pfSense or a home network.
23. Use the authenticated overview for the workspace search and charts. Keep layout preferences local to each browser and account.
24. Keep Proxmox VE Administration separate from Homelab Engineering. Reuse the shared assessment order and schema 6. Reserve 4001–4057 for Proxmox.
25. Teach Proxmox VE 9.3 with a 9.2 starting point. Simulate updates and multi-node operations. Require no credentials, hardware changes or upgrade.
26. Keep the inventory private to each account. Accept manual entries and reviewed CSV or JSON imports. Never contact imported addresses.
27. Separate physical links from required dependencies. Reject circular requirements. Simulate a failure only along recorded dependencies.
28. Keep Night Shift optional. Use existing assessments for progression. Require the linked pass and a handover to close a case. Keep the decision log and KMS draft separate from guest assessment results.
29. Use the [learning design](LEARNING_DESIGN.md) across all five pathways. Keep section bookmarks local to the browser. Store cases, grades and badges with the account.
30. Keep Artificial Intelligence independent. Reserve IDs 5001–5066 in the shared tables. Keep the five existing Night Shift cases unchanged.
31. Use one foundation and four parallel specializations. Require every branch project before the capstone. Share the prerequisite check between the API and dashboard.
32. Use small synthetic datasets for CPU practice. Run classifier training and retrieval in the browser. Keep AI assessment keys on the server. Provide Python and notebook downloads for optional experiments.
33. Use explicit gaps between adjacent panels, filters and results. Preserve the existing grid gaps. Test the final filter and first card together on mobile and desktop.
