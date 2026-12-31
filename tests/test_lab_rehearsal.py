"""Synthetic QEMU records only. No sockets, guest shell, tokens or live API."""

import json
import os
import sqlite3
import unittest
from datetime import timedelta
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

from test_incidents import IncidentClient, ROOT, REPORT
from allsafe_ops import db, incidents, recovery
from allsafe_ops.incidents import lab, pve

CONTROL = "/api/admin/lab/actions"


class Admission(unittest.TestCase):
    def test_exact_enrollment(self):
        for field, value in (
            ("vmid", 100),
            ("uuid", "other"),
            ("type", "lxc"),
            ("generation", True),
            ("purpose", "production"),
            ("pool", "family"),
            ("agent", "other"),
            ("disks", ["external"]),
            ("devices", ["mount"]),
            ("snapshot", {}),
            ("networks", pve.ENROLLED["networks"] + [{}]),
            ("forwarding", True),
            ("host_addresses", ["loopback"]),
            ("routes", ["default"]),
            ("uplinks", ["eth0"]),
            ("api_scope", "/"),
            ("rights", ["Administrator"]),
            ("privilege_separation", False),
            ("outbound", {"ipv4": "deny"}),
            ("image", "custom"),
            ("cpu", 3),
            ("memory_mib", 8192),
            ("disk_gib", 32),
            ("unknown", False),
        ):
            with self.subTest(field=field):
                info = pve.inventory()
                info["identity"][field] = value
                with self.assertRaises(pve.Denied):
                    pve.check(info, True)

    def test_capacity_and_controls(self):
        for key, value in (
            ("free_mib", 12287),
            ("free_gib", 100),
            ("free_gib", True),
            ("store_gib", 0),
            ("storage_healthy", False),
            ("agent_ready", False),
            ("token_valid", False),
            ("policy_verified", False),
        ):
            with self.assertRaises(pve.Denied):
                pve.check({**pve.inventory(), key: value}, True)
        for path in pve.inventory()["canaries"]:
            info = pve.inventory()
            info["canaries"][path] = not info["canaries"][path]
            with self.assertRaises(pve.Denied):
                pve.check(info, True)


class Rehearsal(IncidentClient):
    def setUp(self):
        super().setUp()
        self.enterContext(
            patch.dict(
                os.environ,
                ALLSAFE_OPS_PVE_MOCK="1",
                ALLSAFE_OPS_PVE_LEASE_MINUTES="120",
            )
        )
        self.admin = self.login("supervisor", "Administrator")

    def state(self):
        return self.admin.get("/api/lab/health").json()["operator"]

    def control(self, action, client=None, status=200, state=None):
        state = state or self.state()
        res = (client or self.admin).post(
            CONTROL,
            json=dict(
                action=action,
                generation=state["generation"],
                revision=state["revision"],
            ),
        )
        self.assertEqual(res.status_code, status, res.text)
        return res.json()

    def refresh(self):
        self.item = self.c.get(self.path).json()

    def device(self, info):
        with db.transaction() as conn:
            conn.execute("UPDATE lab_device SET inventory=?", (json.dumps(info),))

    def test_disabled_and_unsupported_inputs(self):
        self.create(mode="proxmox", status=422)
        self.create(mode="pve_mock", vmid=100, status=422)
        with patch.dict(os.environ, ALLSAFE_OPS_PVE_MOCK="0"):
            self.create(mode="pve_mock", status=503)
            self.assertFalse(self.c.get("/api/lab/health").json()["enabled"])
            self.create()
            self.assertIsNone(self.item["lab"])
            self.send("cancel")
        with patch.dict(os.environ, ALLSAFE_OPS_PVE_LEASE_MINUTES="121"):
            self.create("invalid-duration", mode="pve_mock", status=503)
        self.state()
        self.device({**pve.inventory(), "token_valid": False})
        self.create("invalid-authorization", mode="pve_mock", status=503)
        self.clean()

    def test_full_sequence_and_privacy(self):
        self.create(mode="pve_mock")
        self.assertEqual(self.item["state"], "READY")
        self.assertNotIn("operator", self.c.get("/api/lab/health").json())
        for hidden in (
            "B01",
            "training-node",
            "UPID",
            "910001",
            "uuid",
            "seed",
            "checkpoint",
        ):
            self.assertNotIn(hidden, json.dumps(self.item))
        self.create(mode="pve_mock")
        self.send("accept")
        self.send("change", target="service", value="running")
        self.save()
        self.send("submit")
        self.assertEqual(self.item["outcome"], "RESOLVED")
        self.assertEqual(self.item["lab"]["state"], "RELEASED")
        self.assertEqual(self.state()["power"], "stopped")
        with db.transaction() as conn:
            self.assertIsNone(lab.current(conn))
            self.assertEqual(
                [
                    r[0]
                    for r in conn.execute(
                        "SELECT operation FROM lab_actions WHERE task IS NOT NULL ORDER BY id"
                    )
                ],
                ["rollback", "start", "stop", "rollback", "start", "stop"],
            )
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("DELETE FROM lab_actions")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "Keep lab leases"):
                conn.execute("DELETE FROM lab_leases")
        self.clean()

    def test_exclusivity_and_stale_generation(self):
        other = self.login("other", "Learner")

        def start(c):
            return c.post(
                ROOT,
                json={"mode": "pve_mock"},
                headers={"Idempotency-Key": "rehearsal-start"},
            )

        with ThreadPoolExecutor(2) as pool:
            first, second = pool.map(start, [self.c, other])
        self.assertEqual(sorted([first.status_code, second.status_code]), [200, 409])
        winner = self.c if first.status_code == 200 else other
        data = start(winner).json()
        generation = self.state()
        fence = pve.Fence(data["id"], generation["generation"])
        winner.post(
            ROOT + "/" + data["id"] + "/actions",
            json={"action": "cancel"},
            headers={"If-Match": '"' + str(data["revision"]) + '"'},
        )
        self.create(mode="pve_mock")
        self.control("disconnect", state=generation, status=412)
        with db.transaction() as conn:
            with self.assertRaises(pve.Denied):
                pve.Adapter(conn, fence, self.stamp.isoformat()).lifecycle("stop")
            self.assertEqual(lab.device(conn)["power"], "running")
        self.send("cancel")
        self.clean()

    def test_offline_preserves_clock_and_draft(self):
        self.create(mode="pve_mock", minutes=15)
        self.send("accept")
        self.send("hint")
        self.stamp += timedelta(seconds=45)
        self.control("disconnect", client=self.c, status=403)
        self.control("disconnect")
        self.refresh()
        self.assertEqual(self.item["state"], "PAUSED_OFFLINE")
        self.send("probe", 409, target="status")
        self.save()
        self.stamp += timedelta(minutes=20)
        db.migrate()
        self.control("reconnect")
        self.refresh()
        self.assertEqual(self.item["state"], "PAUSED")
        self.assertEqual(self.item["report"], REPORT)
        self.assertEqual(self.item["elapsed"], 45)
        self.assertEqual(self.item["hints"], 1)
        self.send("resume")
        self.send("surrender")
        self.clean()

    def test_identity_drift_does_not_touch_replacement(self):
        self.create(mode="pve_mock")
        self.send("accept")
        info = pve.inventory()
        info["identity"]["uuid"] = "replacement"
        self.device(info)
        with patch.object(
            pve.MockAPI, "post", side_effect=AssertionError("Unexpected mutation")
        ):
            self.send("change", target="service", value="running")
            self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
            self.assertFalse(self.item["review"])
            self.assertTrue(self.control("recover")["reserved"])
        self.device(pve.inventory())
        self.assertFalse(self.control("recover")["reserved"])
        self.refresh()
        self.assertEqual(self.item["outcome"], "ERROR")
        self.clean()

    def test_stale_agent_and_timeout_hold_the_slot(self):
        with patch.object(
            pve.MockAPI, "attest", return_value={"data": {"challenge": "old"}}
        ):
            self.create(mode="pve_mock")
            self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
            self.assertIsNone(self.item["number"])
        self.control("recover")
        with patch.object(
            pve.MockAPI, "post", side_effect=TimeoutError("private transport detail")
        ):
            self.create("timeout-fixture", mode="pve_mock")
            self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
            self.assertNotIn("private transport detail", json.dumps(self.item))
        self.control("recover")
        self.clean()

    def test_uncertain_task_and_recovery(self):
        original = pve.MockAPI.get

        def stale(api, path):
            if path.startswith(pve.TASKS):
                return {
                    "data": {
                        "upid": "unrelated",
                        "status": "stopped",
                        "exitstatus": "OK",
                    }
                }
            return original(api, path)

        with patch.object(pve.MockAPI, "get", stale):
            self.create(mode="pve_mock")
        self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
        self.assertIsNone(self.item["ticket"])
        self.assertEqual(self.state()["state"], "RECOVERY_REQUIRED")
        self.control("recover")
        self.clean()

    def test_replayed_task_cannot_confirm_a_new_operation(self):
        with patch(
            "allsafe_ops.incidents.pve.secrets.token_hex", return_value="1" * 32
        ):
            self.create(mode="pve_mock")
        self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
        self.assertIsNone(self.item["ticket"])
        self.assertFalse(self.control("recover")["reserved"])
        self.clean()

    def test_cleanup_observer_timeout_keeps_verified_report(self):
        self.create(mode="pve_mock")
        self.send("accept")
        self.send("change", target="service", value="running")
        self.save()
        with patch("allsafe_ops.incidents.observer.healthy", side_effect=TimeoutError):
            self.send("submit")
        self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
        self.assertIsNone(self.item["closed"])
        self.assertEqual(self.item["attempts"][0]["report"], REPORT)
        self.assertFalse(self.control("recover")["reserved"])
        self.refresh()
        self.assertEqual(self.item["state"], "ARCHIVED")
        self.assertEqual(self.item["outcome"], "RESOLVED")
        self.assertEqual(len(self.item["attempts"]), 1)
        self.clean()

    def test_lost_checkpoint_and_failed_restore(self):
        self.create(mode="pve_mock")
        self.control("disconnect")
        with db.transaction() as conn:
            conn.execute("UPDATE incident_private SET fixture='{}'")
        self.control("reconnect")
        self.assertEqual(self.state()["state"], "RECOVERY_REQUIRED")
        with patch("allsafe_ops.incidents.observer.healthy", return_value=False):
            self.assertTrue(self.control("recover")["reserved"])
        self.control("recover")
        self.clean()

    def test_stop_and_expiry(self):
        self.create(mode="pve_mock")
        for killed in (True, False):
            res = self.admin.put(
                "/api/automation", json=dict(paused=True, killed=killed, interval=0)
            )
            self.assertEqual(res.status_code, 200)
            if killed:
                self.assertEqual(self.state()["state"], "RECOVERY_REQUIRED")
                self.control("recover", status=503)
        self.control("recover")
        self.create("expiry-fixture", mode="pve_mock")
        self.stamp += timedelta(minutes=120)
        incidents.maintain_lab()
        self.refresh()
        self.assertEqual(self.item["outcome"], "EXPIRED")
        self.assertEqual(self.state()["state"], "FREE")
        self.clean()

    def test_lease_expires_while_offline(self):
        self.create(mode="pve_mock")
        self.send("accept")
        self.save()
        self.control("disconnect")
        self.stamp += timedelta(minutes=121)
        incidents.maintain_lab()
        self.refresh()
        self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
        self.assertEqual(self.item["report"], REPORT)
        self.assertEqual(self.control("reconnect")["health"], "recovery_required")
        self.send("resume", 409)
        self.assertTrue(self.control("recover")["available"])
        self.refresh()
        self.assertEqual(self.item["outcome"], "EXPIRED")
        self.clean()

    def test_failed_postcheck_reverts_the_learner_change(self):
        self.create(mode="pve_mock")
        self.send("accept")
        with db.transaction() as conn:
            before = lab.read(conn, self.item["id"])
        original = pve.MockAPI.attest

        def drift_after_change(api, nonce):
            if lab.read(api.db, self.item["id"]) != before:
                return {"data": {}}
            return original(api, nonce)

        with patch.object(pve.MockAPI, "attest", drift_after_change):
            self.send("change", target="service", value="running")
        self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
        with db.transaction() as conn:
            self.assertEqual(lab.read(conn, self.item["id"]), before)
        self.control("recover")
        self.clean()

    def test_backup_never_resumes_old_reservation(self):
        self.create(mode="pve_mock")
        self.send("accept")
        self.save()
        archive = db.directory() / "synthetic.backup"
        recovery.backup(archive, "fixture password")
        self.assertEqual(self.state()["state"], "ACTIVE")
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(archive.parent / "restore")):
            recovery.restore(archive, "fixture password")
            db.migrate()
            with db.transaction() as conn:
                self.assertEqual(lab.current(conn)["state"], "RECOVERY_REQUIRED")
                row = conn.execute("SELECT * FROM incidents").fetchone()
                self.assertEqual(json.loads(row["report"]), REPORT)
                self.assertEqual(row["state"], "RECOVERY_REQUIRED")
