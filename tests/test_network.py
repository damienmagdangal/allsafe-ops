import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops.api import app
from allsafe_ops.db import ROOT, add_user, connect, migrate, transaction
from allsafe_ops.network import COURSE, ORDER, evaluate


class Network(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        migrate()
        self.client = self.login("student")

    def login(self, name):
        client = self.enterContext(TestClient(app, base_url="http://localhost"))
        add_user(name, "temporary test secret", "Learner")
        client.headers["X-CSRF-Token"] = client.post(
            "/api/login", json={"name": name, "password": "temporary test secret"}
        ).json()["csrf"]
        return client

    def overview(self):
        return self.client.get("/api/overview").json()["network"]

    def answer(self, number, answer, topic=1):
        return self.client.post(
            f"/api/network/{topic}/answers/{number}", json={"answer": answer}
        )

    def test_upgrade_preserves_linux_progress(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        old = connect()
        for path in sorted((ROOT / "migrations").glob("*.sql"))[:2]:
            old.executescript(path.read_text())
        old.close()
        self.client = self.login("existing")
        with transaction() as db:
            db.execute("""INSERT INTO runs(id,uid,scenario,provider,operational,state,created)
                          VALUES('linux',1,'handoff-permissions','docker',1,'finished','2026-11-29')""")
            db.execute(
                "INSERT INTO attempts(run,at,score,results,seconds,hints) VALUES('linux','2026-11-29',100,'[]',82,0)"
            )
            db.execute(
                "INSERT INTO tasks(uid,title,stage,priority,notes) VALUES(1,'Course','Completed','Low','saved')"
            )
        migrate()
        self.answer(1, "Laptop")
        data = self.client.get("/api/overview").json()
        self.assertEqual(data["completed"], ["handoff-permissions"])
        self.assertEqual(data["tasks"][0]["notes"], "saved")
        self.assertEqual(data["attempts"][0]["seconds"], 82)
        self.assertEqual(data["network"][0]["score"], 20)

    def test_archive_v3_keeps_previous_results_and_checks(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        old = connect()
        for path in sorted((ROOT / "migrations").glob("*.sql"))[:3]:
            old.executescript(path.read_text())
        old.close()
        self.client = self.login("earlier")
        with transaction() as db:
            db.execute(
                """INSERT INTO network_progress VALUES(1,1,'{"1":{"answer":"vmbr1","correct":true}}','[1]',80,1)"""
            )
        migrate()
        migrate()
        data = self.client.get("/api/network/archive").json()[0]
        self.assertTrue(data["passed"])
        self.assertEqual(data["score"], 80)
        self.assertEqual(data["answers"][0]["answer"], "vmbr1")
        self.assertTrue(data["checks"])
        self.assertFalse(self.overview()[0]["passed"])

    def test_protected_routes_and_input(self):
        self.assertEqual([t["id"] for t in self.overview() if t["unlocked"]], [1])
        for n in (2, 19, 37, 54, 55, 56, 57):
            path = f"/api/network/{n}"
            self.assertEqual(self.client.get(path).status_code, 403)
            self.assertEqual(self.answer(1, "Laptop", n).status_code, 403)
            self.assertEqual(
                self.client.put(path + "/checks/1", json={"checked": True}).status_code,
                403,
            )
            self.assertEqual(self.client.post(path + "/ready").status_code, 403)
            self.assertEqual(self.client.post(path + "/hints/-1").status_code, 403)
        self.assertEqual(self.answer(1, "unlisted").status_code, 422)
        self.assertEqual(self.answer(2, "  ").status_code, 422)
        self.assertEqual(self.answer(6, "x").status_code, 404)
        self.assertEqual(self.client.get("/api/network/0").status_code, 404)
        self.assertEqual(self.answer(3, ["Wireless LAN"] * 3).status_code, 422)
        self.client.headers.pop("X-CSRF-Token")
        self.assertEqual(self.answer(1, "Laptop").status_code, 403)
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/network/1").status_code, 401)

    def test_inventory_and_progression(self):
        self.assertEqual(len(COURSE), 57)
        self.assertEqual(len({COURSE[n]["module"] for n in range(1, 55)}), 9)
        for index, n in enumerate(ORDER):
            with self.subTest(unit=n):
                d = self.client.get(f"/api/network/{n}").json()
                for field in (
                    "mission",
                    "objectives",
                    "theory",
                    "diagram",
                    "command",
                    "interpretation",
                    "steps",
                    "mistake",
                    "verify",
                    "rollback",
                    "independent",
                    "checklist",
                    "reference",
                    "evidence",
                ):
                    self.assertTrue(d[field])
                for lab in d["extra"]:
                    self.assertNotIn("questions", lab)
                    self.assertTrue(lab["description"])
                if n == 26:
                    self.assertEqual(len(d["extra"]), 2)
                    self.assertIn("Topic 18", lab_text := d["extra"][0]["steps"][0])
                    self.assertIn("Back up", lab_text)
                    self.assertIn("Topic 26", d["extra"][1]["steps"][0])
                self.assertTrue(3 <= len(d["questions"]) <= 5)
                for i, q in enumerate(COURSE[n]["questions"], 1):
                    self.assertFalse(
                        {"hint", "key", "explanation"} & d["questions"][i - 1].keys()
                    )
                    key = q["key"]
                    choices = q["choices"]
                    if isinstance(key, list):
                        value = key
                        wrong = key[:1] if q["kind"] == "multi" else key[::-1]
                    else:
                        value = key.split("|")[0]
                        wrong = next((x for x in choices if x != value), "incorrect")
                    self.assertFalse(
                        self.answer(i, wrong, n).json()["result"]["correct"]
                    )
                    self.assertTrue(
                        self.client.post(f"/api/network/{n}/hints/{i}").json()["hint"]
                    )
                    res = self.answer(i, value, n).json()
                    self.assertTrue(res["result"]["explanation"])
                    self.assertEqual(res["passed"], i == len(d["questions"]))
                    self.assertEqual(res["retries"], i)
                self.assertEqual(res["first_score"], 0)
                self.assertEqual(res["score"], 100)
                self.assertTrue(res["completed"])
                if n in (18, 36, 54):
                    self.assertEqual(
                        self.client.get(f"/api/network/{ORDER[index + 1]}").status_code,
                        200,
                    )
                    if n < 54:
                        self.assertEqual(
                            self.client.get(f"/api/network/{n + 1}").status_code, 403
                        )
        self.assertTrue(all(t["passed"] for t in self.overview()))

    def test_retry_analytics_session_and_tickets(self):
        path = "/api/network/1"
        self.client.put(path + "/checks/1", json={"checked": True})
        self.client.post(path + "/time", json={"seconds": 17})
        self.assertEqual(self.overview()[0]["status"], "In Progress")
        self.client.post(path + "/ready")
        self.assertEqual(self.overview()[0]["status"], "Assessment Pending")
        self.assertEqual(self.client.post(path + "/hints/-2").status_code, 422)
        self.client.post(path + "/hints/-1")
        self.client.post(path + "/hints/-2")
        self.answer(1, "Switch")
        for i in [2, 3, 4]:
            self.answer(i, COURSE[1]["questions"][i - 1]["key"])
        self.answer(5, ["Switch"])
        self.assertEqual(self.overview()[0]["status"], "Needs Review")
        self.assertEqual(self.overview()[0]["first_score"], 60)
        self.assertFalse(self.overview()[1]["unlocked"])
        self.client.post(path + "/hints/1")
        passed = self.answer(1, "Laptop").json()
        self.assertTrue(passed["passed"])
        self.assertEqual(passed["score"], 80)
        self.assertEqual(self.answer(1, "Switch").json(), passed)
        self.assertTrue(self.overview()[1]["unlocked"])
        self.assertEqual(
            self.client.put(
                path + "/ticket", json={"notes": "", "status": "Resolved"}
            ).status_code,
            422,
        )
        self.client.put(
            path + "/ticket", json={"notes": "Saved evidence", "status": "Resolved"}
        )
        self.client.post("/api/logout")
        self.client.post(
            "/api/login", json={"name": "student", "password": "temporary test secret"}
        )
        saved = self.client.get(path).json()
        self.assertEqual(saved["checks"], [1])
        self.assertEqual(saved["record"]["notes"], "Saved evidence")
        self.assertEqual(saved["first_score"], 60)
        self.assertEqual(saved["hints"], 3)
        self.assertEqual(saved["seconds"], 17)
        self.assertEqual(len(saved["history"]), 6)
        other = self.login("second")
        self.assertEqual(other.get(path).json()["record"], {})
        self.assertEqual(other.get(path).json()["score"], 0)
        self.assertEqual(other.get("/api/network/2").status_code, 403)
        with transaction() as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM tickets").fetchone()[0], 0
            )

    def test_normalization_and_every_question_required(self):
        for d in COURSE.values():
            for q in d["questions"]:
                key = q["key"]
                for v in [key] if isinstance(key, list) else key.split("|"):
                    self.assertTrue(evaluate(q, v)[1])
        for question, value, expected in [
            (COURSE[1]["questions"][1], " ETH0 ", False),
            (COURSE[1]["questions"][1], " eth0 ", True),
            (COURSE[1]["questions"][3], "VPN", True),
            (COURSE[7]["questions"][0], "192.168.40.77/26", False),
            (COURSE[7]["questions"][0], "192.168.40.64/33", False),
            (COURSE[7]["questions"][2], "62.1", False),
            (COURSE[7]["questions"][2], "062", True),
            (COURSE[8]["questions"][0], "2001:0DB8:0020::8", True),
            (COURSE[8]["questions"][0], "2001::db8::8", False),
            (COURSE[9]["questions"][2], ["TCP", "UDP", "ICMP"], True),
            (COURSE[12]["questions"][3], " pTr ", True),
            (COURSE[5]["questions"][1], " address   RESOLUTION protocol ", True),
        ]:
            self.assertEqual(evaluate(question, value)[1], expected)
        for number, q in enumerate(COURSE[1]["questions"][:4], 1):
            result = self.answer(number, q["key"]).json()
        self.assertEqual(result["score"], 80)
        self.assertFalse(result["passed"])
        self.assertEqual(self.client.get("/api/network/2").status_code, 403)
        self.assertTrue(self.answer(5, ["Switch"]).json()["passed"])
