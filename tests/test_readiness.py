"""End-to-end grading, privacy and read projections. No guest is created."""

import json
import os
import sqlite3
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from allsafe_ops import db, evidence, network, operations, readiness, scenarios, skills
from allsafe_ops.api import app


class Registry(unittest.TestCase):
    def test_all_courses_and_reviewed_checks(self):
        mapped = set()
        units = set()
        for path in readiness.PATHS:
            mapping = skills.LESSONS[path.track]
            self.assertEqual(set(mapping), set(path.order))
            mapped.update(mapping.values())
            units.update(n + path.offset for n in mapping)
        self.assertEqual(len(units), 315)
        self.assertEqual(mapped, set(skills.SKILLS))
        checks = scenarios.handlers()
        for name, spec in scenarios.originals().items():
            if name == "free-shell":
                self.assertNotIn(name, skills.GUEST_CHECKS)
                continue
            self.assertEqual(spec["version"], skills.GUEST_VERSION)
            self.assertEqual(name, spec["handler"])
            reviewed = skills.GUEST_CHECKS[name]
            self.assertEqual(
                sorted(reviewed),
                sorted(c["competency"] for c in checks[name]["checks"]),
            )
            self.assertLessEqual(set(reviewed.values()), mapped)
        self.assertEqual(sum(map(len, skills.GUEST_CHECKS.values())), 40)

    def test_reject_missing_dependencies_cycles_and_unknown_targets(self):
        for requires in (("unknown",), ("linux.shell",), ("linux.identity",)):
            with self.assertRaises(ValueError):
                skills.validate(
                    {**skills.SKILLS, "linux.shell": skills.Skill("Shell", requires)},
                    {},
                )
        with self.assertRaises(ValueError):
            skills.validate(
                skills.SKILLS, {"other": skills.Role("Other", {"unknown": 3})}
            )

    def test_practical_weighting_does_not_impute_marks(self):
        marks = dict(zip(evidence.DIMENSIONS, [90, 80, 80, 70, 100]))
        self.assertEqual(evidence.POLICY.score(marks), 84.5)
        self.assertIsNone(evidence.POLICY.score({"execution": 100}))
        self.assertEqual(
            evidence.Policy("2", execution=45, knowledge=5).score(marks), 85.5
        )
        for config in (
            {"execution": 36},
            {"safety": -1, "documentation": 21},
            {"version": ""},
        ):
            with self.assertRaises(ValueError):
                evidence.Policy(**config)
        for invalid in (101, -1, True):
            with self.assertRaises(ValueError):
                evidence.POLICY.score({"execution": invalid})


class Readiness(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=root))
        db.migrate()
        self.client = self.login("analyst", "Learner")
        self.clock = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def login(self, name, role):
        db.add_user(name, "synthetic account", role)
        c = self.enterContext(TestClient(app, base_url="http://localhost"))
        c.headers["X-CSRF-Token"] = c.post(
            "/api/login", json={"name": name, "password": "synthetic account"}
        ).json()["csrf"]
        return c

    def profile(self, day=0, role=None):
        with patch(
            "allsafe_ops.readiness.now",
            return_value=(self.clock + timedelta(days=day)).isoformat(),
        ):
            return self.client.get(
                "/api/readiness/" + role if role else "/api/competencies"
            ).json()

    @staticmethod
    def skill(profile, key):
        return next(s for s in profile["skills"] if s["key"] == key)

    def test_visible_assessment_limits_and_empty_role(self):
        profile = self.profile()
        limits = {s["key"]: s["available_level"] for s in profile["skills"]}
        self.assertEqual({k for k, v in limits.items() if v == 0}, set())
        self.assertEqual(limits["db.query"], 4)
        self.assertEqual(limits["linux.boot"], 1)
        self.assertEqual(limits["linux.services"], 4)
        self.assertEqual(limits["linux.shell"], 2)
        with patch.dict(skills.ROLES, {"empty": skills.Role("Empty", {})}):
            empty = self.profile(role="empty")
            self.assertIsNone(empty["coverage_percent"])
            self.assertIsNone(empty["readiness_percent"])
            self.assertFalse(empty["complete"])

    def test_authenticated_owner_scoped_and_read_only(self):
        with db.transaction() as conn:
            conn.execute(
                "INSERT INTO pathway(uid,unit,completed) VALUES(1,1001,'2026-01-01')"
            )
        self.guest("log-inventory")
        other = self.login("other", "Administrator")
        for path in (
            "/api/competencies",
            "/api/readiness/linux-admin",
            "/api/competencies/linux.shell/history",
        ):
            with TestClient(app, base_url="http://localhost") as anonymous:
                self.assertEqual(anonymous.get(path).status_code, 401)
            r = other.get(path + "?uid=1")
            self.assertEqual(r.status_code, 200)
            self.assertIn("no-store", r.headers["cache-control"])
            if path.endswith("history"):
                self.assertEqual(r.json()["items"], [])
                self.assertEqual(r.json()["previous"], [])
            else:
                self.assertEqual(sum(s["completed"] for s in r.json()["skills"]), 0)
                self.assertEqual(r.json()["covered"], 0)
            self.assertEqual(other.post(path, json={"level": 5}).status_code, 405)
        self.assertEqual(self.client.get("/api/readiness/other").status_code, 404)
        self.assertEqual(
            self.client.get("/api/competencies/other/history").status_code, 404
        )
        self.assertEqual(
            self.client.get(
                "/api/competencies/linux.shell/history?limit=26"
            ).status_code,
            422,
        )
        self.client.post("/api/logout")
        self.assertEqual(self.client.get("/api/competencies").status_code, 401)

    def test_direct_course_grading_fail_then_retry_without_unlock_changes(self):
        c = self.client
        self.assertEqual(c.get("/api/linux/2").status_code, 403)
        self.assertEqual(c.post("/api/linux/1/ready").status_code, 200)
        self.assertEqual(self.profile()["covered"], 0)
        data = network.systems.course[1]["questions"]
        for i, q in enumerate(data, 1):
            value = q["key"] if isinstance(q["key"], list) else q["key"].split("|")[0]
            response = c.post(
                f"/api/linux/1/answers/{i}",
                json={
                    "answer": "private wrong answer" if i in (2, 3) else value,
                    "direct": True,
                },
            )
            self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["passed"])
        retry = self.skill(c.get("/api/competencies").json(), "linux.shell")
        self.assertTrue(retry["covered"])
        self.assertEqual(retry["status"], "Retry needed")
        self.assertEqual(retry["current"], 0)
        c.post("/api/linux/1/hints/2")
        for _ in range(2):
            result = c.post(
                "/api/linux/1/answers/2", json={"answer": "uname -r", "direct": True}
            )
            self.assertTrue(result.json()["passed"])
        self.assertEqual(c.get("/api/linux/2").status_code, 200)
        self.assertEqual(c.get("/api/linux/3").status_code, 403)
        for key in skills.ROLES:
            role = c.get("/api/readiness/" + key).json()
            shell = self.skill(role, "linux.shell")
            self.assertEqual(
                (shell["current"], shell["completed"], shell["knowledge"]), (1, 1, 1)
            )
            self.assertEqual(
                (role["covered"], role["met"], role["readiness_percent"]), (1, 0, 0)
            )
            self.assertFalse(role["complete"])
            self.assertEqual(shell["activity"]["route"], "scenario/log-inventory")
        path = "/api/competencies/linux.shell/history"
        first = c.get(path + "?limit=1").json()
        self.assertEqual(first["items"][0]["score"], 80)
        self.assertEqual(first["items"][0]["hints"], 1)
        self.assertNotIn("private wrong answer", c.get(path).text)
        self.assertNotIn("uname -r", c.get(path).text)
        last = c.get(path + "?cursor=" + str(first["cursor"])).json()
        self.assertEqual([e["outcome"] for e in last["items"]], ["failed"])
        self.assertIsNone(last["cursor"])
        self.assertEqual(
            self.skill(c.get("/api/competencies").json(), "linux.services")["activity"][
                "route"
            ],
            "linux/2",
        )
        # Optional corrections after a pass do not generate a new award.
        c.post("/api/linux/1/answers/3", json={"answer": "x86_64"})
        self.assertEqual(len(c.get(path).json()["items"]), 2)

    def guest(
        self, name, *, passed=True, day=0, legacy=False, version=None, timeout=False
    ):
        # Model the trusted worker's result with synthetic rows. No adapter runs.
        spec = scenarios.originals()[name]
        checks = [
            {"competency": label, "passed": passed or i > 0, "label": "private text"}
            for i, label in enumerate(skills.GUEST_CHECKS[name])
        ]
        if timeout:
            checks.append({"competency": "Time management", "passed": False})
        stamp = (self.clock + timedelta(days=day)).isoformat()
        with db.transaction() as conn:
            conn.execute(
                """INSERT OR IGNORE INTO runs(id,uid,scenario,provider,operational,state,created)
                   VALUES(?,1,?,?,1,'finished',?)""",
                (name, name, spec["providers"][0], stamp),
            )
            attempt = conn.execute(
                "INSERT INTO attempts(run,at,score,results,seconds,hints) VALUES(?,?,?,?,90,1)",
                (name, stamp, 100 if passed and not timeout else 0, json.dumps(checks)),
            ).lastrowid
            if not legacy:
                for _ in range(2):
                    evidence.record_guest(
                        conn,
                        attempt,
                        {**spec, "version": version or spec["version"]},
                        live=True,
                    )

    def test_guided_ceiling_version_date_retries_and_deduplication(self):
        self.guest("access-request")
        role = self.profile(role="linux-admin")
        self.assertEqual((role["covered"], role["met"]), (2, 0))
        identity = self.skill(role, "linux.identity")
        self.assertEqual((identity["current"], identity["practical"]), (2, 1))
        self.assertFalse(self.skill(role, "linux.access.effective")["missing"])
        self.assertEqual(
            self.skill(self.profile(30), "linux.identity")["status"], "Review due"
        )
        expired = self.skill(self.profile(90), "linux.identity")
        self.assertEqual(
            (expired["current"], expired["level"], expired["covered"]), (0, 2, False)
        )
        path = "/api/competencies/linux.identity/history"
        result = self.client.get(path)
        self.assertNotIn("private text", result.text)
        self.assertEqual(result.json()["items"][0]["checks_passed"], 2)
        self.guest("access-request", passed=False, day=1)
        failed = self.skill(self.profile(1), "linux.access.effective")
        self.assertEqual(
            (failed["current"], failed["level"], failed["status"]),
            (0, 2, "Retry needed"),
        )
        self.guest("access-request", timeout=True, day=2)
        self.assertEqual(self.skill(self.profile(2), "linux.identity")["current"], 0)
        self.guest("access-request", day=3)
        self.assertEqual(self.skill(self.profile(3), "linux.identity")["current"], 2)
        with patch.dict(
            skills.SKILLS,
            {"linux.identity": replace(skills.SKILLS["linux.identity"], version="2")},
        ):
            changed = self.skill(self.profile(4), "linux.identity")
            self.assertEqual(
                (changed["covered"], changed["level"], changed["status"]),
                (False, 2, "Assessment changed"),
            )

    def test_legacy_and_unreviewed_reads_never_award(self):
        with db.transaction() as conn:
            conn.execute(
                "INSERT INTO pathway(uid,unit,completed) VALUES(1,1001,'2026-01-01')"
            )
        previous = self.client.get("/api/competencies/linux.shell/history").json()[
            "previous"
        ]
        self.assertEqual(
            previous,
            [
                {
                    "title": network.systems.course[1]["title"],
                    "at": "2026-01-01",
                    "track": "linux",
                }
            ],
        )
        self.guest("log-inventory", legacy=True)
        self.guest("log-inventory", version="2.0.0")
        shell = self.skill(self.profile(), "linux.shell")
        self.assertEqual(
            (shell["completed"], shell["current"], shell["covered"]), (1, 0, False)
        )
        self.guest("log-inventory")
        path = "/api/competencies/linux.shell/history?limit=1"
        rows = []
        while path:
            page = self.client.get(path).json()
            rows.extend(page["items"])
            path = (
                "/api/competencies/linux.shell/history?limit=1&cursor="
                + str(page["cursor"])
                if page["cursor"]
                else None
            )
        self.assertEqual(
            [r["assessor"] for r in rows], ["worker", "historical", "historical"]
        )
        self.assertEqual(
            (rows[-1]["level"], rows[-1]["environment"], rows[-1]["hints"]),
            (0, "docker", 1),
        )

    def test_injected_provider_cannot_award(self):
        adapter = Mock()
        adapter.execute.return_value = True
        adapter.inspect.return_value = {"network": "none"}
        adapter.snapshot.return_value = "fixture"
        with db.transaction() as conn:
            rid = operations.reserve(conn, 1, "handoff-permissions", "docker")
        operations.process_one(lambda *_: adapter)
        with db.transaction() as conn:
            for action in ("Assigned", "In Progress", "validate"):
                operations.action(conn, rid, {"id": 1, "role": "Learner"}, action)
        operations.process_one(lambda *_: adapter)
        s = self.skill(self.profile(), "linux.access.effective")
        self.assertEqual(
            (s["level"], s["status"], s["covered"]), (0, "Practice only", False)
        )
        item = self.client.get(
            "/api/competencies/linux.access.effective/history"
        ).json()["items"][0]
        self.assertEqual(
            (item["assessor"], item["outcome"]), ("simulation", "unverified")
        )

    def test_append_only_owner_and_immutable_policy(self):
        self.login("second", "Learner")
        self.guest("log-inventory")
        with db.transaction() as conn:
            for sql in (
                "UPDATE skill_evidence SET level=5",
                "DELETE FROM skill_evidence",
                "DELETE FROM assessment_sessions",
                "UPDATE assessment_policy SET version='v2'",
                "INSERT INTO skill_evidence VALUES(2,1,'ops.logs','1','passed',2,1,1)",
                "INSERT INTO skill_evidence VALUES(1,1,'ops.logs','1','passed',5,1,1)",
                """INSERT INTO assessment_sessions SELECT 2,2,source,source_id,reference,source_version,
                   assessor,environment,policy,at,hints,score FROM assessment_sessions""",
            ):
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(sql)
        with patch.object(evidence, "POLICY", evidence.Policy(practice_days=28)):
            with self.assertRaises(ValueError):
                self.guest("log-inventory")
        with patch.object(evidence, "POLICY", evidence.Policy("2", practice_days=28)):
            self.assertEqual(
                self.skill(self.profile(29), "linux.shell")["status"], "Current"
            )
            self.guest("log-inventory", day=1)
            self.assertEqual(
                self.skill(self.profile(29), "linux.shell")["status"], "Review due"
            )

    def test_encrypted_backup_retains_new_evidence(self):
        from allsafe_ops import recovery

        self.guest("log-inventory")
        backup = db.directory() / "post-upgrade.bin"
        before = self.profile()
        history = "/api/competencies/linux.shell/history"
        observed = self.client.get(history).json()
        recovery.backup(backup, "fixture password")
        with (
            tempfile.TemporaryDirectory() as restored,
            patch.dict(os.environ, ALLSAFE_OPS_DATA=restored),
        ):
            recovery.restore(backup, "fixture password")
            db.migrate()
            # Recovery invalidates old sign-ins and preserves the evidence.
            self.assertEqual(self.client.get(history).status_code, 401)
            self.client.headers["X-CSRF-Token"] = self.client.post(
                "/api/login", json={"name": "analyst", "password": "synthetic account"}
            ).json()["csrf"]
            self.assertEqual(self.profile(), before)
            self.assertEqual(self.client.get(history).json(), observed)

    def test_all_course_passes_still_need_independent_evidence(self):
        with db.transaction() as conn:
            for path in readiness.PATHS:
                for n in path.order:
                    unit = path.offset + n
                    stamp = self.clock.isoformat()
                    questions = path.course[n]["questions"]
                    answers = {
                        str(i + 1): {"correct": True} for i in range(len(questions))
                    }
                    conn.execute(
                        "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,?)",
                        (unit, stamp),
                    )
                    attempt = conn.execute(
                        """INSERT INTO network_attempts(uid,unit,question,answer,correct,at)
                           VALUES(1,?,1,'{}',1,?)""",
                        (unit, stamp),
                    ).lastrowid
                    evidence.record_lesson(
                        conn, attempt, path.track, n, questions, answers, 0
                    )
        profile = self.profile()
        self.assertEqual(sum(s["completed"] for s in profile["skills"]), 315)
        self.assertEqual(profile["covered"], 55)
        self.assertEqual(max(s["level"] for s in profile["skills"]), 1)
        for role, covered in (("linux-admin", 17), ("application-support", 13)):
            result = self.profile(role=role)
            self.assertEqual((result["covered"], result["met"]), (covered, 0))
