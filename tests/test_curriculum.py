"""Offline pathway coverage and original course access rules."""

from fastapi.testclient import TestClient
from test_incidents import IncidentClient

from allsafe_ops import curriculum as catalog, db
from allsafe_ops.api import app
from allsafe_ops.network import evaluate

ROOT = "/api/curriculum"


class Curriculum(IncidentClient):
    def mark(self, *codes):
        with db.transaction() as conn:
            conn.executemany(
                "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,?)",
                [
                    (p.offset + n, self.stamp.isoformat())
                    for p, n in map(catalog.UNITS.__getitem__, codes)
                ],
            )

    def units(self, key):
        return {u["code"]: u for u in self.c.get(ROOT + "/" + key).json()["units"]}

    def test_coverage_and_projection(self):
        index = self.c.get(ROOT).json()
        self.assertEqual(len(index), 16)
        self.assertEqual(len({r.task for r in catalog.REVIEWS.values()}), 315)
        primary = []
        routes = set()
        for path in index:
            key = path["key"]
            result = self.c.get(ROOT + "/" + key).json()
            self.assertEqual(result["path"], path)
            units = result["units"]
            self.assertEqual(len({u["code"] for u in units}), len(units))
            self.assertEqual(path["total"], len(units))
            self.assertEqual(path["minutes"], sum(u["minutes"] for u in units))
            self.assertEqual(path["available"], sum(bool(u["task"]) for u in units))
            self.assertTrue(result["activities"])
            routes.update(result["activities"])
            for u in units:
                self.assertEqual(
                    set(u),
                    set(
                        "code title track number minutes completed prerequisite destination skill practice_only shared task".split()
                    ),
                )
                self.assertEqual(bool(u["task"]), u["prerequisite"] is None)
                if not u["shared"]:
                    primary.append(u["code"])
        self.assertCountEqual(primary, list(catalog.UNITS))
        self.assertEqual(
            {r for r in routes if r.startswith("projects/")},
            {"projects/" + k for k in catalog.BRIEFS},
        )
        self.assertEqual(
            {r for r in routes if r.startswith("placements/")},
            {"placements/" + k for k in catalog.MODULES},
        )
        self.clean()
        with db.transaction() as conn:
            self.assertFalse(conn.execute("SELECT 1 FROM pathway").fetchone())

    def test_access_and_shared_history(self):
        with TestClient(app, base_url="http://localhost") as anon:
            for route in (ROOT, ROOT + "/01"):
                self.assertEqual(anon.get(route).status_code, 401)
        self.assertEqual(self.c.get(ROOT + "/00").status_code, 404)
        self.assertEqual(self.c.get("/api/linux/37").status_code, 403)
        self.mark(*("L" + str(n) for n in range(1, 19)))
        self.assertEqual(self.units("03")["L19"]["prerequisite"], "L55")
        self.assertIsNone(self.units("03")["L19"]["task"])
        self.mark("L55")
        self.assertEqual(self.units("03")["L19"]["destination"], "linux/19")
        self.mark(*("L" + str(n) for n in range(19, 38)), "L56")
        for k in ("01", "02"):
            u = self.units(k)["L37"]
            self.assertTrue(u["completed"])
            self.assertEqual(u["shared"], k == "01")
            self.assertIsNone(u["prerequisite"])
        peer = self.login("peer", "Administrator")
        result = peer.get(ROOT + "/01").json()
        self.assertEqual(result["path"]["completed"], 0)
        self.assertEqual(result["units"][-1]["prerequisite"], "L1")
        self.clean()

    def test_parallel_branches_and_browser_practice(self):
        self.mark(*("A" + str(n) for n in range(1, 21)))
        self.assertEqual(self.units("AI")["A51"]["prerequisite"], "A61")
        self.mark("A61")
        units = self.units("AI")
        self.assertEqual(
            {k for k, u in units.items() if not u["completed"] and u["task"]},
            {"A21", "A31", "A41", "A51"},
        )
        self.mark(*("A" + str(n) for n in range(21, 66) if n not in (61, 63)))
        self.assertEqual(self.units("AI")["A66"]["prerequisite"], "A63")
        self.mark("A63")
        self.assertIsNotNone(self.units("AI")["A66"]["task"])
        self.assertTrue(any(u["practice_only"] for u in self.units("07").values()))

    def test_authored_keys_fit_the_current_grader(self):
        for code, (track, n) in catalog.UNITS.items():
            for q in track.course[n]["questions"]:
                if q["kind"] == "sql":
                    continue
                key = q["key"]
                for answer in [key] if isinstance(key, list) else key.split("|"):
                    self.assertTrue(evaluate(q, answer)[1], code)

    def test_unit_report_matches_lesson_sources(self):
        from scripts.curriculum_audit import OUTPUT, render

        self.assertTrue(
            OUTPUT.read_text(encoding="utf8") == render(),
            "Refresh the unit audit with python -m scripts.curriculum_audit",
        )
