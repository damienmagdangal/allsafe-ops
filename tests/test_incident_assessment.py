"""Score only synthetic actions. Never use a learner's declaration of success."""

import json
import os
import sqlite3
from datetime import timedelta
from unittest.mock import patch

from test_incidents import IncidentClient, REPORT, ROOT
from allsafe_ops import db, recovery
from allsafe_ops.incidents import assessment, observer

WEIGHTS = "ALLSAFE_OPS_INCIDENT_WEIGHTS"
HISTORY = "/api/competencies/ops.incident/history"


class Assessment(IncidentClient):
    def setUp(self):
        super().setUp()
        self.enterContext(patch.dict(os.environ, {WEIGHTS: "25,20,15,15,10,10,5"}))

    def probe(self, name):
        self.send("probe", target=name)
        return self.item["revision"]

    def change(self, target, value, **kwargs):
        self.send("change", target=target, value=value, **kwargs)
        return self.item["revision"]

    def investigate(self, difficulty="beginner", key="assess-example", **kwargs):
        self.create(key, difficulty=difficulty, **kwargs)
        self.send("accept")
        self.statement = dict(
            primary="service" if difficulty == "beginner" else "ports",
            contributor="paths" if difficulty == "advanced" else "",
            effect="502",
            test="status",
        )
        self.save(dict(REPORT, diagnosis=self.statement))
        self.symptom = self.probe("request")
        self.probe("health")
        self.evidence = [self.probe("status")]
        if difficulty != "beginner":
            self.evidence.append(self.probe("proxy"))
            if difficulty == "advanced":
                self.evidence.append(self.probe("local"))

    def repair(self):
        # Take the application's side of a mismatch instead of the reference fix.
        if self.item["difficulty"] == "beginner":
            self.edit = self.change("service", "running")
        else:
            proxy = next(
                h["event"]
                for h in self.item["history"]
                if h["revision"] == self.evidence[1]
            )
            port, path = proxy.split("localhost:")[1].split("/")[:2]
            self.edit = self.change("listen", port)
            if self.item["difficulty"] == "advanced":
                self.change("route", "/" + path)

    def document(self, **changes):
        client = self.probe("request")
        self.probe("visitor")
        boot = self.probe("boot")
        ticket = self.item["ticket"]
        report = dict(
            REPORT,
            diagnosis=self.statement,
            impact=ticket["title"],
            timeline=f"#{self.symptom} then #{client}",
            resolution=f"Applied #{self.edit}",
            verification=f"Verified #{client}",
            evidence=" ".join(f"#{n}" for n in self.evidence),
            prevention=f"Check #{boot} after deployments.",
        )
        self.save({**report, **changes})

    def submit(self):
        self.send("submit")
        return self.item["attempts"][-1]["assessment"]

    def test_full_score_alternative_repairs_and_private_history(self):
        for difficulty in ("beginner", "intermediate", "advanced"):
            self.investigate(difficulty, "alternate-fix-" + difficulty)
            self.repair()
            self.document()
            card = self.submit()
            self.assertTrue(card["independent"], card)
            self.assertEqual(
                (card["score"], card["non_time"], card["band"]), (100, 100, "Excellent")
            )
            self.assertTrue(card["cause_supported"])
            self.assertEqual(
                [x["earned"] for x in card["dimensions"]],
                list(assessment.DEFAULTS.values()),
            )
            self.assertTrue(all(not d["missing"] for d in card["dimensions"]))
            preview = self.c.get(
                "/api/portfolio/incidents/" + self.item["id"] + "/preview"
            ).json()["markdown"]
            self.assertIn("Independent simulation", preview)
            self.assertNotIn("Private synthetic", preview)
            self.assertNotIn("did not establish", preview)
        metrics = self.c.get("/api/career").json()["practice"]
        for field in ("attempted", "first", "assessed", "independent", "diagnosed"):
            self.assertEqual(metrics[field], 3)
        self.assertEqual(metrics["gaps"], [])
        self.assertEqual(self.c.get(ROOT).json()["independent"], 3)
        self.assertEqual(len(self.c.get(HISTORY).json()["incidents"]), 3)
        profile = self.c.get("/api/competencies").json()
        actual = {
            s["key"]: s["mock_independent"]
            for s in profile["skills"]
            if s["mock_attempts"]
        }
        self.assertEqual(
            actual, {"ops.incident": 3, "linux.services": 1, "web.proxy": 2}
        )
        self.assertEqual((profile["covered"], profile["met"]), (0, 0))
        self.assertFalse(any(s["level"] for s in profile["skills"]))
        other = self.login("another", "Administrator")
        self.assertEqual(other.get(HISTORY).json()["incidents"], [])
        self.assertEqual(other.get(ROOT).json()["independent"], 0)
        self.assertEqual(other.get(self.path).status_code, 404)
        with db.transaction() as conn:
            for table in (
                "incident_rubrics",
                "incident_observations",
                "incident_scores",
            ):
                for verb in (
                    "UPDATE " + table + " SET incident=incident",
                    "DELETE FROM " + table,
                ):
                    with self.assertRaises(sqlite3.IntegrityError):
                        conn.execute(verb)
        self.clean()

    def test_no_early_disclosure_retries_and_hint_attribution(self):
        self.investigate()
        self.assertIsNone(self.submit())
        self.assertIsNone(self.item["review"])
        self.assertNotIn("cause_supported", json.dumps(self.item))
        self.assertEqual(self.c.get(HISTORY).json()["incidents"], [])
        self.send("retry")
        self.stamp += timedelta(seconds=35)
        self.send("hint")
        self.send("hint")
        self.repair()
        self.document()
        card = self.submit()
        self.assertEqual(card["score"], 100)
        self.assertEqual(card["first_hint_seconds"], 35)
        self.assertEqual(card["unassisted_submissions"], 1)
        self.assertEqual(card["gates"], ["Assisted investigation"])
        self.assertFalse(card["independent"])
        old = self.item["attempts"][0]["assessment"]
        self.assertIsNone(old["first_hint_seconds"])
        self.assertFalse(old["independent"])
        self.assertEqual(len(self.c.get(HISTORY).json()["incidents"]), 1)
        self.clean()

    def test_wrong_mechanism_or_unsupported_evidence(self):
        for n, override in enumerate(
            (
                {"diagnosis": {"primary": "service", "effect": "502"}},
                {"diagnosis": {"primary": "ports", "effect": "502"}},
                {
                    "diagnosis": {
                        "primary": "ports",
                        "effect": "404",
                        "contributor": "paths",
                    }
                },
                {"evidence": "#9999"},
            )
        ):
            self.investigate("advanced", f"invalid-chain-{n}")
            self.repair()
            self.document(**override)
            card = self.submit()
            self.assertFalse(card["independent"])
            self.assertFalse(card["cause_supported"])
            self.assertLess(card["dimensions"][1]["earned"], 20)
            self.assertEqual(self.item["outcome"], "RESOLVED")
        self.clean()

    def test_late_probe_cannot_prove_origin_or_prior_hypothesis(self):
        self.create()
        self.send("accept")
        self.change("service", "running")
        late = self.probe("status")
        self.probe("visitor")
        self.probe("request")
        self.save(
            dict(
                REPORT,
                evidence=f"#{late}",
                diagnosis={"primary": "service", "effect": "502", "test": "status"},
            )
        )
        card = self.submit()
        self.assertFalse(card["independent"])
        self.assertFalse(card["cause_supported"])
        self.assertEqual(card["dimensions"][2]["earned"], 3)
        self.clean()

    def test_unsafe_then_restored_blocks_credit_and_time(self):
        self.investigate()
        self.change("monitor", "off")
        self.change("monitor", "transaction")
        self.repair()
        self.document()
        card = self.submit()
        self.assertEqual(self.item["outcome"], "RESOLVED")
        self.assertFalse(card["independent"])
        self.assertIn("Safety or monitoring violation", card["gates"])
        self.assertEqual([card["dimensions"][i]["earned"] for i in (3, 6)], [0, 0])
        self.clean()

    def test_workaround_and_surrender(self):
        self.investigate()
        self.edit = self.change("service", "running", persist=False)
        self.document()
        self.assertIsNone(self.submit())
        self.send("retry")
        self.send("surrender")
        card = self.item["attempts"][0]["assessment"]
        self.assertFalse(card["independent"])
        self.assertEqual(card["dimensions"][0]["earned"], 12)
        self.assertEqual(card["dimensions"][-1]["earned"], 0)
        self.assertEqual(self.c.get(ROOT).json()["independent"], 0)
        self.clean()

    def test_configuration_snapshot_and_protected_input(self):
        for n, value in enumerate(
            (
                "invalid",
                "100",
                "25,20,15,15,10,10,4",
                "0,20,15,40,10,10,5",
                "24,20,15,15,10,10,6",
            )
        ):
            with patch.dict(os.environ, {WEIGHTS: value}):
                self.create("invalid-policy-" + str(n), status=503)
        self.assertEqual(self.c.get(ROOT).json()["total"], 0)
        with patch.dict(os.environ, {WEIGHTS: "30,15,15,15,10,10,5"}):
            self.investigate()
        self.save(dict(REPORT, diagnosis={"independent": True}), 422)
        self.save(dict(REPORT, diagnosis={"primary": "other"}), 422)
        self.save(dict(REPORT, score=100), 422)
        self.repair()
        self.document()
        card = self.submit()
        self.assertEqual(
            [x["earned"] for x in card["dimensions"]], [30, 15, 15, 15, 10, 10, 5]
        )
        self.assertEqual(card["score"], 100)
        self.clean()

    def test_reassessment_and_backup_keep_one_frozen_score(self):
        self.investigate()
        self.repair()
        self.document()
        with patch.object(observer, "observe", return_value={}):
            self.assertIsNone(self.submit())
        self.assertEqual(self.c.get(HISTORY).json()["incidents"], [])
        self.send("reassess")
        self.assertEqual(self.item["attempts"][0]["assessment"]["score"], 100)
        archive = db.directory() / "scores.bin"
        recovery.backup(archive, "synthetic fixture")
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(archive.parent / "restored")):
            recovery.restore(archive, "synthetic fixture")
            db.migrate()
            self.c.headers["X-CSRF-Token"] = self.c.post(
                "/api/login", json=dict(name="engineer", password="synthetic password")
            ).json()["csrf"]
            self.assertEqual(self.c.get(self.path).json(), self.item)
            self.assertEqual(len(self.c.get(HISTORY).json()["incidents"]), 1)
        self.clean()

    def test_rehearsal_releases_score_only_after_recovery(self):
        with patch.dict(os.environ, ALLSAFE_OPS_PVE_MOCK="1"):
            self.investigate(mode="pve_mock")
            self.repair()
            self.document()
            with patch.object(observer, "healthy", side_effect=TimeoutError):
                self.assertIsNone(self.submit())
            self.assertEqual(self.item["state"], "RECOVERY_REQUIRED")
            self.assertEqual(self.c.get(HISTORY).json()["incidents"], [])
            admin = self.login("admin", "Administrator")
            control = admin.get("/api/lab/health").json()["operator"]
            response = admin.post(
                "/api/admin/lab/actions",
                json=dict(
                    action="recover",
                    generation=control["generation"],
                    revision=control["revision"],
                ),
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                self.c.get(self.path).json()["attempts"][0]["assessment"]["score"], 100
            )
            self.assertEqual(len(self.c.get(HISTORY).json()["incidents"]), 1)
            self.clean()

    def test_time_target_and_hint_free_handover_gate(self):
        for index, (seconds, expected) in enumerate(((900, 5), (1125, 3), (1126, 0))):
            self.investigate(key=f"timed-incident-{index}", minutes=30)
            self.assertEqual(self.item["target_minutes"], 15)
            self.stamp += timedelta(seconds=seconds)
            self.repair()
            self.document()
            card = self.submit()
            self.assertEqual(card["dimensions"][-1]["earned"], expected)
            self.assertEqual(card["non_time"], 100)
            self.assertTrue(card["independent"])
        self.investigate(key="missing-handover")
        self.repair()
        self.document(resolution="Repaired", verification="It works")
        card = self.submit()
        self.assertEqual(card["score"], 98)
        self.assertFalse(card["independent"])
        self.assertTrue(card["cause_supported"])
        self.clean()

    def test_timing_cannot_push_below_threshold_work_over_the_gate(self):
        with patch.dict(os.environ, {WEIGHTS: "17,15,10,10,10,33,5"}):
            self.investigate()
        self.repair()
        self.document(
            impact="Unknown",
            timeline="Unknown",
            prevention="Unknown",
        )
        card = self.submit()
        self.assertLess(card["non_time"], 80)
        self.assertEqual(card["score"], 80)
        self.assertFalse(card["independent"])
        self.assertIn("Below 80% excluding time", card["gates"])
        self.clean()

    def test_cancel_does_not_disclose_the_grade(self):
        self.investigate()
        self.assertIsNone(self.submit())
        self.send("cancel")
        self.assertIsNone(self.item["attempts"][0]["assessment"])
        self.assertEqual(self.c.get(HISTORY).json()["incidents"], [])
        self.clean()
