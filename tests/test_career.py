"""Client projects, career metrics and privacy checks on synthetic accounts."""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops import db, evidence, recovery, skills
from allsafe_ops.api import app
from allsafe_ops.briefs import BRIEFS
from test_incidents import IncidentClient, REPORT

PROJECTS = "/api/portfolio/projects"
ONE = PROJECTS + "/server"
PRIVATE = "private-marker@example.test 192.0.2.25 <script>invalid()</script>"


def workbook():
    return dict(
        hours=7,
        environment="fixture",
        scope=PRIVATE,
        **{k: PRIVATE + " " + k for k in evidence.DIMENSIONS},
        checks=[True] * 3,
        marks={k: 100 for k in evidence.DIMENSIONS},
        safe=True,
        privacy=True,
        handover=True,
    )


class Career(IncidentClient):
    def put(self, work, rev=0, complete=True, path=ONE, **headers):
        return self.c.put(
            path,
            headers={"If-Match": f'"{rev}"', **headers},
            json={"version": 1, "workbook": work, "complete": complete},
        )

    def stats(self):
        return self.c.get("/api/career").json()["practice"]

    def preview(self, client=None):
        return (client or self.c).get(
            "/api/portfolio/incidents/" + self.item["id"] + "/preview"
        )

    def test_roles_share_evidence_and_publish_no_estimated_employment_odds(self):
        self.assertEqual(len(skills.ROLES), 8)
        for role, definition in skills.ROLES.items():
            profile = self.c.get("/api/readiness/" + role).json()
            self.assertEqual(len(profile["skills"]), len(definition.targets))
            self.assertEqual(profile["readiness_percent"], 0)
            self.assertTrue(
                all(s["current"] == 0 and not s["met"] for s in profile["skills"])
            )
        self.assertEqual(self.stats()["times"]["all"]["median"], None)

    def test_catalog_and_workflow_never_issue_verified_credit(self):
        projects = self.c.get(PROJECTS).json()
        self.assertEqual(len(projects), 15)
        self.assertEqual({p["key"] for p in projects}, set(BRIEFS))
        for p in projects:
            path = PROJECTS + "/" + p["key"]
            spec = self.c.get(path).json()
            self.assertEqual(len(set(spec["brief"]["checks"])), 3)
            self.assertEqual(sum(spec["weights"].values()), 100)
            self.assertEqual(self.c.get(path + "/preview").status_code, 409)
            work = workbook()
            if p["key"] == "proxmox":
                self.assertEqual(self.put(work, path=path).status_code, 422)
                work["environment"] = "model"
            result = self.put(work, path=path)
            self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(result.json()["score"], 100)
            preview = self.c.get(path + "/preview").json()
            self.assertIn(p["title"], preview["markdown"])
            self.assertEqual(preview["markdown"].count("- [x]"), 3)
            for marker in ("private-marker", "192.0.", "script>", "engineer"):
                self.assertNotIn(marker, preview["markdown"])
        data = self.c.get("/api/career").json()
        self.assertEqual(sum(p["state"] == "Completed" for p in data["projects"]), 15)
        self.assertEqual(self.c.get("/api/competencies").json()["covered"], 0)
        self.clean()

    def test_mandatory_checks_rubric_safety_privacy_and_reopen(self):
        for invalid in (
            {"scope": "  "},
            {"checks": [True, False, True]},
            {"safe": False},
            {"privacy": False},
            {"handover": False},
            {"marks": {"unknown": 100}},
            {"marks": {"safety": 101}},
            {"marks": {**workbook()["marks"], "safety": 99}},
            {"marks": {**workbook()["marks"], "execution": 20}},
            {"knowledge": workbook()["documentation"]},
            {"hours": True},
            {"uid": 2},
        ):
            self.assertEqual(self.put({**workbook(), **invalid}).status_code, 422)
        draft = self.put(dict(scope=PRIVATE), complete=False).json()
        self.assertEqual(draft["revision"], 1)
        self.assertIsNone(draft["score"])
        self.assertEqual(self.c.get(ONE).json(), draft)
        self.assertEqual(self.put(workbook()).status_code, 412)
        work = workbook()
        work["marks"]["execution"] = 80
        self.assertEqual(self.put(work, 1).json()["score"], 93)
        self.assertEqual(self.c.get(ONE + "/preview").status_code, 200)
        self.assertFalse(self.put(work, 2, False).json()["completed"])
        self.assertEqual(self.c.get(ONE + "/preview").status_code, 409)

    def test_owner_csrf_and_anonymous_access(self):
        second = self.login("other", "Administrator")
        self.assertEqual(
            self.put(workbook(), **{"X-CSRF-Token": "bad"}).status_code, 403
        )
        self.assertEqual(self.put(workbook()).status_code, 200)
        self.assertEqual(self.c.get(PROJECTS + "/missing").status_code, 404)
        with TestClient(app, base_url="http://localhost") as stranger:
            for path in (PROJECTS, ONE, ONE + "/preview", "/api/career"):
                self.assertEqual(stranger.get(path).status_code, 401)
                response = second.get(path + "?uid=1")
                self.assertNotIn("private-marker", response.text)
                self.assertIn("no-store", response.headers["cache-control"])
        self.assertEqual(second.get(ONE).json()["revision"], 0)
        self.assertEqual(second.get(ONE + "/preview").status_code, 409)
        self.assertNotIn("private-marker", self.c.get("/api/portfolio").text)
        self.assertNotIn("private-marker", self.c.get("/api/career").text)
        with db.transaction() as conn:
            self.assertNotIn(
                "private-marker", str(db.rows(conn, "SELECT * FROM audit"))
            )

    def test_saved_policy_survives_new_threshold(self):
        work = workbook()
        work["marks"]["execution"] = 80
        first = self.put(work, complete=False).json()
        self.assertEqual(first["threshold"], 80)
        later = evidence.Policy(version="2", threshold=99)
        with (
            patch.object(evidence, "POLICY", later),
            patch("allsafe_ops.portfolio.POLICY", later),
        ):
            self.assertEqual(self.put(work, 1).status_code, 200)
            self.assertEqual(self.put(work, path=PROJECTS + "/bash").status_code, 422)
            self.assertEqual(self.c.get(ONE).json()["threshold"], 80)
            self.assertEqual(self.c.get(PROJECTS + "/bash").json()["threshold"], 99)

    def test_concurrent_writers_preserve_one_revision(self):
        with ThreadPoolExecutor(2) as pool:
            results = list(
                pool.map(lambda h: self.put(dict(hours=h), complete=False), [2, 4])
            )
        self.assertEqual(sorted(r.status_code for r in results), [200, 412])
        self.assertEqual(self.c.get(ONE).json()["revision"], 1)

    def test_backup_restore_keeps_work_and_invalidates_sessions(self):
        self.put(workbook())
        self.put({"scope": PRIVATE}, complete=False, path=PROJECTS + "/bash")
        expected = self.c.get(ONE + "/preview").json()
        archive = db.directory() / "private.backup"
        recovery.backup(archive, "private synthetic")
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(archive.parent / "restored")):
            recovery.restore(archive, "private synthetic")
            db.migrate()
            self.assertEqual(self.c.get(ONE).status_code, 401)
            self.c.post(
                "/api/login", json=dict(name="engineer", password="synthetic password")
            )
            self.assertEqual(self.c.get(ONE + "/preview").json(), expected)
            self.assertEqual(
                self.c.get(PROJECTS + "/bash").json()["workbook"]["scope"], PRIVATE
            )
            self.clean()

    def test_pending_active_retry_and_surrender_never_disclose_hidden_evidence(self):
        self.create()
        self.assertEqual(self.stats()["attempted"], 0)
        self.send("accept")
        self.save(REPORT)
        self.send("submit")
        self.assertEqual(self.preview().status_code, 409)
        self.assertEqual(self.stats()["pending"], 1)
        self.assertEqual(self.stats()["assessed"], 0)
        self.send("retry")
        self.send("surrender")
        self.assertEqual(self.stats()["surrendered"], 1)
        self.assertEqual(self.stats()["independent"], 0)
        self.assertIn("Surrendered", self.preview().json()["markdown"])
        self.create("another-ticket-01")
        self.send("accept")
        self.send("surrender")
        self.assertEqual(self.preview().status_code, 409)
        self.assertEqual(self.stats()["concluded"], 2)

    def test_hint_timing_retries_and_sanitized_report(self):
        other = self.login("second", "Administrator")
        for n in range(2):
            self.create(f"another-ticket-{n}")
            self.send("accept")
            self.stamp += timedelta(seconds=7)
            self.send("hint")
            self.save({**REPORT, "summary": PRIVATE, "cause": PRIVATE})
            if n:
                self.send("submit")
                self.send("retry")
            self.send("change", target="service", value="running")
            self.stamp += timedelta(seconds=13 + n * 20)
            self.send("submit")
            self.assertEqual(self.preview(other).status_code, 404)
            export = self.preview().json()["markdown"]
            for marker in (
                "private-marker",
                "engineer",
                "192.0.",
                self.item["id"],
                self.item["number"],
                "B01",
                "Private synthetic",
            ):
                self.assertNotIn(marker, export)
            self.assertIn("Resolved", export)
            self.assertIn("Practice only", export)
            self.assertIn("service state", export)
        p = self.stats()
        self.assertEqual((p["first"], p["assisted"], p["independent"]), (1, 2, 0))
        self.assertEqual(p["first_hint"], 7)
        self.assertEqual(p["hints"], [0, 2, 0, 0, 0, 0])
        self.assertEqual(p["times"]["all"]["median"], 30)
        self.assertEqual(p["times"]["assisted"]["averages"]["beginner"], 30)
        self.assertIsNone(p["times"]["unassisted"]["median"])
        self.assertTrue(p["gaps"])
        self.assertEqual(other.get("/api/career").json()["practice"]["attempted"], 0)
        self.clean()

    def test_cancel_before_and_after_accept_and_expiry(self):
        self.create()
        self.send("cancel")
        self.create("second-ticket-02")
        self.send("accept")
        self.send("cancel")
        self.create("third-ticket-003", minutes=5)
        self.send("accept")
        self.stamp += timedelta(minutes=6)
        self.c.get(self.path)
        p = self.stats()
        self.assertEqual(
            (p["attempted"], p["interrupted"], p["expired"], p["concluded"]),
            (2, 1, 1, 1),
        )
