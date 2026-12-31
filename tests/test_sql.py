"""Regression checks for SQL and Database Support."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops.api import app
from allsafe_ops.db import ROOT, add_user, connect, migrate, transaction
from allsafe_ops.network import evaluate
from allsafe_ops.sql.course import COURSE, HINTS, MODULES, ORDER


class DatabaseSupport(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        db = connect()
        for file in sorted((ROOT / "migrations").glob("*.sql"))[:5]:
            db.executescript(file.read_text())
        db.close()
        add_user("existing", "test-password-only", "Learner")
        with transaction() as db:
            db.executemany(
                "INSERT INTO pathway(uid,unit,completed,seconds) VALUES(1,?,'2026-01-01',99)",
                [(1,), (1001,)],
            )
        migrate()
        migrate()
        self.c = self.login("existing")

    def login(self, name):
        c = self.enterContext(TestClient(app, base_url="http://localhost"))
        c.headers["X-CSRF-Token"] = c.post(
            "/api/login", json={"name": name, "password": "test-password-only"}
        ).json()["csrf"]
        return c

    def test_preserve_and_isolate(self):
        overview = self.c.get("/api/overview").json()
        for track in ["network", "linux"]:
            self.assertEqual(overview[track][0]["seconds"], 99)
            self.assertTrue(overview[track][1]["unlocked"])
        self.assertEqual([u["id"] for u in overview["sql"] if u["unlocked"]], [1])
        self.assertEqual(
            self.c.post("/api/sql/2/answers/1", json={"answer": "test"}).status_code,
            403,
        )
        for track in ["linux", "network", "sql"]:
            ref = self.c.get("/api/reference/" + track + "/34").json()
            self.assertNotIn("questions", ref)
            self.assertEqual(self.c.get(f"/api/{track}/34").status_code, 403)
        self.assertEqual(
            self.c.put("/api/adops/resume", json={"value": "4"}).status_code, 200
        )
        self.assertEqual(
            self.c.put("/api/adops/resume", json={"value": "no"}).status_code, 422
        )
        self.assertEqual(
            self.c.put("/api/adops/unlock", json={"value": "1"}).status_code, 422
        )
        add_user("another", "test-password-only", "Learner")
        self.assertEqual(self.login("another").get("/api/adops").json(), {})
        self.assertEqual(self.login("existing").get("/api/adops").json(), {"resume": 4})

    def test_curriculum(self):
        self.assertEqual(len(COURSE), 57)
        self.assertEqual(set(ORDER), set(COURSE))
        self.assertEqual(
            Counter(COURSE[n]["module"] for n in range(1, 55)),
            Counter({m: 6 for m in MODULES}),
        )
        self.assertEqual(ORDER[18::19], (55, 56, 57))
        self.assertEqual(len({u["ticket"] for u in COURSE.values()}), 57)
        for n, u in COURSE.items():
            self.assertEqual(len(HINTS[n]), 2)
            self.assertIn(
                len(u["questions"]), range(8, 13) if u["challenge"] else range(3, 6)
            )
            self.assertTrue(u["example"]["rows"])
            self.assertIn(u["case_id"], range(20))
            for key in [
                "theory",
                "command",
                "mission",
                "objectives",
                "interpretation",
                "mistake",
                "steps",
                "verify",
                "independent",
                "reference",
            ]:
                self.assertTrue(u[key], (key, n))
            for q in u["questions"]:
                if q["kind"] != "sql" and isinstance(q["key"], str):
                    for ans in q["key"].split("|"):
                        self.assertTrue(evaluate(q, ans)[1], q["prompt"])

    @unittest.skipUnless(
        shutil.which("node")
        and (ROOT.parent / "node_modules/@electric-sql/pglite").exists(),
        "run npm ci for PostgreSQL",
    )
    def test_full_journey(self):
        solutions = json.loads(
            subprocess.check_output(
                ["node", "scripts/sql_examples.mjs", "--proofs"],
                cwd=ROOT.parent,
                text=True,
            )
        )
        for pos, n in enumerate(ORDER):
            url = f"/api/sql/{n}"
            u = COURSE[n]
            if pos + 1 < len(ORDER):
                self.assertEqual(
                    self.c.get("/api/sql/" + str(ORDER[pos + 1])).status_code, 403
                )
            data = self.c.get(url).json()
            self.assertEqual(len(data["sections"]), 13)
            self.assertTrue(self.c.post(url + "/hints/-1").json()["hint"])
            for i, q in enumerate(u["questions"], 1):
                self.assertNotIn("key", data["questions"][i - 1])
                path = url + f"/answers/{i}"
                key = q["key"]
                if q["kind"] == "sql":
                    right = solutions[str(q["task"])]
                    wrong = {"answer": right["answer"], "proof": "unverified"}
                elif isinstance(key, list):
                    right = {"answer": key}
                    wrong = {"answer": key[:1]}
                else:
                    right = {"answer": key.split("|")[0]}
                    wrong = {
                        "answer": next(
                            (c for c in q["choices"] if c != key), "irrelevant"
                        )
                    }
                bad = self.c.post(path, json=wrong).json()
                self.assertFalse(bad["result"]["correct"], (n, i))
                if n == 55 and i == 10:
                    self.assertTrue(bad["passed"])
                    self.assertEqual(bad["score"], 80)
                else:
                    self.assertEqual(
                        bad["passed"],
                        i == len(u["questions"]) and (i - 1) * 5 >= i * 4,
                        (n, i),
                    )
                self.assertTrue(self.c.post(url + f"/hints/{i}").json()["hint"])
                if n == 55 and i == 9:
                    skipped = (path, right)
                    continue
                result = self.c.post(
                    path, json={**right, "direct": True, "elapsed": 5}
                ).json()
                self.assertTrue(result["result"]["correct"], (n, i, result))
                self.assertEqual(result["passed"], i == len(u["questions"]))
            if n == 55:
                result = self.c.post(skipped[0], json=skipped[1]).json()
            self.assertEqual(result["score"], 100)
            self.assertTrue(result["draft"])
            self.assertEqual(result["first_score"], 0)
            self.assertEqual(
                result["method"],
                "Practical challenge" if n > 54 else "Direct assessment",
            )
            duplicate = self.c.post(path, json=wrong).json()
            self.assertEqual(duplicate["retries"], len(u["questions"]))
            self.assertEqual(duplicate["score"], 100)
        c = self.login("existing")
        overview = c.get("/api/overview").json()
        self.assertTrue(all(t["passed"] for t in overview["sql"]))
        self.assertEqual(len(overview["articles"]), 57)
        with transaction() as db:
            browser = db.execute(
                """SELECT count(*),max(level),max(outcome)
                   FROM assessment_sessions s JOIN skill_evidence e ON s.id=e.session
                   WHERE s.assessor='browser'"""
            ).fetchone()
            self.assertGreater(browser[0], 0)
            self.assertEqual(tuple(browser[1:]), (0, "unverified"))
        self.assertEqual(c.get("/api/sql/1").json()["score"], 100)
        for track in ["linux", "network"]:
            self.assertEqual(sum(t["passed"] for t in overview[track]), 1)
