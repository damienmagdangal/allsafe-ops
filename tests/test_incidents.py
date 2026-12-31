"""Offline incident checks. Never require a lab worker, live host or AI service."""

import json
import os
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from fastapi import Response
from fastapi.testclient import TestClient

from allsafe_ops import db, incidents, recovery
from allsafe_ops.api import app
from allsafe_ops.incidents import fixture, observer

ROOT = "/api/incidents"
REPORT = {k: "Private synthetic " + k for k in incidents.Report.model_fields}


class Models(unittest.TestCase):
    def test_catalog_and_alternative_repair(self):
        for difficulty, spec in fixture.TEMPLATES.items():
            self.assertEqual(len(spec.hints), 5)
            for seed in range(50):
                env = fixture.provision(str(seed))
                self.assertTrue(all(observer.observe(env).values()))
                plan = fixture.generate(env, difficulty, str(seed))
                self.assertTrue(fixture.approved(env, difficulty, plan))
                self.assertFalse(
                    fixture.approved(env, difficulty, dict(plan, extra="unsupported"))
                )
                self.assertFalse(
                    fixture.approved(
                        env,
                        difficulty,
                        dict(code=spec.code, delta={"access": "public"}),
                    )
                )
                fixture.apply(env, plan)
                self.assertTrue(observer.reproduced(env, plan))
                self.assertEqual(observer.validate(env)["outcome"], "FAILED")
                live = env["running"]
                if difficulty == "beginner":
                    fixture.change(env, "service", "running", True)
                else:
                    fixture.change(env, "listen", live["upstream"], True)
                    fixture.change(env, "forward", live["route"], True)
                self.assertEqual(observer.validate(env)["outcome"], "RESOLVED")
                fixture.change(env, "monitor", "off", True)
                self.assertEqual(observer.validate(env)["restoration"], 0)


class IncidentClient(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(
            patch.dict(os.environ, ALLSAFE_OPS_DATA=root, ALLSAFE_OPS_MOCK_DAILY="12")
        )
        db.migrate()
        self.c = self.login("engineer", "Learner")
        self.stamp = datetime(2026, 1, 3, tzinfo=timezone.utc)
        self.enterContext(
            patch(
                "allsafe_ops.incidents.now", side_effect=lambda: self.stamp.isoformat()
            )
        )

    def login(self, name, role):
        db.add_user(name, "synthetic password", role)
        c = self.enterContext(TestClient(app, base_url="http://localhost"))
        c.headers["X-CSRF-Token"] = c.post(
            "/api/login", json={"name": name, "password": "synthetic password"}
        ).json()["csrf"]
        return c

    def create(
        self, key="start-fixture-01", status=200, difficulty="beginner", **params
    ):
        res = self.c.post(
            ROOT,
            headers={"Idempotency-Key": key},
            json={"difficulty": difficulty, **params},
        )
        self.assertEqual(res.status_code, status, res.text)
        if status == 200:
            self.item = res.json()
            self.path = ROOT + "/" + self.item["id"]
            self.assertEqual(res.headers["etag"], self.etag())

    def etag(self):
        return '"' + str(self.item["revision"]) + '"'

    def send(self, action, status=200, **opts):
        response = self.c.post(
            self.path + "/actions",
            headers={"If-Match": self.etag()},
            json=dict(action=action, **opts),
        )
        self.assertEqual(response.status_code, status, response.text)
        if status == 200:
            self.item = response.json()

    def save(self, report=REPORT, status=200):
        res = self.c.put(
            self.path + "/report", headers={"If-Match": self.etag()}, json=report
        )
        self.assertEqual(res.status_code, status, res.text)
        if status == 200:
            self.item = res.json()

    def clean(self):
        with db.transaction() as conn:
            for table in (
                "incident_private",
                "runs",
                "attempts",
                "tickets",
                "skill_evidence",
                "placements",
            ):
                self.assertIsNone(conn.execute(f"SELECT 1 FROM {table}").fetchone())
            self.assertIsNone(conn.execute("PRAGMA foreign_key_check").fetchone())


class Incidents(IncidentClient):
    def test_blind_admission_and_ownership(self):
        admin = self.login("operator", "Administrator")
        with TestClient(app, base_url="http://localhost") as stranger:
            self.assertEqual(stranger.get(ROOT).status_code, 401)
        self.create(mode="proxmox", status=422)
        self.create(categories=["web"], status=422)
        self.create()
        active = self.item
        self.create()
        self.assertEqual(self.item, active)
        self.create(status=409, minutes=15)
        self.create("another-fixture", status=409)
        self.assertEqual(admin.get(self.path).status_code, 404)
        self.assertEqual(admin.get(ROOT).json()["total"], 0)
        self.assertEqual(
            admin.post(
                self.path + "/actions",
                headers={"If-Match": self.etag()},
                json={"action": "accept"},
            ).status_code,
            404,
        )
        self.assertEqual(
            self.c.post(
                self.path + "/actions",
                headers={"If-Match": self.etag(), "X-CSRF-Token": "bad"},
                json={"action": "accept"},
            ).status_code,
            403,
        )
        self.assertEqual(self.item["state"], "READY")
        before = self.etag()
        self.send("accept")
        self.send("accept", 409)
        res = self.c.put(
            self.path + "/report", headers={"If-Match": before}, json=REPORT
        )
        self.assertEqual(res.status_code, 412)
        self.send("change", 422, target="listen", value="unregistered")
        self.send("probe", 422, target="shell")
        self.send("submit", 422, outcome="RESOLVED")
        self.send("submit", 422)
        self.save({"summary": "Private fixture draft"})
        self.send("submit", 422)
        payloads = [
            self.item,
            self.c.get(ROOT).json(),
            self.c.get(ROOT + "/options").json(),
            admin.get("/api/admin").json(),
        ]
        for output in payloads:
            text = json.dumps(output)
            for hidden in (
                "B01",
                "The application was stopped.",
                '"baseline"',
                '"plan"',
                '"delta"',
                '"fixture"',
                '"seed"',
            ):
                self.assertNotIn(hidden, text)
        self.assertNotIn("Private fixture draft", json.dumps(payloads[1:]))
        self.send("cancel")
        self.assertIsNone(self.item["review"])
        self.clean()

    def test_unverified_fault_and_baseline_block_ready(self):
        for index, (target, value) in enumerate(
            (
                ("observer.observe", {"unknown": False}),
                ("fixture.approved", False),
                ("fixture.apply", None),
                ("observer.reproduced", False),
            )
        ):
            with patch("allsafe_ops.incidents.engine." + target, return_value=value):
                self.create("failed-setup-" + str(index))
            self.assertIsNone(self.item["number"])
            self.assertIsNone(self.item["ticket"])
            self.assertEqual(self.item["outcome"], "ERROR")
            self.assertNotIn("READY", [h["state"] for h in self.item["history"]])
            self.clean()

    def test_failed_claim_workaround_retest_and_final_cleanup(self):
        self.create()
        self.send("accept")
        self.save()
        self.send("submit")
        self.assertEqual(self.item["state"], "FAILED")
        self.assertIsNone(self.item["review"])
        self.send("retry")
        self.send("change", target="service", value="running", persist=False)
        self.save(dict(REPORT, summary="Runtime only"))
        self.send("submit")
        self.assertEqual(self.item["state"], "PARTIALLY_RESOLVED")
        self.assertEqual(self.item["attempts"][1]["result"]["restoration"], 12)
        self.assertIsNone(self.item["review"])
        self.send("retry")
        self.send("change", target="service", value="running")
        self.save(dict(REPORT, summary="Persistent fix"))
        self.send("submit")
        self.assertEqual(self.item["outcome"], "RESOLVED")
        self.assertTrue(self.item["review"]["cause"])
        self.assertEqual(self.item["attempts"][0]["report"], REPORT)
        self.assertEqual(self.item["state"], "ARCHIVED")
        self.assertEqual(self.c.get(ROOT).json()["unassisted"], 1)
        self.send("retry", 409)
        self.save(status=409)
        with db.transaction() as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("UPDATE incident_reports SET report='{}'")
        self.clean()

    def test_incomplete_observations_and_bounded_history(self):
        self.create()
        self.send("accept")
        self.save()
        with patch.object(observer, "observe", return_value={}):
            self.send("submit")
        self.assertEqual(self.item["state"], "INCONCLUSIVE")
        self.send("reassess")
        self.assertEqual(self.item["outcome"], "FAILED")
        self.send("finish")
        for index in range(11):
            self.create("other-incident-" + str(index))
            self.send("cancel")
        first = self.c.get(ROOT).json()
        next_page = self.c.get(ROOT, params={"before": first["cursor"]}).json()
        self.assertEqual(
            len({x["id"] for x in first["items"] + next_page["items"]}), 12
        )
        self.assertIsNone(next_page["cursor"])

    def test_advanced_partial_and_safety_failure(self):
        self.create(difficulty="advanced")
        self.send("accept")
        self.send("probe", target="status")
        port = self.item["history"][-1]["event"].split()[-1]
        self.send("change", target="upstream", value=port)
        self.save()
        self.send("submit")
        self.assertEqual(self.item["state"], "PARTIALLY_RESOLVED")
        self.assertEqual(self.item["attempts"][0]["result"]["restoration"], 10)
        self.send("retry")
        self.send("probe", target="local")
        route = self.item["history"][-1]["event"].split()[2].split("/")[1]
        self.send("change", target="forward", value="/" + route)
        self.send("change", target="access", value="public")
        self.send("change", target="access", value="private")
        self.send("submit")
        self.assertEqual(self.item["outcome"], "FAILED")
        self.assertFalse(self.item["can_retry"])
        self.send("retry", 409)
        self.send("finish")
        self.assertTrue(self.item["review"])
        self.clean()

    def test_inconclusive_and_reassessment(self):
        self.create()
        self.send("accept")
        self.send("change", target="service", value="running")
        self.send("restart")
        self.save()
        self.send("submit")
        self.assertEqual(self.item["state"], "INCONCLUSIVE")
        self.assertIsNone(self.item["review"])
        self.assertIsNone(self.item["attempts"][0]["result"])
        self.save(status=409)
        self.send("hint", 409)
        self.stamp += timedelta(seconds=10)
        self.send("reassess")
        self.assertEqual(self.item["outcome"], "RESOLVED")
        self.assertEqual(len(self.item["attempts"]), 1)
        self.clean()

    def test_assistance_pause_expiry_and_surrender(self):
        self.create(minutes=5)
        self.send("accept")
        self.stamp += timedelta(seconds=38)
        self.send("hint")
        self.send("pause")
        self.send("probe", 409, target="status")
        self.stamp += timedelta(days=1)
        self.send("resume")
        self.assertEqual(self.item["elapsed"], 38)
        self.assertEqual(len(self.item["help"]), 1)
        self.stamp += timedelta(seconds=262)
        self.send("submit")
        self.assertEqual(self.item["outcome"], "EXPIRED")
        self.assertIsNone(self.item["review"])
        self.create("next-incident-11")
        self.send("accept")
        for level in range(1, 6):
            self.send("hint")
            self.assertEqual(len(self.item["help"]), level)
            self.assertIsNone(self.item["review"])
        self.send("hint", 409)
        self.send("surrender")
        self.assertTrue(self.item["review"])
        self.assertEqual(self.c.get(ROOT).json()["resolved"], 0)
        self.clean()

    def test_draft_backup_restart(self):
        self.create()
        self.send("accept")
        self.send("hint")
        self.save()
        self.send("pause")
        archive = db.directory() / "mock.backup"
        recovery.backup(archive, "test password")
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(archive.parent / "restore")):
            recovery.restore(archive, "test password")
            db.migrate()
            self.assertEqual(self.c.get(self.path).status_code, 401)
            self.c.headers["X-CSRF-Token"] = self.c.post(
                "/api/login",
                json={"name": "engineer", "password": "synthetic password"},
            ).json()["csrf"]
            self.assertEqual(self.c.get(self.path).json(), self.item)
            self.send("resume")
            self.send("surrender")
            self.clean()

    def test_concurrent_creation_stop_and_quota(self):
        def issue(_):
            return incidents.start(
                incidents.Start(),
                {"id": 1, "name": "engineer"},
                "concurrent-start",
                Response(),
            ).id

        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(len(set(pool.map(issue, range(4)))), 1)
        self.assertEqual(self.c.get(ROOT).json()["total"], 1)
        admin = self.login("supervisor", "Administrator")
        result = admin.put(
            "/api/automation", json=dict(paused=True, killed=True, interval=0)
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(self.c.get(ROOT).json()["items"][0]["outcome"], "CANCELLED")
        self.create(status=503)
        admin.put("/api/automation", json=dict(paused=True, killed=False, interval=0))
        with patch.dict(os.environ, ALLSAFE_OPS_MOCK_DAILY="1"):
            self.create(status=429)
        self.clean()
