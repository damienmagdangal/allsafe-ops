"""Optional story missions. Simulations never dispatch a provider or change grades."""

import json
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from . import network
from .db import now, transaction
from .knowledge import Article, create_article
from .security import Input, authenticate

router = APIRouter()
paths = (
    network.systems,
    network.network,
    network.sql_path,
    network.pve_path,
    network.home_path,
)

# Each investigation leads to a different second decision. Keep the evidence and
# consequences together so the same record can drive a replay and the handover.
cases = (
    {
        "title": "The silent worker",
        "badge": "First responder",
        "lead": "Mara",
        "brief": "Finance needs the Manila report before opening. The portal is online. Its last update was at 21:00. Find out why the export stopped.",
        "evidence": "21:45 PHT   GET /health    200 OK\n21:46 PHT   report.csv     age 46 min\n21:47 PHT   worker.service failed",
        "routes": [
            (
                "Read the worker journal",
                2,
                "The worker cannot create a temporary file.",
                "journalctl -u worker -n 2\nwrite /var/spool/jobs: No space left on device\ndf -h /var   61% used\ndf -i /var  100% used",
                [
                    (
                        "Request an approved cleanup of expired spool files",
                        "Inodes recovered. A test export now reaches the relay.",
                        True,
                    ),
                    (
                        "Request more CPU for the worker",
                        "CPU does not explain a failed file creation. Compare the two df readings.",
                        False,
                    ),
                ],
            ),
            (
                "Trace the web request first",
                7,
                "The API reads an old export. A second team now reports a delay.",
                "GET /report 200  generated=21:00\nqueue pending=84   consumers=0\nworker: ENOSPC   /var free inodes=0",
                [
                    (
                        "Close the incident after HTTP 200",
                        "The response is stale. Check the queue and the worker error.",
                        False,
                    ),
                    (
                        "Escalate inode exhaustion and verify queue drainage",
                        "The storage owner frees expired files. The worker drains the queue and sends a test export.",
                        True,
                    ),
                ],
            ),
        ],
        "takeaway": "A successful web response does not prove fresh data. Check file creation, queue depth and the last successful export.",
    },
    {
        "title": "Across the river",
        "badge": "Path tracer",
        "lead": "Isaac",
        "brief": "The export runs again, but the relay cannot reach the archive. Mara needs you to isolate the failed network hop.",
        "evidence": "relay 10.77.20.8  →  test firewall  →  archive 10.77.30.9\nVLAN 20 gateway replies\nTCP 443 to archive times out",
        "routes": [
            (
                "Inspect the archive listener",
                5,
                "HTTPS works locally. The archive cannot reach its gateway.",
                "ss -lnt   LISTEN 0.0.0.0:443\nip neigh   10.77.30.1 FAILED\ntrunk allows VLAN 20 only",
                [
                    (
                        "Replace the TLS certificate",
                        "ARP fails before a TLS session can start. Check the VLAN path.",
                        False,
                    ),
                    (
                        "Restore VLAN 30 on the approved lab trunk",
                        "Gateway resolution succeeds. Trusted HTTPS passes. Guest SSH still fails as intended.",
                        True,
                    ),
                ],
            ),
            (
                "Compare the trunk with the approved change",
                2,
                "The running trunk differs from the approved list.",
                "vmbr9 → relay firewall vtnet1\napproved tagged VLANs 20,30\nactive tagged VLANs 20\narchive access PVID 30",
                [
                    (
                        "Restore tagged VLAN 30 and test both access policies",
                        "The archive acknowledges the export. Guest access remains blocked.",
                        True,
                    ),
                    (
                        "Move the archive to the client VLAN",
                        "That would remove the intended boundary. Preserve the approved segmentation.",
                        False,
                    ),
                ],
            ),
        ],
        "takeaway": "Check the entire Layer 2 path. Test both allowed and denied traffic after a change.",
    },
    {
        "title": "Two receipts",
        "badge": "Data investigator",
        "lead": "Mara",
        "brief": "The archive received two receipts for one campaign. Finance needs a defensible total. Trace the duplicate before the report goes out.",
        "evidence": "receipt 441   campaign 81   PHP 750\nreceipt 442   campaign 81   PHP 750\nExpected campaign spend      PHP 750",
        "routes": [
            (
                "Group by business reference",
                2,
                "Both rows refer to the same accepted payment.",
                "SELECT ref, count(*) FROM receipts GROUP BY ref;\nA71  2\nledger: A71 settled once\nreplay batch 18 imported twice",
                [
                    (
                        "Delete the second receipt immediately",
                        "These records are evidence. The data owner must authorize reconciliation.",
                        False,
                    ),
                    (
                        "Hold publication and reconcile with the ledger owner",
                        "Finance verifies one settlement. Engineering isolates the replay batch.",
                        True,
                    ),
                ],
            ),
            (
                "Check the import history",
                4,
                "A delivery retry created another row.",
                "21:59 batch 18 committed   ack timeout\n22:00 batch 18 committed   retry\nledger reference A71  PHP 750",
                [
                    (
                        "Escalate the replay and request an idempotency check",
                        "Engineering verifies the repeated key and quarantines the duplicate for review.",
                        True,
                    ),
                    (
                        "Deduplicate every equal amount",
                        "Two valid payments can have the same amount. Check the business key.",
                        False,
                    ),
                ],
            ),
        ],
        "takeaway": "A retry can duplicate a write. Use business keys and independent settlement evidence before correcting financial data.",
    },
    {
        "title": "A borrowed identity",
        "badge": "Recovery planner",
        "lead": "Isaac",
        "brief": "Engineering needs a clean archive copy for reconciliation. A media guest now uses the old archive VM number. Protect both services.",
        "evidence": "Backup catalog  VM 910  archive  20:45\nCurrent guests  VM 910  media    online\nSpare ID 960   test store 80 GiB free",
        "routes": [
            (
                "Compare backup and guest identities",
                2,
                "The VM number was reused. The two workloads differ.",
                "Proxmox VE 9.3 · abbreviated uid\nbackup r91   archive   24 GiB\nlive   m20   media     60 GiB",
                [
                    (
                        "Restore r91 to 960 with adapters disconnected",
                        "The test copy boots in isolation. The media service remains online.",
                        True,
                    ),
                    (
                        "Overwrite 910 after checking disk capacity",
                        "The identity mismatch blocks this plan. Choose an unused target.",
                        False,
                    ),
                ],
            ),
            (
                "Check the restore network plan",
                4,
                "A copied adapter could claim the live address.",
                "Backup 910  archive  DHCP reservation and static address\nnet0 bridge=vmbr0\n960 free   offline checksum available",
                [
                    (
                        "Boot 960 on vmbr0 to check DNS",
                        "A new guest ID cannot prevent address conflicts. Isolate the adapter.",
                        False,
                    ),
                    (
                        "Restore stopped to 960 and disconnect the NIC before boot",
                        "The isolated guest passes its checksum test. The live address is unchanged.",
                        True,
                    ),
                ],
            ),
        ],
        "takeaway": "Verify the workload identity and isolate the restored guest before boot. Keep the original until the recovery owner approves cutover.",
    },
    {
        "title": "Before the opening bell",
        "badge": "Shift lead",
        "lead": "Mara",
        "brief": "The restored report matches the ledger. Isaac needs a release decision. Verify the private service chain and prepare the morning handover.",
        "evidence": "Lab DNS → private proxy → reports → restored data\ncopy checksum OK   ledger PHP 750\nclient GET /report 502",
        "routes": [
            (
                "Trace the proxy upstream",
                2,
                "The proxy still points at the retired address.",
                "proxy upstream 10.77.30.9:8080 refused\nstaged reports 10.77.30.20:8080 200\napproved target .20   guest management denied",
                [
                    (
                        "Test the staged upstream and seek cutover approval",
                        "The private client sees PHP 750. Guest management remains denied. Finance approves the release.",
                        True,
                    ),
                    (
                        "Expose the upstream on the public interface",
                        "That bypasses the private proxy. Restore only the approved internal path.",
                        False,
                    ),
                ],
            ),
            (
                "Validate the report data first",
                5,
                "The report is accurate. Clients still cannot reach it.",
                "staged report 22:15   PHP 750\nproxy 502   old upstream .9:8080\nnew private upstream .20:8080",
                [
                    (
                        "Close on the checksum alone",
                        "The client still sees 502. Verify the entire service path.",
                        False,
                    ),
                    (
                        "Request the approved proxy change and retest from the client",
                        "The private URL returns the correct total. Isaac confirms access restrictions. Finance approves release.",
                        True,
                    ),
                ],
            ),
        ],
        "takeaway": "Verify the service from the user's access path. Hand over the impact, evidence, remaining risks and rollback owner.",
    },
)


def read(db, uid):
    row = db.execute("SELECT * FROM campaigns WHERE uid=?", (uid,)).fetchone()
    if not row:
        return {"enabled": True, "revision": 0, "active": None, "history": []}
    return {
        "enabled": bool(row["enabled"]),
        "revision": row["revision"],
        "active": json.loads(row["active"]) if row["active"] else None,
        "history": json.loads(row["history"]),
    }


def view(state):
    active = state["active"]
    public = [
        {k: v for k, v in c.items() if k not in ("routes", "takeaway", "evidence")}
        for c in cases
    ]
    result = {**state, "cases": public}
    if active:
        case = cases[active["index"]]
        if "route" not in active:
            result.update(
                evidence=case["evidence"], choices=[r[0] for r in case["routes"]]
            )
        else:
            _, _, finding, evidence, answers = case["routes"][active["route"]]
            result.update(
                evidence=evidence, finding=finding, choices=[a[0] for a in answers]
            )
    return result


def overview(db, uid, include_history):
    state = read(db, uid)
    # Other pages need only the completed case IDs for badges and sequence.
    if not include_history:
        state["history"] = [{"index": h["index"]} for h in state["history"]]
    return view(state)


class Event(Input):
    revision: int = Field(ge=0, strict=True)
    action: Literal["enable", "disable", "start", "choose", "handover"]
    choice: int | None = Field(default=None, ge=0, le=1, strict=True)
    note: str = Field(default="", max_length=1500)


def conflict(detail):
    raise HTTPException(409, detail)


def step(db, uid, state, event):
    if event.revision != state["revision"]:
        conflict("The shift changed. Reload to see the latest decision.")
    if event.action in ("enable", "disable"):
        state["enabled"] = event.action == "enable"
        return
    if not state["enabled"]:
        conflict("Enable Night Shift to continue.")
    active = state["active"]
    if event.action == "start" and not active:
        index = len(state["history"]) % len(cases)
        units = paths[index].progress(db, uid)
        unit = next((u for u in units if not u["passed"]), units[-1])
        state["active"] = {
            "index": index,
            "track": paths[index].track,
            "unit": unit["id"],
            "log": [],
            "minutes": 0,
            "resolved": False,
        }
        return
    if not active:
        conflict("Start a shift first.")
    i = active["index"]
    case = cases[i]
    if event.action == "choose" and not active["resolved"] and event.choice is not None:
        if "route" not in active:
            active["route"] = event.choice
            decision, cost, feedback, *_ = case["routes"][event.choice]
        else:
            decision, feedback, correct = case["routes"][active["route"]][4][
                event.choice
            ]
            cost = 2 if correct else 5
            active["resolved"] = correct
        active["minutes"] += cost
        active["log"] = (
            active["log"] + [{"decision": decision, "feedback": feedback, "cost": cost}]
        )[-12:]
        return
    if event.action == "handover" and active["resolved"]:
        path = paths[i]
        unit, record = path.load(db, uid, active["unit"])
        if not record.get("completed"):
            conflict("Pass the linked assessment before handover.")
        if not event.note.strip():
            conflict("Record the result and the next owner.")
        text = "\n".join(
            f"- {entry['decision']} — {entry['feedback']}" for entry in active["log"]
        )
        draft = create_article(
            db,
            uid,
            Article(
                title="Night Shift · " + case["title"],
                kind="Lessons learned",
                category="Night Shift",
                tags="simulation handover " + path.track,
                body=f"## Simulation\n{case['brief']}\n\n## Decision log\n{text}\n\n## Handover\n{event.note.strip()}\n\n## Lesson\n[{unit['title']}](#{path.track}/{unit['id']})\n\n{case['takeaway']}",
            ),
        )
        entry = {
            **active,
            "completed": now(),
            "draft": draft,
            "takeaway": case["takeaway"],
            "note": event.note.strip(),
        }
        # Keep ten complete rounds on the dashboard. Drafts remain in the KMS.
        if len(state["history"]) >= 50:
            del state["history"][: len(cases)]
        state["history"].append(entry)
        state["active"] = None
        return
    conflict("That action is unavailable at this stage.")


@router.post("/api/night-shift")
def update(event: Event, user: Annotated[dict, Depends(authenticate)]):
    with transaction() as db:
        state = read(db, user["id"])
        step(db, user["id"], state, event)
        db.execute(
            """INSERT INTO campaigns VALUES(?,?,?,?,?) ON CONFLICT(uid) DO UPDATE SET
             enabled=excluded.enabled,revision=excluded.revision,active=excluded.active,history=excluded.history""",
            (
                user["id"],
                state["enabled"],
                state["revision"] + 1,
                json.dumps(state["active"]),
                json.dumps(state["history"]),
            ),
        )
        state["revision"] += 1
        return view(state)
