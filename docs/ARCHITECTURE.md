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

## Network Administration

The home cards use the authenticated overview. The existing Linux roadmap stays at `#roadmap`. The network dashboard uses `#network`. Each network unit has a stable numeric ID. The number in `#network/55` identifies the first challenge. It follows Topic 18.

| Component | Responsibility |
|---|---|
| `allsafe_ops/pathway/` | Store the private curriculum, order, questions, answer keys, guided labs and hints. |
| `allsafe_ops/network.py` | Check account access, validate answers, enforce prerequisites and record practice activity. |
| `network.js` and `lesson.js` | Render the roadmap, lessons and assessment forms. |
| `diagram.js` and `practice.js` | Render SVG topologies and simulate decisions locally with example data. |
| `network-records.js` | Show statistics and practice tickets. Create Workboard tasks and KMS drafts through the existing services. |

Migration 003 stores the original network results in `network_progress`. Migration 004 leaves those records intact. It adds three tables.

- `pathway` stores one row per account and unit. Each answer stores the first result, current result and retry count.
- `network_attempts` stores the answer history. The server ignores repeat submissions for a correct answer.
- `network_tickets` stores the learner’s status and resolution notes. The unit ID selects the ticket description and evidence.

FastAPI calculates scores from the saved answers. It checks all previous completion dates before returning a lesson or accepting an update. A transaction records each attempt and any new completion date together. Checklist selections and practice ticket status cannot grant credit.

Keep unit and question IDs stable when updating content. Changing the meaning or position of an existing question requires a migration for saved answers. Regenerate the [public inventory](NETWORK_INVENTORY.md) after a change. Run the [acceptance tests](ACCEPTANCE_TESTS.md#network-administration-pathway) before deployment.
