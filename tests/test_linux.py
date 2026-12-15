import os
import tempfile
import unittest
from collections import Counter
from datetime import UTC, datetime
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient

from allsafe_ops.api import app
from allsafe_ops.db import ROOT, add_user, connect, migrate, transaction
from allsafe_ops.linux import COURSE, HINTS, MODULES, ORDER
from allsafe_ops.linux.records import DOMAINS
from allsafe_ops.linux.sandbox import Schedule, fresh, preview, run
from allsafe_ops.network import evaluate


class Linux(unittest.TestCase):
    def setUp(self):
        self.folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=self.folder))
        migrate()
        self.client = self.login("learner")

    def login(self, name, create=True):
        if create:
            add_user(name, "test-password-only", "Learner")
        c = self.enterContext(TestClient(app, base_url="http://localhost"))
        c.headers["X-CSRF-Token"] = c.post(
            "/api/login", json={"name": name, "password": "test-password-only"}
        ).json()["csrf"]
        return c

    def submit(self, n, i, a, direct=False):
        return self.client.post(
            f"/api/linux/{n}/answers/{i}",
            json={"answer": a, "direct": direct, "elapsed": 3},
        )

    def test_schema4_upgrade(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.dict(os.environ, ALLSAFE_OPS_DATA=folder),
        ):
            db = connect()
            for p in sorted((ROOT / "migrations").glob("*.sql"))[:4]:
                db.executescript(p.read_text())
            db.close()
            add_user("old", "test-password-only", "Learner")
            with transaction() as db:
                db.execute(
                    "INSERT INTO pathway(uid,unit,completed,seconds) VALUES(1,1,'2026-01-01',97)"
                )
                db.execute(
                    "INSERT INTO network_tickets VALUES(1,1,'Resolved','old notes','2026-01-01')"
                )
            migrate()
            migrate()
            c = self.login("old", False)
            data = c.get("/api/overview").json()
            self.assertTrue(data["network"][1]["unlocked"])
            self.assertEqual(data["network"][0]["seconds"], 97)
            self.assertEqual(
                c.get("/api/network/1").json()["record"]["notes"], "old notes"
            )
            self.assertFalse(data["linux"][1]["unlocked"])

    def test_full_path(self):
        self.assertEqual(len(DOMAINS), 19)
        self.assertEqual(set(ORDER), set(COURSE))
        self.assertEqual(len(ORDER), 57)
        self.assertEqual(
            Counter(COURSE[n]["module"] for n in range(1, 55)),
            Counter({m: 6 for m in MODULES}),
        )
        self.assertEqual(len({u["ticket"] for u in COURSE.values()}), 57)
        self.assertTrue(
            {f"INC-LNX-{i}" for i in range(101, 121)}
            <= {u["ticket"] for u in COURSE.values()}
        )
        for ix, n in enumerate(ORDER):
            with self.subTest(n=n):
                if ix + 1 < len(ORDER):
                    self.assertEqual(
                        self.client.get(f"/api/linux/{ORDER[ix + 1]}").status_code, 403
                    )
                u = COURSE[n]
                self.assertTrue(
                    8 <= len(u["questions"]) <= 12
                    if n > 54
                    else 3 <= len(u["questions"]) <= 5
                )
                self.assertTrue(len(u["steps"]) >= 3)
                self.assertEqual(len(HINTS[n]), 2)
                for key in (
                    "title",
                    "mission",
                    "objectives",
                    "theory",
                    "diagram",
                    "evidence",
                    "command",
                    "interpretation",
                    "rhel",
                    "independent",
                    "checklist",
                    "verify",
                    "rollback",
                    "domains",
                    "reference",
                    "case",
                ):
                    self.assertTrue(u[key], key)
                d = self.client.get(f"/api/linux/{n}").json()
                self.assertNotIn("key", d["questions"][0])
                self.assertEqual(len(d["sections"]), 13)
                for i, q in enumerate(u["questions"], 1):
                    key = q["key"]
                    if isinstance(key, list):
                        good = key
                        wrong = key[:1] if q["kind"] == "multi" else key[::-1]
                    else:
                        for acceptable in key.split("|"):
                            self.assertTrue(evaluate(q, acceptable)[1])
                        good = key.split("|")[0]
                        wrong = next(
                            (c for c in q["choices"] if c != good), "irrelevant"
                        )
                    self.assertFalse(
                        self.submit(n, i, wrong).json()["result"]["correct"]
                    )
                    result = self.submit(n, i, good).json()
                    self.assertTrue(result["result"]["correct"])
                    self.assertTrue(result["result"]["explanation"])
                    self.assertEqual(result["passed"], i == len(u["questions"]))
                self.assertEqual(result["best"], 100)
                self.assertEqual(result["first_score"], 0)
                self.assertEqual(
                    result["method"],
                    "Practical challenge" if n > 54 else "Guided learning",
                )
                self.assertTrue(result["draft"])
        all_data = self.client.get("/api/overview").json()
        self.assertTrue(all(t["passed"] for t in all_data["linux"]))
        self.assertFalse(any(t["passed"] for t in all_data["network"]))
        self.assertEqual(len(all_data["articles"]), 57)
        self.assertEqual(
            self.client.get("/api/linux/project/combined").status_code, 403
        )
        with transaction() as db:
            db.executemany(
                "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                [(n,) for n in ORDER],
            )
        self.assertEqual(
            self.client.get("/api/linux/project/combined").status_code, 200
        )

    def test_acceleration_and_saved_review(self):
        c = self.client
        self.assertEqual(self.submit(2, 1, "1").status_code, 403)
        self.assertEqual(c.post("/api/linux/2/terminal", json={}).status_code, 403)
        self.assertEqual(c.get("/api/reference/network/22").status_code, 200)
        self.assertNotIn("questions", c.get("/api/reference/network/22").json())
        self.assertEqual(c.get("/api/network/22").status_code, 403)
        for i, q in enumerate(COURSE[1]["questions"][:4], 1):
            r = self.submit(1, i, q["key"].split("|")[0], True).json()
        self.assertFalse(r["passed"])
        self.assertEqual(r["score"], 80)
        r = self.submit(1, 5, COURSE[1]["questions"][4]["key"][::-1], True).json()
        self.assertTrue(r["passed"])
        self.assertEqual(r["method"], "Direct assessment")
        self.assertEqual(r["assessment_seconds"], 15)
        self.assertTrue(c.post("/api/linux/1/hints/5").json()["hint"])
        self.assertEqual(self.submit(1, 1, "gateway").json()["retries"], 0)
        c = self.login("learner", False)
        d = c.get("/api/linux/1").json()
        self.assertEqual(d["first_score"], 80)
        self.assertEqual(d["hints"], 1)
        self.assertEqual(c.get("/api/linux/2").status_code, 200)
        article = c.get("/api/knowledge/" + r["draft"]).json()
        self.assertEqual(article["status"], "Draft")
        self.assertIn("mermaid", article["body"])
        self.assertEqual(len(c.get("/api/overview").json()["articles"]), 1)
        other = self.login("other")
        self.assertEqual(other.get("/api/linux/2").status_code, 403)
        self.assertEqual(other.get("/api/knowledge/" + r["draft"]).status_code, 404)
        self.assertEqual(c.post("/api/linux/1/ready").status_code, 200)
        self.assertEqual(
            c.get("/api/overview").json()["network"][0]["status"], "Available"
        )

    def test_permissions_flags(self):
        q = COURSE[10]["questions"][0]
        for x in ("770", "0770", " 770 "):
            self.assertTrue(evaluate(q, x)[1])
        for x in ("777", "0770x", "7", "-770", "0888", "770.0"):
            self.assertFalse(evaluate(q, x)[1])
        self.assertFalse(evaluate(COURSE[32]["questions"][1], "sshd -T")[1])
        self.assertTrue(evaluate(COURSE[32]["questions"][1], " sudo  sshd   -t ")[1])
        self.assertFalse(evaluate(COURSE[32]["questions"][1], "sshd -t; date")[1])

    def test_terminal(self):
        c = self.client

        def cmd(s):
            return c.post("/api/linux/0/terminal", json={"command": s}).json()[
                "history"
            ][-1][1]

        cmd("mkdir docs")
        cmd("cd docs")
        cmd("touch item")
        cmd("chmod 640 item")
        cmd("chown ana:finance item")
        self.assertIn("-rw-r----- ana finance item", cmd("ls -li"))
        c = self.login("learner", False)
        self.assertIn("item", cmd("find ."))
        self.assertNotIn(
            "item", str(c.post("/api/linux/1/terminal", json={}).json()["files"])
        )
        self.assertEqual(cmd("cat /etc/passwd"), "No such file or directory")
        sentinel = os.path.join(self.folder, "host")
        cmd("touch " + sentinel)
        cmd("echo $(touch " + sentinel + ")")
        self.assertFalse(os.path.exists(sentinel))
        self.assertEqual(
            c.post("/api/linux/0/terminal", json={"reset": True}).json()["history"], []
        )
        s = fresh(55)
        self.assertIn("failed", run(s, "systemctl restart ledger"))
        for line in (
            "usermod -aG finance ana",
            "chmod 770 /srv/finance",
            "systemctl start postgresql",
            "systemctl restart ledger",
            "repair cron",
        ):
            run(s, line)
        self.assertEqual(run(s, "check").count("OK"), 4)

        for n in (56, 57):
            s = fresh(n)
            for line in ("repair config", "systemctl restart ledger"):
                run(s, line, COURSE[n])
            self.assertIn("HTTP 200", run(s, "check", COURSE[n]))
            run(s, "systemctl stop postgresql", COURSE[n])
            self.assertIn("database FAIL · HTTP 502", run(s, "check", COURSE[n]))

    def test_cron(self):
        start = datetime(2026, 1, 2, 20, tzinfo=UTC)
        p = preview(Schedule(expression="15 2 * * 1-5", zone="Asia/Manila"), start)
        self.assertEqual(p["next"][0], "2026-01-05T02:15+08:00")
        with self.assertRaises(HTTPException):
            preview(Schedule(expression="61 * * * *", zone="UTC"))
        with self.assertRaises(HTTPException):
            preview(Schedule(expression="0 0 31 2 *", zone="UTC"))
