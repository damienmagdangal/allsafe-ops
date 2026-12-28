"""Exercise the homelab pathway and the shared dashboard."""

import os
import tempfile
import unittest
from collections import Counter
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops.api import app
from allsafe_ops.db import add_user, migrate, transaction
from allsafe_ops.homelab import COURSE, MODULES, ORDER, PROJECTS
from allsafe_ops.network import evaluate


class Homelab(unittest.TestCase):
    def test_project_inventory(self):
        self.assertEqual(len(COURSE), 21)
        self.assertEqual(ORDER[6::7], (55, 56, 57))
        self.assertEqual(set(ORDER), set(COURSE))
        self.assertEqual(
            Counter(p["source"] for p in PROJECTS), {"network": 6, "linux": 6, "sql": 6}
        )
        self.assertEqual(
            Counter(COURSE[n]["module"] for n in range(1, 19)), {m: 2 for m in MODULES}
        )
        self.assertEqual(len({u["ticket"] for u in COURSE.values()}), 21)
        for u in COURSE.values():
            with self.subTest(unit=u["title"]):
                self.assertEqual(len(u["simulation"]), 7)
                self.assertEqual(len(set(u["simulation"][1:4])), 3)
                self.assertEqual(len(u["questions"]), 5 if u["challenge"] else 3)
                for q in u["questions"]:
                    self.assertTrue(evaluate(q, q["key"].split("|")[0])[1])
                    for wrong in q["choices"] or ["unrelated"]:
                        if wrong != q["key"]:
                            self.assertFalse(evaluate(q, wrong)[1])
                    self.assertTrue(q["hint"] and q["explanation"])

    def test_four_independent_tracks(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        migrate()
        add_user("student", "test-password-only", "Learner")
        add_user("peer", "other-password-only", "Learner")
        with transaction() as db:
            db.executemany(
                "INSERT INTO pathway(uid,unit,seconds) VALUES(1,?,157)",
                [(1,), (1001,), (2001,)],
            )
        client = self.enterContext(TestClient(app, base_url="http://localhost"))
        client.headers["X-CSRF-Token"] = client.post(
            "/api/login", json={"name": "student", "password": "test-password-only"}
        ).json()["csrf"]
        before = client.get("/api/overview").json()
        self.assertEqual([u["id"] for u in before["homelab"] if u["unlocked"]], [1])
        for p in before["projects"]:
            self.assertNotIn("questions", p)
            self.assertIn(p["parent"], [u["id"] for u in before[p["source"]]])
        root = "/api/homelab/"
        for i, n in enumerate(ORDER):
            path = root + str(n)
            if i + 1 < len(ORDER):
                locked = root + str(ORDER[i + 1])
                self.assertEqual(client.get(locked).status_code, 403)
                self.assertEqual(
                    client.post(
                        locked + "/answers/1", json={"answer": "x"}
                    ).status_code,
                    403,
                )
            lesson = client.get(path).json()
            self.assertEqual(
                lesson["next"], ORDER[i + 1] if i + 1 < len(ORDER) else None
            )
            for q in lesson["questions"]:
                self.assertNotIn("key", q)
                self.assertNotIn("explanation", q)
            if i == 0:
                self.assertFalse(
                    client.post(path + "/answers/1", json={"answer": "eno1"}).json()[
                        "result"
                    ]["correct"]
                )
                self.assertEqual(client.post(path + "/hints/1").status_code, 200)
            for j, q in enumerate(COURSE[n]["questions"], 1):
                answer = q["key"].split("|")[0]
                result = client.post(
                    path + "/answers/" + str(j), json={"answer": answer, "direct": True}
                ).json()
                self.assertTrue(result["result"]["correct"], result)
                self.assertEqual(result["passed"], j == len(lesson["questions"]))
            self.assertTrue(result["draft"])
            self.assertEqual(client.get(path).json()["score"], 100)
            client.post(path + "/answers/1", json={"answer": "second attempt"})
        after = client.get("/api/overview").json()
        self.assertTrue(all(u["passed"] for u in after["homelab"]))
        self.assertEqual(after["homelab"][0]["retries"], 1)
        self.assertEqual(len(after["articles"]), 21)
        self.assertTrue(all(a["status"] == "Draft" for a in after["articles"]))
        self.assertEqual(sum(d["checks"] for d in after["activity"]), 70)
        self.assertEqual(sum(d["correct"] for d in after["activity"]), 69)
        for k in ("linux", "network", "sql"):
            self.assertEqual(before[k], after[k])
        client.post(
            "/api/login", json={"name": "peer", "password": "other-password-only"}
        )
        peer = client.get("/api/overview").json()
        self.assertEqual(peer["activity"], [])
        self.assertFalse(peer["homelab"][0]["passed"])

    @unittest.skipUnless(
        os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1",
        "requires Playwright and Chromium",
    )
    def test_workspace(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda err: errors.append(str(err)))
            p.set_default_timeout(5000)
            expect(p.locator(".path-card")).to_have_count(5)
            p.locator("#collapse").click()
            p.locator("#theme-switch").click()
            expect(p.locator("html")).to_have_attribute("data-theme", "light")
            p.locator("#customize").click()
            p.get_by_label("Operations metrics").uncheck()
            p.locator("#custom button").click()
            p.reload()
            expect(p.locator("#collapse")).to_have_attribute("aria-expanded", "false")
            expect(p.locator("html")).to_have_attribute("data-theme", "light")
            expect(p.locator(".metric-grid")).to_be_hidden()
            p.locator("#period").select_option("28")
            expect(p.locator("#bars button")).to_have_count(28)
            p.locator("#bars button").last.focus()
            expect(p.locator("#bar-readout")).to_contain_text("0 correct")
            p.keyboard.press("Control+k")
            p.locator("#palette input").fill("LAB-HL-001")
            p.keyboard.press("Enter")
            expect(p.locator("h1")).to_have_text(COURSE[1]["title"])
            p.locator(".sim select").select_option("2")
            expect(p.locator(".sim output")).to_contain_text("no physical uplink")
            p.locator(".sim button").click()
            expect(p.locator(".sim output")).to_be_empty()
            p.locator(".unit summary").first.click()
            p.locator("#resolution").fill("Verified the management path")
            p.locator("#case-state").select_option("Resolved")
            p.locator("#case-save").click()
            expect(p.locator("#toast")).to_have_text("Practice ticket saved.")
            p.locator("#to-board").click()
            expect(p.locator("#toast")).to_contain_text("Added work item")
            p.set_viewport_size({"width": 320, "height": 750})
            p.get_by_text("Attempt Assessment", exact=True).click()
            expect(p.locator("#assessment-start")).to_be_focused()
            for i, val in enumerate(["vmbr0", "eno1", "No"]):
                form = p.locator(".quiz").nth(i)
                if i:
                    form.get_by_label(val, exact=True).check()
                else:
                    form.get_by_label("Short answer").fill(val)
                form.get_by_text("Check Answer").click()
                expect(form.locator("input").first).to_be_disabled()
            expect(p.locator("#next")).to_contain_text("Next Topic")
            p.reload()
            expect(p.locator("#review")).to_contain_text("Direct assessment")
            expect(p.locator("#resolution")).to_have_value(
                "Verified the management path"
            )
            self.assertEqual(p.evaluate("document.documentElement.scrollWidth"), 320)
            p.goto(url + "/#dashboard")
            expect(p.locator(".streak")).to_contain_text("1 day")
            expect(p.locator(".awards .earned")).to_have_count(1)
            p.locator("#period").select_option("28")
            self.assertEqual(p.evaluate("document.documentElement.scrollWidth"), 320)
            p.get_by_role("link", name="Homelab Engineering", exact=True).click()
            expect(p.locator(".home-path .card")).to_have_count(3)
            self.assertEqual(p.evaluate("document.documentElement.scrollWidth"), 320)
            p.get_by_text("View Roadmap", exact=True).click()
            expect(p.locator(".rail li")).to_have_count(21)
            p.goto(url + "/#homelab/7/assessment")
            expect(p.get_by_role("alert")).to_contain_text("INC-HL-001")
            expect(p.locator(".quiz")).to_have_count(0)
            p.goto(url + "/#homelab/knowledge")
            p.locator("main input").fill("LAB-HL-001")
            expect(p.locator("#runbooks")).to_contain_text(COURSE[1]["title"])
            p.locator("main input").fill("unrelated")
            expect(p.locator("#runbooks")).to_contain_text("No matching articles")
            for track in ("linux", "network", "sql"):
                p.goto(url + "/#" + track)
                expect(p.locator(".projects details")).to_have_count(6)
                expect(p.locator("h1")).not_to_have_text("Workspace unavailable")
            self.assertEqual(errors, [])

    @unittest.skipUnless(
        os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1",
        "requires Playwright and Chromium",
    )
    def test_drills_and_mobile_lessons(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (page, url):
            with transaction() as db:
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                    [(3000 + n,) for n in ORDER],
                )
            page.set_viewport_size({"width": 320, "height": 830})
            for n in ORDER:
                page.goto(url + "/#homelab/" + str(n))
                expect(page.locator("h1")).to_have_text(COURSE[n]["title"])
                expect(page.locator(".quiz")).to_have_count(len(COURSE[n]["questions"]))
                page.locator(".sim select").select_option("0")
                expect(page.locator(".sim output")).not_to_be_empty()
                if n > 54:
                    drill = page.locator(".drill")
                    drill.get_by_text("Run checks").click()
                    expect(drill.locator("output")).not_to_contain_text("Checks passed")
                    for index, option in enumerate(
                        {55: [2, 1, 1], 56: [2, 1, 1], 57: [1, 1, 1]}[n]
                    ):
                        drill.locator("select").nth(index).select_option(index=option)
                    drill.get_by_text("Run checks").click()
                    expect(drill.locator("output")).to_contain_text("Checks passed")
                    drill.get_by_text("Reset drill").click()
                    expect(drill.locator("output")).to_be_empty()
                overflow = page.evaluate("""() => [...document.querySelectorAll("html, .unit .panel, .sim, .quiz, .drill")]
                   .filter(n=>n.clientWidth && n.scrollWidth>n.clientWidth+2).map(n=>n.className)""")
                self.assertEqual(overflow, [], n)
            page.goto(url + "/#homelab/stats")
            expect(page.locator("main")).to_contain_text("pathway complete")
