# Allsafe Ops architecture
```mermaid
flowchart LR
    Analyst[Analyst browser] -->|HTTP and authenticated WebSocket| Web[FastAPI]
    Web --> DB[(SQLite WAL)]
    Web -->|One-use terminal grant| Worker[Restricted provider worker]
    Worker --> DB
    Worker -->|Owned isolated container| Docker[Docker Engine]
    Worker -->|Enrolled template clone| VM[VirtualBox]
    Worker -->|Optional authenticated POST| Receiver[Operator-approved receiver]
```

SQLite stores run reservations, job state, counters, audit records, assessments, knowledge, planning and events. A transaction reserves each operational slot. The worker provisions the guest after the transaction commits. It records a clean checkpoint and checks the preconditions. It prepares the fixture and verifies the symptoms. It commits the ticket and its event in the same transaction. The event sender renews the lease on retry. It keeps the same event ID. A failed delivery keeps its own status. A scheduler and heartbeat run alongside the serialized lab processor. The worker holds an operating-system file lock for the data directory.

The web service authorizes article access before searching, linking, exporting or downloading attachments. A published run-linked article remains restricted until the reader passes that scenario. Source, visual and preview modes share Markdown storage. Revisions use optimistic version checks. A local draft key includes the account and article identifiers. Account-scoped portfolio exports include structured assessment fields.

The independent host worker owns Docker or VirtualBox privileges. Use Compose for Linux containers and a native worker for Windows VirtualBox. Docker resets restore the immutable image and bounded writable mounts. VM checkpoints use the hypervisor. If an operation stops early, the worker keeps its reservation for recovery.
