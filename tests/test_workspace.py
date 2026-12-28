"""Account boundaries, independent course progress and optional training cases."""

import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops.api import app
from allsafe_ops.db import ROOT, add_user, migrate, transaction
from allsafe_ops.night_shift import cases, paths
from allsafe_ops.recovery import backup, restore


class Workspace(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=folder))
        # Upgrade an actual v6 database with prior progress.
        db = sqlite3.connect(Path(folder) / "allsafe_ops.db")
        for file in sorted((ROOT / "migrations").glob("00[1-6]_*.sql")):
            db.executescript(file.read_text())
        db.close()
        self.users = []
        for name in ["analyst01", "analyst02"]:
            password = "temporary-test-only"
            add_user(name, password, "Learner")
            c = self.enterContext(TestClient(app, base_url="http://localhost"))
            c.headers["X-CSRF-Token"] = c.post(
                "/api/login", json={"name": name, "password": password}
            ).json()["csrf"]
            self.users.append(c)
        with transaction() as db:
            db.execute("INSERT INTO pathway(uid,unit,seconds) VALUES(1,1001,451)")
        migrate()
        self.client = self.users[0]
        self.revision = 0

    def test_files(self):
        c, other = self.users

        def preview(text, kind="csv"):
            return c.post(
                "/api/inventory/preview", json={"format": kind, "content": text}
            )

        a = preview(
            '\ufeffid,name,kind,needs,links\nbox,"Lab, North",Host,,nic\nnic,Ethernet,NIC,box,box\napp,Portal,Service,box;nic,'
        )
        self.assertEqual(a.status_code, 200, a.text)
        items = a.json()
        self.assertEqual(items[0]["name"], "Lab, North")
        self.assertEqual(items[2]["needs"], ["box", "nic"])
        self.assertEqual(preview(json.dumps(items), "json").json(), items)
        self.assertFalse(c.get("/api/inventory").json()["items"])
        data = {"revision": 0, "items": items}
        self.assertEqual(c.put("/api/inventory", json=data).status_code, 200)
        self.assertEqual(c.put("/api/inventory", json=data).status_code, 409)
        self.assertFalse(other.get("/api/inventory").json()["items"])
        for text in (
            "not csv",
            "id,name,kind\n1,Guest",
            "id,name,kind\n1,guest,Invalid",
        ):
            self.assertEqual(preview(text).status_code, 422)
        for invalid in (
            items + items,
            [dict(items[0], needs=["nic"]), *items[1:]],
            [dict(items[0], links=["unknown"])],
            [items[0]],
            [dict(items[2], needs=["app"])],
            [dict(items[0], links=[], id="<script>")],
        ):
            self.assertEqual(
                c.put(
                    "/api/inventory", json={"revision": 1, "items": invalid}
                ).status_code,
                422,
            )
        self.assertEqual(c.get("/api/inventory").json()["items"], items)
        c.headers.pop("X-CSRF-Token")
        self.assertEqual(c.put("/api/inventory", json=data).status_code, 403)

    def event(self, action, expected=200, **kw):
        r = self.client.post(
            "/api/night-shift", json={"action": action, "revision": self.revision, **kw}
        )
        self.assertEqual(r.status_code, expected, r.text[:200])
        if expected == 200:
            self.revision += 1
            self.assertEqual(r.json()["revision"], self.revision)
        return r.json()

    def test_restore_active_case_and_inventory(self):
        c = self.client
        saved = {
            "revision": 0,
            "items": [{"id": "box", "name": "M70q", "kind": "Host"}],
        }
        self.assertEqual(c.put("/api/inventory", json=saved).status_code, 200)
        self.event("start")
        case = self.event("choose", choice=0)
        stale = c.post(
            "/api/night-shift", json={"revision": 1, "action": "choose", "choice": 1}
        )
        self.assertEqual(stale.status_code, 409)

        folder = Path(os.environ["ALLSAFE_OPS_DATA"])
        archive = folder / "workspace.bin"
        password = "example recovery passphrase"
        backup(archive, password)
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(folder / "restored")):
            restore(archive, password)
            migrate()
            self.assertEqual(c.get("/api/inventory").status_code, 401)
            c.headers["X-CSRF-Token"] = c.post(
                "/api/login",
                json={"name": "analyst01", "password": "temporary-test-only"},
            ).json()["csrf"]
            self.assertEqual(c.get("/api/inventory").json()["items"][0]["id"], "box")
            overview = c.get("/api/overview").json()
            self.assertEqual(overview["campaign"]["active"], case["active"])
            self.assertEqual(overview["linux"][0]["seconds"], 451)
            self.assertTrue(self.event("choose", choice=0)["active"]["resolved"])

    def test_story(self):
        c, other = self.users
        start = c.get("/api/overview").json()
        self.assertEqual(start["linux"][0]["seconds"], 451)
        self.event("handover", 409, note="No case")
        for round_id in (0, 1):
            for i, case in enumerate(cases):
                open_case = self.event("start")
                path = paths[i]
                unit = path.order[round_id]
                self.assertEqual(open_case["active"]["unit"], unit)
                self.assertEqual(open_case["active"]["track"], path.track)
                self.assertNotIn("routes", open_case["cases"][i])
                self.event("start", 409)
                self.event("choose", 422, choice=2)
                step = self.event("choose", choice=round_id)
                self.assertEqual(step["evidence"], case["routes"][round_id][3])
                self.assertFalse(self.event("disable")["enabled"])
                self.event("choose", 409, choice=1)
                self.assertEqual(self.event("enable")["active"], step["active"])
                good = next(
                    j for j, v in enumerate(case["routes"][round_id][-1]) if v[-1]
                )
                self.assertFalse(
                    self.event("choose", choice=1 - good)["active"]["resolved"]
                )
                self.assertTrue(self.event("choose", choice=good)["active"]["resolved"])
                self.event("handover", 409, note="Missing assessment")
                # Pass using the real grader. The story cannot unlock a lesson.
                base = f"/api/{path.track}/{unit}"
                self.assertEqual(
                    c.get(f"/api/{path.track}/{unit + 1}").status_code, 403
                )
                for j, q in enumerate(path.course[unit]["questions"], 1):
                    value = q["key"]
                    if isinstance(value, str):
                        value = value.split("|")[0]
                    resp = c.post(base + f"/answers/{j}", json={"answer": value})
                    self.assertEqual(resp.status_code, 200, resp.text[:180])
                self.assertTrue(resp.json()["passed"])
                self.event("handover", 409, note="  ")
                completed = self.event(
                    "handover", note="Validated. Mara owns follow-up."
                )
                self.assertEqual(completed["history"][-1]["index"], i)
                self.assertIsNone(completed["active"])
                self.event("handover", 409, note="Duplicate")
        end = c.get("/api/overview").json()
        self.assertEqual(len(end["campaign"]["history"]), 10)
        self.assertNotIn("note", end["campaign"]["history"][0])
        archive = c.get("/api/overview?shift_history=1").json()["campaign"]["history"]
        self.assertEqual(archive[0]["note"], "Validated. Mara owns follow-up.")
        drafts = [a for a in end["articles"] if a["category"] == "Night Shift"]
        self.assertEqual(len(drafts), 10)
        self.assertTrue(all(d["status"] == "Draft" for d in drafts))
        self.assertFalse(other.get("/api/overview").json()["campaign"]["history"])
        self.assertEqual(start["quota"], end["quota"])
        self.assertEqual(start["runs"], end["runs"])


@unittest.skipUnless(os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "needs Chromium")
class Browser(unittest.TestCase):
    def test_inventory(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda err: errors.append(str(err)))
            p.set_default_timeout(6000)
            p.goto(url + "/#inventory")
            p.get_by_text("Load M70q example").click()
            p.get_by_text("Save inventory").click()
            expect(p.locator(".estate-graph button")).to_have_count(12)
            p.get_by_text("Simulate outage").click()
            p.get_by_text("Restore Immich").click()
            expect(p.locator(".outage")).to_contain_text("still requires Ubuntu")
            expect(p.locator("[data-node=isp]").first).to_have_attribute(
                "data-state", "Unaffected"
            )
            for key in (
                "host",
                "disk",
                "nic",
                "br",
                "apps",
                "dns",
                "fw",
                "proxy",
                "media",
                "photo",
                "cloud",
            ):
                p.locator(f"[data-invest=repair-{key}]").click()
            expect(p.locator(".outage")).to_contain_text("Recovery complete")
            p.get_by_text("Save recovery draft").click()
            record = p.get_by_text("Review recovery draft").get_attribute("href")
            draft_id = record.split("/")[-1]
            draft = p.request.get(f"{url}/api/knowledge/{draft_id}").json()
            self.assertEqual(draft["status"], "Draft")
            self.assertIn("Blocked attempts: 1", draft["body"])
            self.assertNotIn("vmbr0", draft["body"])
            p.get_by_text("End simulation").click()
            p.locator("#new-asset").click()
            dlg = p.locator("#asset-modal")
            dlg.locator("[name=id]").fill("asset9")
            dlg.locator("[name=name]").fill("VLAN <20>")
            dlg.locator("[name=kind]").select_option("VLAN")
            dlg.locator("[name=needs][value=br]").check()
            dlg.get_by_text("Save asset").click()
            expect(p.locator(".asset-detail")).to_contain_text("VLAN <20>")
            p.reload()
            p.locator("#asset-jump").select_option("asset9")
            p.get_by_text("Edit", exact=True).click()
            dlg.locator("[name=name]").fill("VLAN 30")
            dlg.get_by_text("Save asset").click()
            expect(p.locator(".asset-detail")).to_contain_text("VLAN 30")
            p.set_viewport_size({"width": 320, "height": 820})
            p.get_by_text("List view").click()
            self.assertLessEqual(
                p.evaluate("document.documentElement.scrollWidth"), 320
            )
            with p.expect_download() as download:
                p.locator("#export-assets").click()
            p.get_by_text("Delete asset").click()
            dlg.get_by_text("Delete", exact=True).click()
            expect(p.locator(".asset-list button")).to_have_count(12)
            for name, content, count in [
                ("lab.csv", b"id,name,kind\nv,VM2,VM", 1),
                ("restore.json", download.value.path().read_bytes(), 13),
            ]:
                p.locator("#load-assets").click()
                dlg.locator("input").set_input_files(
                    {"name": name, "mimeType": "text/plain", "buffer": content}
                )
                dlg.get_by_text("Review import").click()
                dlg.get_by_text("Replace inventory").click()
                expect(p.locator(".asset-list button")).to_have_count(count)
            self.assertEqual(errors, [])

    def test_shift(self):
        from playwright.sync_api import expect
        from test_navigation_browser import Navigation

        with Navigation().signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda err: errors.append(str(err)))
            p.set_default_timeout(6000)
            p.get_by_text("Open briefing", exact=False).click()
            p.get_by_text("Take case").click()
            p.locator("[data-choice='0']").click()
            expect(p.locator("#shift-task")).to_contain_text("df -i")
            p.reload()
            p.locator("[data-choice='1']").click()
            expect(p.locator(".decision-result")).to_contain_text("CPU")
            p.locator("[data-choice='0']").click()
            p.get_by_text("Continue assignment", exact=False).click()
            expect(p.locator(".study-strip")).to_be_visible()
            p.get_by_text("Focus", exact=True).click()
            expect(p.locator("article.unit > .panel:visible")).to_have_count(1)
            p.get_by_label("Next section", exact=True).click()
            p.locator(".save-part").click()
            expect(p.locator(".resume-part")).to_contain_text("Saved · 2")
            p.reload()
            p.locator(".resume-part").click()
            p.locator(".quiz-jump").click()
            expect(p.locator(".quiz").first).to_be_in_viewport()
            forms = p.locator(".quiz")
            for n, answer in enumerate(paths[0].course[1]["questions"]):
                form = forms.nth(n)
                if answer["kind"] == "choice":
                    form.get_by_label(answer["key"]).check()
                elif answer["kind"] == "match":
                    for j, label in enumerate(answer["key"]):
                        form.locator("select").nth(j).select_option(label=label)
                else:
                    form.locator("input").fill(answer["key"].split("|")[0])
                form.get_by_role("button", name="Check Answer").click()
                expect(form.locator(".good-text")).to_be_visible()
            expect(p.locator(".lesson-end")).to_contain_text("Assessment passed")
            p.get_by_text("Prepare handover", exact=True).click()
            p.get_by_text("Review evidence and decisions").click()
            expect(p.locator("#shift-task details")).to_contain_text("df -i")
            p.locator("#shift-note textarea").fill(
                "The worker recovered. Mara owns verification."
            )
            p.get_by_text("Submit handover").click()
            expect(p.locator(".after-action").first).to_contain_text("First responder")
            p.reload()
            expect(p.locator("#shift-task")).to_contain_text("Across the river")
            p.set_viewport_size({"width": 320, "height": 800})
            for path in paths:
                p.goto(url + f"/#{path.track}/1")
                # A hash change can leave the previous lesson visible until the API replies.
                expect(p.locator("h1")).to_have_text(path.course[1]["title"])
                expect(p.locator(".study-strip")).to_be_visible()
                if path.track in ("linux", "network", "sql"):
                    sql = path.track == "sql"
                    toggle = p.locator(
                        ".db > details > summary" if sql else ".course-toggle"
                    )
                    menu = p.locator(".dbnav" if sql else "#lesson-tools")
                    expect(menu).to_be_hidden()
                    toggle.click()
                    expect(menu).to_be_visible()
                    toggle.click()
                    expect(menu).to_be_hidden()
                p.locator(".focus-mode").click()
                p.locator(".quiz-jump").click()
                expect(p.locator(".quiz").first).to_be_visible()
                self.assertLessEqual(
                    p.evaluate("document.documentElement.scrollWidth"), 320
                )
            p.goto(url + "/#skills")
            expect(p.locator(".skill-track")).to_have_count(6)
            expect(p.locator(".skill-line")).to_have_count(21)
            expect(p.locator(".shift-awards .earned")).to_have_count(1)
            p.goto(url + "/#desk")
            p.locator("#practice-queue input").fill("LAB-PVE")
            expect(p.locator("#practice-queue output")).to_contain_text("1 matching")
            p.locator(".dispatch a").click()
            p.locator("#pause-game").click()
            expect(p.locator(".paths")).to_be_visible()
            expect(p.locator(".night-cover")).to_have_count(0)
            self.assertEqual(errors, [])
