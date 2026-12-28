"""AI curriculum, specialization gates, assessments and authenticated UI checks."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops.ai import BEFORE, COURSE, HINTS, MODULES, ORDER
from allsafe_ops.api import app
from allsafe_ops.db import add_user, migrate, transaction
from allsafe_ops.network import evaluate


def wrong(q):
    return next((v for v in q["choices"] if v != q["key"]), "NaN")


class ArtificialIntelligence(unittest.TestCase):
    def test_content_and_exports(self):
        self.assertEqual(set(ORDER), set(range(1, 67)))
        self.assertEqual(set(COURSE), set(ORDER))
        self.assertEqual(len({u["ticket"] for u in COURSE.values()}), 66)
        self.assertEqual(
            Counter(u["module"] for u in COURSE.values() if not u["challenge"]),
            {m: 5 for m in MODULES},
        )
        self.assertEqual(len(BEFORE[66]), 65)
        snippets, expected, prompts = [], [], set()
        for n in ORDER:
            u = COURSE[n]
            with self.subTest(n=n):
                self.assertTrue(set(BEFORE[n]).issubset(ORDER[: ORDER.index(n)]))
                self.assertTrue(
                    all(
                        u[k]
                        for k in (
                            "extra",
                            "mission",
                            "theory",
                            "verify",
                            "rollback",
                            "reference",
                        )
                    )
                )
                self.assertEqual(len(HINTS[n]), 2)
                self.assertEqual(len(u["questions"]), 8 if n > 60 else 3)
                self.assertGreater(len(set(u["results"])), 1)
                for q in u["questions"]:
                    self.assertTrue(q["hint"] and q["explanation"])
                    self.assertFalse(evaluate(q, wrong(q))[1])
                    self.assertTrue(evaluate(q, " " + q["key"] + " ")[1])
                    prompts.add(q["prompt"])
                # Only run our own reviewed source. No learner input enters this process.
                snippets.append(u["code"])
                expected.append(u["results"][1])
                snippets.append(f"for i in range(1,6): print({u['fn']}(i))")
                expected.extend(u["results"])
                if n <= 60:
                    snippets.append(f"print({u['fn']}(6))")
                    expected.append(u["questions"][1]["key"])
        self.assertEqual(len(prompts), 228)
        results = subprocess.check_output(
            [sys.executable, "-I", "-"],
            input="\n".join(snippets),
            text=True,
            timeout=10,
        )
        self.assertEqual(
            list(map(float, results.splitlines())), list(map(float, expected))
        )
        q = COURSE[1]["questions"][1]
        self.assertTrue(evaluate(q, " 1.000 ")[1])
        for s in ("1.001", "infinity", "1 or 2", "1_0", "1.0.0", "1e0"):
            self.assertFalse(evaluate(q, s)[1])

    def test_branching_and_persistence(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        migrate()
        add_user("trainee", "test-password-only", "Learner")
        with transaction() as db:
            db.executemany(
                "INSERT INTO pathway(uid,unit,seconds) VALUES(1,?,93)",
                [(n,) for n in (1, 1001, 2001, 3001, 4001)],
            )
        client = self.enterContext(TestClient(app, base_url="http://localhost"))

        def login():
            client.headers["X-CSRF-Token"] = client.post(
                "/api/login", json={"name": "trainee", "password": "test-password-only"}
            ).json()["csrf"]
            return client.get("/api/overview").json()

        start = login()
        self.assertEqual([t["id"] for t in start["ai"] if t["unlocked"]], [1])
        for n in (2, 61, 21, 31, 41, 51, 66):
            path = f"/api/ai/{n}"
            self.assertEqual(client.get(path).status_code, 403)
            self.assertEqual(
                client.post(path + "/answers/1", json={"answer": "a"}).status_code, 403
            )
        for n in [
            *range(1, 21),
            61,
            *range(51, 61),
            65,
            *range(41, 51),
            64,
            *range(21, 31),
            62,
            *range(31, 41),
            63,
            66,
        ]:
            with self.subTest(n=n):
                path = f"/api/ai/{n}"
                d = client.get(path).json()
                if 61 <= n <= 65:
                    self.assertEqual(d["next"], "path")
                if n != 66:
                    self.assertEqual(client.get("/api/ai/66").status_code, 403)
                for q in d["questions"]:
                    self.assertFalse({"key", "hint", "explanation"} & set(q))
                for i, q in enumerate(COURSE[n]["questions"], 1):
                    miss = i == 1 or (n > 60 and i == 2)
                    result = client.post(
                        path + f"/answers/{i}",
                        json={"answer": wrong(q) if miss else q["key"]},
                    ).json()
                    self.assertEqual(result["result"]["correct"], not miss)
                    self.assertFalse(result["passed"])
                self.assertTrue(client.post(path + "/hints/1").json()["hint"])
                key = COURSE[n]["questions"][0]["key"]

                def retry(path=path, key=key):
                    return client.post(
                        path + "/answers/1", json={"answer": key, "direct": True}
                    ).json()

                result = retry()
                self.assertTrue(result["passed"])
                self.assertEqual(result["score"], 87 if n > 60 else 100)
                self.assertEqual(retry()["retries"], 1)
                if n == 61:
                    units = client.get("/api/overview").json()["ai"]
                    self.assertEqual(
                        [t["id"] for t in units if t["unlocked"] and not t["passed"]],
                        [21, 31, 41, 51],
                    )
        client.put(
            "/api/ai/66/ticket",
            json={"status": "Resolved", "notes": "Rollback verified."},
        ).raise_for_status()
        client.post("/api/logout")
        end = login()
        self.assertTrue(all(t["passed"] for t in end["ai"]))
        self.assertEqual(
            client.get("/api/ai/66").json()["record"]["notes"], "Rollback verified."
        )
        self.assertEqual(
            sum(
                a["status"] == "Draft" and a["category"].startswith("AI / ")
                for a in end["articles"]
            ),
            66,
        )
        for name in ("linux", "network", "sql", "homelab", "proxmox"):
            self.assertEqual(start[name], end[name])


@unittest.skipUnless(os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "requires Chromium")
class Browser(unittest.TestCase):
    def test_spacing(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (p, url):
            for route, selector in [
                ("labs", "#catalog"),
                ("settings", "#prefs + .panel"),
                ("roadmap", "#app > .panel + .panel"),
                ("knowledge", "#app > label + label, #articles"),
                ("linux/1", "#notes > label + label"),
            ]:
                p.goto(url + "/#" + route)
                targets = p.locator(selector)
                expect(targets.first).to_be_visible()
                for width in (320, 1366):
                    p.set_viewport_size({"width": width, "height": 840})
                    with self.subTest(route=route, width=width):
                        gaps = targets.evaluate_all(
                            """xs=>xs.map(x=>x.getBoundingClientRect().top-x.previousElementSibling.getBoundingClientRect().bottom)"""
                        )
                        self.assertGreaterEqual(min(gaps), 10)
                        if route == "labs":
                            last = p.locator('[name="competencies"]')
                            total = p.locator("#catalog .panel").count()
                            last.select_option(index=1)
                            expect(p.locator("#catalog .panel").first).to_be_visible()
                            self.assertLess(p.locator("#catalog .panel").count(), total)
                            last.select_option(label="All")
                            expect(p.locator("#catalog .panel")).to_have_count(total)
                            self.assertGreaterEqual(
                                p.locator("#catalog .panel").first.bounding_box()["y"]
                                - last.evaluate("x=>x.getBoundingClientRect().bottom"),
                                10,
                            )

    def test_ai_browser(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.set_default_timeout(8000)
            p.get_by_role("link", name="Artificial Intelligence", exact=True).click()
            expect(p.locator(".ai-hero")).to_be_visible()
            p.get_by_role("link", name="Lab setup").click()
            lab = p.locator(".ai-retrieval")
            expect(lab).to_contain_text("Draft for review")
            lab.locator("select").select_option("1")
            expect(lab).to_contain_text("Abstain")
            lab.locator("select").select_option("2")
            lab.locator("input[type=text]").fill("database report")
            expect(lab).to_contain_text("[OBS-4]")
            lab.locator("input[type=checkbox]").check()
            expect(lab).to_contain_text("Abstain")
            p.get_by_role("link", name="Model training").click()
            p.get_by_text("Train model", exact=True).click()
            expect(p.locator(".metrics")).to_contain_text("96.4%")
            for width in (320, 1366):
                p.set_viewport_size({"width": width, "height": 840})
                self.assertFalse(
                    p.evaluate("document.documentElement.scrollWidth > innerWidth")
                )
            cutoff = p.get_by_label("Review threshold", exact=True)
            cutoff.fill("95")
            p.locator(".canary").click()
            expect(p.locator(".outcome")).to_contain_text("Recall below")
            cutoff.fill("40")
            p.locator(".canary").click()
            p.locator(".spike").click()
            expect(p.locator(".outcome")).to_contain_text("132 ms")
            p.locator(".back").click()
            expect(p.locator(".outcome")).to_contain_text("restored")
            p.get_by_text("Reset lab", exact=True).click()
            expect(p.locator(".ai-run")).to_be_hidden()
            p.goto(url + "/#ai/41/assessment")
            expect(p.get_by_role("alert")).to_contain_text("INC-AI-001")
            p.locator(".rail").first.get_by_text("Attempt Assessment").click()
            expect(p.locator("#assessment-start")).to_be_focused()
            root = p.locator(".ai-console")
            for value, msg in [("0", "Try again"), ("4.0", "Correct")]:
                root.locator("input[type=text]").fill(value)
                root.get_by_text("Check prediction").click()
                expect(root.locator("output")).to_contain_text(msg)
            root.locator(".ai-plot button").nth(3).click()
            expect(root.locator("#ai-y")).to_have_text("?")
            root.locator("#reveal").click()
            expect(root.locator("#ai-y")).to_have_text("2")
            root.locator("#reset").click()
            expect(root.locator("#ai-x")).to_have_text("2")
            expect(root.locator("#ai-y")).to_have_text("?")
            for kind in ("python", "notebook"):
                with p.expect_download() as dl:
                    p.locator("#save-" + kind).click()
                content = dl.value.path().read_text()
                if kind == "notebook":
                    content = json.loads(content)["cells"][1]["source"][0]
                self.assertEqual(content.strip(), COURSE[1]["code"])
            for i, q in enumerate(COURSE[1]["questions"]):
                form = p.locator(".quiz").nth(i)
                if i == 1:
                    form.locator("input").fill("0")
                    form.get_by_text("Check Answer").click()
                    form.get_by_text("Show hint").click()
                    expect(form).to_contain_text("Replace the argument")
                    form.locator("input").fill("1.00")
                else:
                    form.get_by_label(q["key"], exact=True).check()
                form.get_by_text("Check Answer").click()
                expect(form.locator("input").first).to_be_disabled()
            expect(p.locator("#review")).to_contain_text("Direct assessment")
            p.reload()
            expect(p.locator("#next")).to_contain_text("Next Topic")
            p.goto(url + "/#ai/knowledge")
            expect(p.locator("main")).to_contain_text("LAB-AI-001")
            p.locator("#ai-search").fill("missing")
            expect(p.locator(".ai-course .list-row")).to_be_hidden()
            p.locator("#ai-search").fill("LAB-AI")
            expect(p.locator(".ai-course .list-row")).to_be_visible()
            # The API test passes every gate separately. Fast-forward for mobile layout checks.
            with transaction() as db:
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                    [(5000 + n,) for n in ORDER[1:]],
                )
            p.set_viewport_size({"width": 320, "height": 830})
            for n in ORDER:
                p.goto(url + f"/#ai/{n}")
                expect(p.locator("h1")).to_have_text(COURSE[n]["title"])
                expect(p.locator(".quiz")).to_have_count(8 if n > 60 else 3)
                expect(p.locator(".ai-console")).to_be_visible()
                self.assertEqual(
                    p.evaluate(
                        """()=>[...document.querySelectorAll('html,.ai-console,.unit,.panel,.quiz')].filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+2).map(x=>x.className||x.tagName)"""
                    ),
                    [],
                    n,
                )
            self.assertEqual(errors, [])
