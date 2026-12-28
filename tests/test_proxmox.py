"""Exercise all Proxmox gates and browser fixtures without a hypervisor."""

import os
import tempfile
import unittest
from collections import Counter
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops.api import app
from allsafe_ops.db import add_user, migrate, transaction
from allsafe_ops.network import evaluate
from allsafe_ops.proxmox import COURSE, HINTS, MODULES, ORDER


def wrong(q):
    if q["kind"] == "order":
        return q["key"][::-1]
    if q["kind"] == "multi":
        return q["key"][:1]
    if q["kind"] == "choice":
        return next(c for c in q["choices"] if c != q["key"])
    return "unrelated"


class Proxmox(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(COURSE), set(ORDER))
        self.assertEqual(ORDER[18::19], (55, 56, 57))
        self.assertEqual(
            Counter(u["stage"] for u in COURSE.values()), {1: 19, 2: 19, 3: 19}
        )
        self.assertEqual(
            Counter(u["module"] for u in COURSE.values() if not u["challenge"]),
            {m: 6 for m in MODULES},
        )
        self.assertEqual(len({u["ticket"] for u in COURSE.values()}), 57)
        for n, unit in COURSE.items():
            with self.subTest(unit=n):
                self.assertEqual(len(unit["questions"]), 8 if unit["challenge"] else 3)
                self.assertEqual(len(HINTS[n]), 2)
                self.assertTrue(
                    all(
                        unit[k]
                        for k in (
                            "theory",
                            "extra",
                            "mission",
                            "diagram",
                            "verify",
                            "rollback",
                            "reference",
                        )
                    )
                )
                self.assertGreaterEqual(len(unit["steps"]), 3)
                self.assertTrue(
                    all(len(pair) == 2 and all(pair) for pair in unit["observations"])
                )
                for q in unit["questions"]:
                    self.assertFalse(evaluate(q, wrong(q))[1])
                    self.assertTrue(q["hint"] and q["explanation"])
                    if isinstance(q["key"], str):
                        for variant in q["key"].split("|"):
                            self.assertTrue(evaluate(q, " " + variant + " ")[1])
                            if q["kind"] in {"command", "exact"}:
                                self.assertFalse(evaluate(q, variant.swapcase())[1])
                    else:
                        self.assertTrue(evaluate(q, q["key"])[1])

    def test_all_gates(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        migrate()
        add_user("trainee", "test-password-only", "Learner")
        with transaction() as db:
            db.executemany(
                "INSERT INTO pathway(uid,unit,seconds) VALUES(1,?,93)",
                [(1,), (1001,), (2001,), (3001,)],
            )
        client = self.enterContext(TestClient(app, base_url="http://localhost"))

        def login():
            client.headers["X-CSRF-Token"] = client.post(
                "/api/login", json={"name": "trainee", "password": "test-password-only"}
            ).json()["csrf"]

        login()
        start = client.get("/api/overview").json()
        self.assertEqual([u["id"] for u in start["proxmox"] if u["unlocked"]], [1])
        for index, n in enumerate(ORDER):
            path = f"/api/proxmox/{n}"
            with self.subTest(n=n):
                next_id = ORDER[index + 1] if index + 1 < len(ORDER) else None
                lesson = client.get(path).json()
                self.assertEqual(lesson["next"], next_id)
                for q in lesson["questions"]:
                    self.assertFalse({"key", "hint", "explanation"} & set(q))
                if next_id:
                    locked = f"/api/proxmox/{next_id}"
                    self.assertEqual(client.get(locked).status_code, 403)
                    self.assertEqual(
                        client.post(
                            locked + "/answers/1", json={"answer": "x"}
                        ).status_code,
                        403,
                    )
                for i, q in enumerate(COURSE[n]["questions"], 1):
                    target = path + "/answers/" + str(i)
                    key = q["key"]
                    value = key.split("|")[0] if isinstance(key, str) else key
                    if i == 1 or (n > 54 and i == 2):
                        response = client.post(target, json={"answer": wrong(q)}).json()
                        self.assertFalse(response["result"]["correct"])
                        self.assertEqual(
                            client.post(path + f"/hints/{i}").status_code, 200
                        )
                        if i == 1:
                            retry = (target, value)
                        continue
                    result = client.post(target, json={"answer": value}).json()
                    self.assertTrue(result["result"]["correct"])
                    self.assertFalse(result["passed"])
                self.assertFalse(client.get(path).json()["passed"])
                result = client.post(
                    retry[0], json={"answer": retry[1], "direct": True}
                ).json()
                self.assertTrue(result["passed"])
                self.assertEqual(result["score"], 87 if n > 54 else 100)
                self.assertEqual(
                    result["method"],
                    "Practical challenge" if n > 54 else "Direct assessment",
                )
                self.assertEqual(
                    client.post(retry[0], json={"answer": retry[1]}).json()["retries"],
                    1,
                )
        client.post("/api/logout")
        login()
        end = client.get("/api/overview").json()
        self.assertEqual(
            len(
                [
                    a
                    for a in end["articles"]
                    if a["status"] == "Draft" and a["category"].startswith("Proxmox /")
                ]
            ),
            57,
        )
        self.assertTrue(all(t["passed"] for t in end["proxmox"]))
        self.assertEqual(sum(d["checks"] for d in end["activity"]), 186 + 57)
        for name in ("linux", "network", "sql", "homelab"):
            self.assertEqual(start[name], end[name])

    @unittest.skipUnless(
        os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "requires Chromium"
    )
    def test_browser(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda exc: errors.append(str(exc)))
            p.set_default_timeout(10000)
            expect(p.locator(".paths .path-card")).to_have_count(6)
            p.get_by_role("link", name="Proxmox VE Administration", exact=True).click()
            expect(p.locator("main")).to_contain_text("No upgrade required")
            p.get_by_text("View Roadmap", exact=True).click()
            expect(p.locator(".rail li")).to_have_count(57)
            p.goto(url + "/#proxmox/19/assessment")
            expect(p.get_by_role("alert")).to_contain_text("INC-PVE-001")
            p.locator(".rail").first.get_by_text("Attempt Assessment").click()
            expect(p.locator("#assessment-start")).to_be_focused()
            p.locator("[data-inspect]").first.click()
            expect(p.locator(".sim pre")).to_contain_text("9.2.4")
            p.locator("[data-note]").click()
            self.assertIn("9.2.4", p.locator("#takeaway").input_value())
            p.locator(".unit summary").first.click()
            p.locator("#resolution").fill("Baseline recorded")
            p.locator("#case-save").click()
            expect(p.locator("#toast")).to_contain_text("Practice ticket saved")
            p.locator("#to-board").click()
            expect(p.locator("#toast")).to_contain_text("Added work item")
            first = p.locator(".quiz").first
            first.locator("input").fill("9.3")
            first.get_by_text("Check Answer").click()
            first.get_by_text("Show hint").click()
            expect(first).to_contain_text("installed manager")
            for i, value in enumerate(["9.2.4", "uname -r", " VE 9.3 "]):
                form = p.locator(".quiz").nth(i)
                if i == 1:
                    form.get_by_label(value, exact=True).check()
                else:
                    form.locator("input").fill(value)
                form.get_by_text("Check Answer").click()
                expect(form.locator("input").first).to_be_disabled()
            expect(p.locator("#review")).to_contain_text("Direct assessment")
            p.reload()
            expect(p.locator("#resolution")).to_have_value("Baseline recorded")
            expect(p.locator("#next")).to_contain_text("Next Topic")
            p.goto(url + "/#proxmox/knowledge")
            expect(p.locator("#runbooks")).to_contain_text("LAB-PVE-001")
            with transaction() as db:
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                    [(4000 + n,) for n in ORDER[1:]],
                )
            p.set_viewport_size({"width": 320, "height": 830})
            for n in ORDER:
                p.goto(url + f"/#proxmox/{n}")
                expect(p.locator("h1")).to_have_text(COURSE[n]["title"])
                expect(p.locator(".quiz")).to_have_count(8 if n > 54 else 3)
                p.locator("[data-inspect]").last.click()
                expect(p.locator(".sim pre")).to_contain_text(
                    COURSE[n]["observations"][1][1]
                )
                if n <= 54:
                    widget = p.locator(".pve-console fieldset").first
                    expect(widget).to_be_visible()
                    selector = widget.locator("select")
                    if selector.count():
                        result = widget.locator("output")
                        initial = result.inner_text()
                        selector.select_option(index=1)
                        expect(result).not_to_have_text(initial)
                        p.locator("[data-reset]").click()
                        expect(result).to_have_text(initial)
                if n == 20:
                    expect(p.locator(".sim output")).to_contain_text("4.00 days")
                    p.locator(".sim input").last.fill("8")
                    expect(p.locator(".sim output")).to_contain_text("2.00 days")
                if n == 44:
                    p.locator(".sim input").last.fill("1")
                    expect(p.locator(".sim output")).to_contain_text("No quorum")
                if n > 54:
                    drill = p.locator(".drill")
                    drill.get_by_text("Run checks").click()
                    expect(drill.locator("output")).not_to_contain_text("Checks passed")
                    for field in drill.locator("select").all():
                        field.select_option(index=field.locator("option").count() - 1)
                    drill.get_by_text("Run checks").click()
                    expect(drill.locator("output")).to_contain_text("Checks passed")
                    drill.get_by_text("Reset drill").click()
                    expect(drill.locator("output")).to_be_empty()
                overflow = p.evaluate(
                    """() => [...document.querySelectorAll('html,.quiz,.sim,.panel,.drill')].filter(n=>n.clientWidth&&n.scrollWidth>n.clientWidth+2).map(n=>n.className)"""
                )
                self.assertEqual(overflow, [], n)
            p.goto(url + "/#proxmox/stats")
            expect(p.locator("main")).to_contain_text("pathway complete")
            self.assertEqual(errors, [])
