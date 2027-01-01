"""Exercise keyboard navigation and reflow on the authenticated web application."""

import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from contextlib import contextmanager
from unittest.mock import patch

from allsafe_ops.db import add_user, migrate


@unittest.skipUnless(
    os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "requires Playwright and Chromium"
)
class Navigation(unittest.TestCase):
    @contextmanager
    def signed_in(self):
        from playwright.sync_api import expect, sync_playwright

        with (
            tempfile.TemporaryDirectory() as folder,
            patch.dict(os.environ, ALLSAFE_OPS_DATA=folder),
        ):
            migrate()
            password = secrets.token_urlsafe(18)
            add_user("operator", password, "Administrator")
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                number = sock.getsockname()[1]
            url = f"http://127.0.0.1:{number}"
            proc = subprocess.Popen(
                [sys.executable, "-m", "allsafe_ops", "serve", "--port", str(number)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                for _ in range(60):
                    try:
                        urllib.request.urlopen(url + "/health", timeout=1).close()
                        break
                    except OSError:
                        time.sleep(0.1)
                with sync_playwright() as pw:
                    browser = pw.chromium.launch(
                        executable_path=os.getenv("ALLSAFE_OPS_CHROMIUM")
                        or shutil.which("chromium"),
                        args=["--no-sandbox"],
                    )
                    page = browser.new_page()
                    page.goto(url)
                    page.get_by_label("Username").fill("operator")
                    page.get_by_label("Password").fill(password)
                    page.get_by_role("button", name="Sign in").press("Enter")
                    nav = page.get_by_role("navigation", name="Main navigation")
                    expect(nav).to_be_visible()
                    yield page, url
                    browser.close()
            finally:
                proc.terminate()
                proc.wait(timeout=10)

    def test_modules_at_desktop_and_mobile_widths(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, _):
            nav = page.get_by_role("navigation", name="Main navigation")
            menu = page.get_by_role("button", name="Toggle navigation")
            expect(nav).to_be_visible()
            links = nav.get_by_role("link").all_text_contents()
            self.assertEqual(len(links), 17)
            self.assertIn("Career readiness", links)
            for width in (1280, 320):
                page.set_viewport_size({"width": width, "height": 800})
                for title in links[1:] + links[:1]:
                    with self.subTest(width=width, module=title):
                        if width == 320:
                            menu.press("Enter")
                            expect(menu).to_have_attribute("aria-expanded", "true")
                            expect(nav.locator('[aria-current="page"]')).to_be_focused()
                        dest = nav.get_by_role("link", name=title, exact=True)
                        dest.press("Enter")
                        expect(page).to_have_title(title + " · Allsafe Ops")
                        expect(page.get_by_role("main")).to_be_focused()
                        expect(
                            page.locator("#navigation [aria-current=page]")
                        ).to_have_text(title)
                        self.assertLessEqual(
                            page.evaluate("document.documentElement.scrollWidth"),
                            width,
                        )
                        if width == 320:
                            expect(menu).to_have_attribute("aria-expanded", "false")
                            expect(nav).to_be_hidden()
                        if width == 320:
                            for region in page.locator(".kanban, .table-wrap").all():
                                if region.evaluate(
                                    "el => el.scrollWidth > el.clientWidth"
                                ):
                                    self.assertEqual(
                                        region.get_attribute("tabindex"), "0"
                                    )
                                    region.focus()
                                    expect(region).to_be_focused()
            menu.press("Enter")
            page.keyboard.press("Escape")
            expect(menu).to_be_focused()
            expect(nav).to_be_hidden()
            page.get_by_role("link", name="Skip to content").press("Enter")
            expect(page.get_by_role("main")).to_be_focused()
            self.assertTrue(page.url.endswith("#dashboard"))

    def test_learning_tracks(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            page.set_default_timeout(6000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.get_by_role("link", name="Linux System Administration").click()
            expect(page).to_have_url(url + "/#linux")
            page.get_by_role(
                "link", name="Analyst Development Program", exact=True
            ).last.click()
            expect(page).to_have_url(url + "/#roadmap")
            page.locator('a[href="#scenario/handoff-permissions"]').first.click()
            expect(page.locator("h1")).to_have_text("Restore the shift handoff")
            page.locator(".brand").click()
            page.get_by_role("link", name="Network Administration", exact=True).click()
            expect(page.locator(".course-nav a")).to_have_count(8)
            page.get_by_text("View Roadmap", exact=True).click()
            expect(page.locator(".rail li")).to_have_count(57)
            expect(page.locator(".rail a")).to_have_count(1)
            page.goto(url + "/#network/19")
            page.reload()
            expect(page.get_by_role("alert")).to_contain_text("INC-NET-001")
            expect(page.locator(".quiz")).to_have_count(0)
            page.locator(".rail a").first.click()
            expect(page.locator(".unit h2")).to_have_count(11)
            page.locator(".device-node").last.click()
            expect(page.locator(".device")).to_contain_text("Nextcloud")
            page.get_by_text("Full screen", exact=True).click()
            page.get_by_text("Exit full screen", exact=True).click()
            page.get_by_text("Next packet", exact=True).click()
            expect(page.locator(".packet")).to_contain_text("2/4")
            page.get_by_text("Before change", exact=True).click()
            expect(page.locator(".packet")).to_contain_text("Block")
            expect(page.locator(".device-node").nth(1)).to_contain_text(
                "Staff WLAN disabled"
            )
            page.get_by_role("button", name="Zoom in").click()
            page.get_by_role("button", name="Fit", exact=True).click()
            page.get_by_text("Physical view", exact=True).click()
            expect(page.locator(".device-node").last).to_contain_text("Ethernet")
            page.get_by_text("Show next hint", exact=True).click()
            expect(page.locator("#hints")).to_contain_text("physical distance")
            box = page.locator("[data-check]").first
            box.check()
            expect(box).to_be_enabled()
            forms = page.locator(".quiz")

            def check(i):
                forms.nth(i).get_by_role("button", name="Check Answer").click()

            forms.first.get_by_label("Switch").check()
            check(0)
            expect(forms.first.get_by_text("Incorrect. Try again.")).to_be_visible()
            forms.first.get_by_text("Show hint").click()
            expect(forms.first).to_contain_text("Follow the first arrow.")
            forms.nth(1).get_by_label("Short answer").fill(" eth0 ")
            check(1)
            for i, s in enumerate(
                ["Nearby accessories", "Wireless LAN", "Multiple sites"]
            ):
                forms.nth(2).locator("select").nth(i).select_option(label=s)
            check(2)
            forms.nth(3).get_by_label("VPN").check()
            check(3)
            expect(page.locator(".quiz-score")).to_contain_text("60%")
            page.reload()
            expect(box).to_be_checked()
            expect(forms.first.get_by_label("Switch")).to_be_checked()
            forms.first.get_by_label("Laptop").check()
            check(0)
            expect(page.locator(".quiz-score")).to_contain_text(
                "80% · 4 of 5 attempted"
            )
            expect(page.get_by_text("Next Topic · Locked")).to_be_disabled()
            forms.nth(4).get_by_label("Switch").check()
            check(4)
            expect(page.locator(".quiz-score")).to_contain_text("80% · Passed")
            page.reload()
            expect(forms.first.get_by_label("Laptop")).to_be_disabled()
            page.get_by_text("Next Topic", exact=True).click()
            expect(page.locator("h1")).to_have_text("Network Topologies")
            self.assertEqual(errors, [])

    def test_records_and_tools(self):
        from playwright.sync_api import expect

        from allsafe_ops.db import transaction
        from allsafe_ops.pathway import ORDER

        with self.signed_in() as (page, url):
            page.set_default_timeout(6000)

            def lesson(n):
                page.goto(url + f"/#network/{n}")
                expect(page.locator("h1")).to_have_text(COURSE[n]["title"])

            from allsafe_ops.pathway import COURSE

            lesson(1)
            page.locator(".unit details").first.locator("summary").click()
            page.locator("#resolution").fill("Confirmed local route")
            page.locator("#case-state").select_option("Resolved")
            page.locator("#case-save").click()
            expect(page.locator("#toast")).to_have_text("Practice ticket saved.")
            page.locator("#to-board").click()
            expect(page.locator("#toast")).to_contain_text("Added work item")
            page.locator("#takeaway").fill("Confirm the upload path")
            page.locator("#kind").select_option("Runbook")
            page.locator("#kms").click()
            markdown = page.get_by_label("Article Markdown")
            expect(markdown).to_be_visible()
            self.assertIn("Confirm the upload path", markdown.input_value())
            self.assertIn("mermaid", markdown.input_value())
            page.get_by_text("Preview", exact=True).click()
            diagram = page.frame_locator("iframe").first.locator("main")
            expect(diagram).to_have_attribute(
                "aria-label", "Rendered diagram", timeout=12000
            )
            with transaction() as db:
                self.assertEqual(
                    db.execute("SELECT status FROM articles").fetchone()[0], "Draft"
                )
                self.assertEqual(
                    db.execute("SELECT tags FROM tasks").fetchone()[0], "SR-NET-101"
                )
                # Isolate layout and tool coverage from the API journey test.
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-12-01') ON CONFLICT DO UPDATE SET completed=excluded.completed",
                    [(n,) for n in ORDER],
                )
            page.goto(url + "/#desk")
            expect(page.locator("main")).to_contain_text("SR-NET-101")
            page.goto(url + "/#network/knowledge")
            page.locator("#net-search").fill("upload")
            expect(page.locator("#net-results")).to_contain_text("Runbook")
            page.goto(url + "/#network/maps")
            page.locator("#maps").select_option("29")
            expect(page.locator(".device-node").first).to_contain_text("Guest phone")
            page.goto(url + "/#network/stats")
            expect(page.locator("main")).to_contain_text("pathway complete")
            lesson(7)
            page.get_by_text("Calculate", exact=True).click()
            expect(page.locator("output")).to_contain_text("192.168.40.127")
            lesson(25)
            page.get_by_text("Test packet", exact=True).click()
            expect(page.locator("output")).to_contain_text("ALLOW")
            page.get_by_text("Reverse rule order").click()
            expect(page.locator("output")).to_contain_text("BLOCK")
            lesson(26)
            page.get_by_text("Managed switching · extended lab", exact=True).click()
            expect(
                page.get_by_text("Repeat Topic 26 (virtual lab) first.", exact=False)
            ).to_be_visible()
            lesson(31)
            page.locator(".practice select").select_option("ARP")
            page.get_by_text("Inspect header").click()
            expect(page.locator("output")).to_contain_text("Correct")
            lesson(40)
            page.get_by_text("Find route", exact=True).click()
            expect(page.locator("output")).to_contain_text("10.10.10.3")
            lesson(55)
            for cmd in ("curl files", "fix route", "fix dns", "curl files"):
                page.locator("[name=cmd]").fill(cmd)
                page.locator("[name=cmd]").press("Enter")
            expect(page.get_by_role("log")).to_contain_text("Connection failed")
            expect(page.get_by_role("log")).to_contain_text("200 OK")
            lesson(56)
            page.get_by_text("Test frame", exact=True).click()
            expect(page.locator("output").first).to_contain_text("PASS")
            page.get_by_text("Deploy and test six virtual clients").click()
            expect(page.locator(".deploy output")).to_contain_text("Guest · No lease")
            page.get_by_label("Trunk VLANs").fill("10,20,30,40,50,60")
            page.get_by_text("Deploy and test six virtual clients").click()
            expect(page.locator(".deploy output")).to_contain_text(
                "Guest · 10.10.50.100 · HTTPS BLOCK"
            )
            expect(page.locator(".deploy output")).to_contain_text(
                "Trusted · 10.10.20.100 · HTTPS HTTP 200"
            )
            lesson(57)
            page.get_by_label("Backend A", exact=True).uncheck()
            page.get_by_text("Test new request", exact=True).click()
            expect(page.locator("output").last).to_contain_text(
                "HTTP 200 via backend B"
            )
            page.get_by_label("Office return route").uncheck()
            page.get_by_text("Test new request", exact=True).click()
            expect(page.locator("output").last).to_contain_text("missing office route")
            for n in ORDER:
                lesson(n)
                expect(page.locator(".device-node").first).to_be_visible()
                for width in (320, 1280):
                    page.set_viewport_size({"width": width, "height": 850})
                    overflow = page.evaluate("""() => [...document.querySelectorAll("html, .unit .panel, .net-evidence, .quiz, .practice")]
                       .filter(n=>n.clientWidth && n.scrollWidth>n.clientWidth+2).map(n=>n.className)""")
                    self.assertEqual(overflow, [], (n, width))

    def test_linux_acceleration(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            page.set_default_timeout(7000)
            page.get_by_role(
                "link", name="Linux System Administration", exact=True
            ).click()
            expect(page.locator(".course-nav a")).to_have_count(11)
            page.get_by_text("View Roadmap", exact=True).click()
            expect(page.locator(".rail li")).to_have_count(57)
            page.goto(url + "/#linux/19/assessment")
            expect(page.get_by_role("alert")).to_contain_text("INC-LNX-001")
            page.locator(".rail").first.get_by_text(
                "Attempt Assessment", exact=True
            ).click()
            expect(page.locator("#assessment-start")).to_be_in_viewport()
            page.set_viewport_size({"width": 320, "height": 850})
            forms = page.locator(".quiz")

            def check(i):
                forms.nth(i).get_by_role("button", name="Check Answer").click()

            forms.first.get_by_label("gateway").check()
            check(0)
            forms.first.get_by_text("Show hint").click()
            expect(forms.first).to_contain_text("Read the first response")
            forms.first.get_by_label("fin01").check()
            check(0)
            for i, value in enumerate(["uname -r", "x86_64", "12"], 1):
                forms.nth(i).locator("input").fill(value)
                check(i)
            expect(page.locator(".quiz-score")).to_contain_text("4 of 5 attempted")
            for i, value in enumerate(
                ["Collect symptoms", "Design permanent fix", "Restore service"]
            ):
                forms.last.locator("select").nth(i).select_option(label=value)
            check(4)
            expect(page.locator("#review")).to_contain_text("Direct assessment")
            expect(page.locator("#linux-status")).to_have_text("Completed")
            expect(page.get_by_label("Pathway progress")).to_have_js_property(
                "value", 1
            )
            page.reload()
            expect(page.locator(".quiz-score")).to_contain_text("80% · Passed")
            page.get_by_text("Review your KMS draft").click()
            expect(page.get_by_label("Article Markdown")).to_have_value(
                re.compile(".*Gotchas", re.DOTALL)
            )
            page.get_by_text("Preview", exact=True).click()
            expect(
                page.frame_locator("iframe").first.locator("main")
            ).to_have_attribute("aria-label", "Rendered diagram", timeout=12000)
            page.goto(url + "/#linux/terminal")
            command = page.get_by_label("Linux command")
            command.fill("touch persistent")
            command.press("Enter")
            expect(page.get_by_role("log")).to_contain_text("touch persistent")
            page.reload()
            command.fill("ls")
            command.press("Enter")
            expect(page.get_by_role("log")).to_contain_text("note\npersistent")
            page.get_by_text("Reset exercise").click()
            expect(page.get_by_role("log")).to_contain_text("Ready.")
            page.goto(url + "/#desk")
            page.locator('a[href="#linux/1"]').click()
            expect(page.locator("h1")).to_have_text(
                "Introduction to Linux Administration"
            )
            page.locator("#bookmark").click()
            expect(page.locator("#toast")).to_contain_text("Saved command reference")
            page.goto(url + "/#linux/knowledge")
            page.get_by_role("searchbox").fill("uname")
            expect(page.locator(".library")).to_contain_text("Command reference")

    def test_linux_units_and_tools(self):
        from playwright.sync_api import expect

        from allsafe_ops.db import transaction
        from allsafe_ops.linux import COURSE, ORDER

        with self.signed_in() as (page, url):
            page.set_default_timeout(7000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            with transaction() as db:
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                    [(n + 1000,) for n in ORDER],
                )
            for n in ORDER:
                page.goto(url + f"/#linux/{n}")
                expect(page.locator("h1")).to_have_text(COURSE[n]["title"])
                expect(page.locator(".unit h2")).to_have_count(12)
                expect(page.locator(".device-node").first).to_be_visible()
                expect(page.get_by_label("Linux command")).to_be_enabled()
                for width in (320, 1280):
                    page.set_viewport_size({"width": width, "height": 850})
                    overflow = page.evaluate("""() => [...document.querySelectorAll("html, .unit .panel, .net-evidence, .quiz, .practice")]
                     .filter(n=>n.clientWidth && n.scrollWidth>n.clientWidth+2).map(n=>[n.className,n.scrollWidth,n.clientWidth])""")
                    self.assertEqual(overflow, [], (n, width))
                box = page.locator(".practice")
                if n == 10:
                    box.get_by_label("Octal").fill("2770")
                    expect(box.get_by_label("Symbolic")).to_have_value("rwxrws---")
                if n == 16:
                    box.get_by_text("Preview schedule").click()
                    expect(box.locator("output")).to_contain_text("+08:00")
                if n == 18:
                    page.locator("[data-reference] summary").first.click()
                    expect(page.locator("[data-reference] div").first).to_contain_text(
                        "Official reference"
                    )
                if n == 20:
                    box.locator("textarea").fill(
                        "UUID=LAB-42 /srv/data ext4 defaults 0 2"
                    )
                    box.get_by_text("Validate change").click()
                    expect(box.locator("output")).to_contain_text("Approved")
                if n == 23:
                    box.get_by_role("combobox").first.select_option(
                        label="Lesson evidence"
                    )
                    box.get_by_role("searchbox").fill("EROFS")
                    expect(box.locator("output")).to_have_text("12:00:04 Immich EROFS")
                if n == 34:
                    box.get_by_text("Run script").click()
                    expect(box.locator("output")).to_contain_text("Exit status 1")
                if n == 54:
                    for i in [1, 2]:
                        box.get_by_text("Receive F17").click()
                        expect(box.locator("fieldset output")).to_contain_text(
                            f"{i} observations · 1 incident"
                        )
                    box.get_by_text("Approve simulated rollback").click()
                    expect(box.locator("fieldset output")).to_contain_text("HTTP 200")
            page.goto(url + "/#linux/stats")
            expect(page.locator("main")).to_contain_text(
                "Simulated practical challenge passed · 3/3"
            )
            self.assertEqual(errors, [])

    def test_career_readiness(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.get_by_role("link", name="Career readiness", exact=True).press("Enter")
            expect(page.get_by_role("heading", name="Career readiness")).to_be_visible()
            expect(page.locator(".evidence-overview")).to_contain_text(
                "0 of 17 targets met"
            )
            expect(page.locator(".evidence-next a")).to_have_attribute(
                "href", "#linux/1"
            )
            rows = page.locator(".evidence-row")
            expect(rows).to_have_count(17)
            page.get_by_role("link", name="Linux Application Support Engineer").click()
            expect(rows).to_have_count(14)
            page.get_by_role("link", name="All skills").click()
            expect(rows).to_have_count(56)
            search = page.get_by_label("Find a skill")
            search.fill("nothing here")
            expect(page.get_by_text("No skills match.", exact=False)).to_be_visible()
            search.fill("permissions")
            target = page.locator(".evidence-row:visible")
            expect(target).to_have_count(1)
            page.route(
                "**/api/competencies/*/history", lambda route: route.abort(), times=1
            )
            target.locator("summary").press("Enter")
            expect(target.get_by_text("Could not load evidence.")).to_be_visible()
            target.get_by_role("button", name="Try again").click()
            expect(
                target.get_by_text("No recorded evidence yet.", exact=False)
            ).to_be_visible()
            for width in (1280, 768, 360, 320):
                page.set_viewport_size({"width": width, "height": 800})
                self.assertLessEqual(
                    page.evaluate("document.documentElement.scrollWidth"), width
                )
            page.get_by_label("Filter evidence").select_option("covered")
            expect(target).to_have_count(0)
            page.get_by_role("combobox", name="Readiness profile").select_option(
                "linux-admin"
            )
            expect(rows).to_have_count(17)
            page.locator(".evidence-next a").click()
            expect(page).to_have_url(url + "/#linux/1")
            expect(page.locator("article.unit")).to_be_visible()
            self.assertEqual(errors, [])

    def test_offline_readiness_after_a_pass(self):
        from playwright.sync_api import expect
        from allsafe_ops.network import Answer, systems

        with self.signed_in() as (page, url):
            for number, question in enumerate(systems.course[1]["questions"], 1):
                key = question["key"]
                answer = key if isinstance(key, list) else key.split("|")[0]
                systems.grade(1, number, Answer(answer=answer), {"id": 1})
            page.goto(url + "/#readiness")
            expect(page.locator(".evidence-overview")).to_contain_text(
                "1 of 17 skills assessed"
            )
            expect(page.locator(".evidence-next a")).to_have_attribute(
                "href", "#linux/2"
            )
            first = page.locator(".evidence-row").first
            first.locator("summary").press("Enter")
            expect(first.get_by_text("Passed · L1", exact=False)).to_be_visible()
            expect(
                first.get_by_role("link", name="Build a log inventory")
            ).to_have_attribute("href", "#scenario/log-inventory")

    def test_work_samples(self):
        from playwright.sync_api import expect
        from allsafe_ops import db, placements

        with self.signed_in() as (page, url):
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.get_by_role("link", name="Competency Assessment", exact=True).click()
            page.get_by_role("link", name="Practical placements", exact=True).click()
            expect(page.locator(".placement-option")).to_have_count(
                len(placements.MODULES)
            )

            def reflow():
                for width in (1280, 360, 320):
                    page.set_viewport_size({"width": width, "height": 840})
                    self.assertLessEqual(
                        page.evaluate("document.documentElement.scrollWidth"), width
                    )

            reflow()
            search = page.get_by_label("Find a work sample")
            search.fill("linux/37")
            expect(page.locator(".placement-option:visible")).to_have_count(1)
            page.get_by_label("Latest attempt").select_option("active")
            expect(page.locator(".placement-option:visible")).to_have_count(0)
            page.get_by_label("Latest attempt").select_option("new")
            search.fill("payments")
            page.get_by_role(
                "link", name=re.compile("Reconcile duplicate payments")
            ).click()
            page.get_by_text("Study the mechanism", exact=False).click()
            reflow()
            page.get_by_role("button", name="Start independently").click()
            expect(page.locator("form.placement")).to_be_visible()
            reflow()
            with db.transaction() as conn:
                case = placements.current(
                    conn.execute("SELECT * FROM placements").fetchone()
                )
            self.assertNotIn(case.reference, page.locator("main").inner_text())
            page.locator('[name="finding"]').fill(case.finding)
            page.locator('[name="work"]').fill(case.reference)
            page.get_by_role("button", name="Save draft").click()
            expect(page.locator(".placement-status")).to_have_text("Draft saved")
            page.reload()
            expect(page.locator('[name="work"]')).to_have_value(case.reference)
            page.get_by_role("button", name="Test change").click()
            expect(page.locator("#sample-output")).to_contain_text("total (cents)")
            measure = case.run(case.reference).measurement
            page.locator('[name="verification"]').fill(measure)
            page.locator('[name="rollback"]').fill(case.fallback)
            page.locator('[name="handover"]').fill(
                f"Verified {case.asset} with {measure} cents. Retain {case.fallback}."
            )
            page.get_by_role("button", name="Submit for assessment").click()
            expect(page.get_by_role("heading", name="Passed · L3")).to_be_visible()
            expect(page.get_by_role("link", name="Download handover")).to_be_visible()
            reflow()
            page.goto(url + "/#readiness/application-support")
            row = page.locator(".evidence-row").filter(
                has_text="Queries and reconciliation"
            )
            row.locator("summary").press("Enter")
            expect(row.get_by_text("passed · L3", exact=False)).to_be_visible()
            row.get_by_role("link", name="Open placement").click()
            page.get_by_role("button", name="Start guided exercise").click()
            expect(page.locator("#sample-help")).to_contain_text("Hint 1")
            page.once("dialog", lambda dialog: dialog.accept())
            page.get_by_role("button", name="Surrender").click()
            expect(page.get_by_role("heading", name="Surrendered")).to_be_visible()
            self.assertEqual(errors, [])

    def test_incident_simulator(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, _):
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))

            def click(name):
                page.get_by_role("button", name=name, exact=True).click()

            def layout():
                for width in (320, 360, 1280):
                    page.set_viewport_size({"width": width, "height": 800})
                    self.assertLessEqual(
                        page.evaluate("document.documentElement.scrollWidth"), width
                    )

            page.get_by_role("link", name="Incident Simulator", exact=True).click()
            page.locator("select[name=difficulty]").select_option("beginner")
            layout()
            click("Start incident")
            expect(page.get_by_role("button", name="Accept ticket")).to_be_visible()
            layout()
            click("Accept ticket")
            click("Record hypothesis and planned test")
            page.get_by_label("Planned diagnostic test").select_option("status")
            page.get_by_label("Hypotheses investigated").fill(
                "Test whether a listener is available."
            )
            click("Test a client transaction")
            click("Compare monitoring and control route")
            click("Inspect service and listener")
            expect(page.locator(".incident-message")).to_contain_text("stopped")
            page.locator("[data-attach]").first.click()
            expect(page.locator("textarea[name=evidence]")).to_have_value(
                re.compile("stopped")
            )
            page.get_by_label("Incident summary").fill("Synthetic case <draft>")
            click("Save draft")
            expect(page.locator(".incident-message")).to_have_text("Draft saved")
            page.reload()
            expect(page.get_by_label("Incident summary")).to_have_value(
                "Synthetic case <draft>"
            )
            expect(page.get_by_label("Planned diagnostic test")).to_have_value("status")
            click("Pause")
            click("Resume investigation")
            layout()
            page.locator("#mock-setting").select_option("service")
            page.locator("#mock-value").select_option("running")
            click("Apply change")
            expect(page.locator(".incident-message")).to_contain_text("running")
            page.locator("#attach-field").select_option("resolution")
            page.locator("[data-attach]").first.click()
            click("Test a client transaction")
            expect(page.locator(".incident-message")).to_contain_text("201")
            page.locator("#attach-field").select_option("verification")
            page.locator("[data-attach]").first.click()
            click("Test guest access")
            click("Inspect startup configuration")
            page.get_by_label("Primary mechanism").select_option("service")
            page.get_by_label("Initial client POST status").select_option("502")
            for field in page.locator("#mock-report textarea").all():
                if not field.input_value():
                    field.fill(
                        "Synthetic observations for " + field.get_attribute("name")
                    )
            click("Submit report")
            expect(page.get_by_role("heading", name="Incident debrief")).to_be_visible()
            expect(page.locator(".incident-status")).to_contain_text("Resolved")
            grade = page.locator(".incident-grade")
            expect(grade).to_contain_text("Independent simulation")
            expect(grade.locator("details")).to_have_count(7)
            grade.get_by_text("Root cause", exact=True).click()
            expect(grade).to_contain_text("Cite pre-repair probes")
            layout()
            page.get_by_role("link", name="Incident queue").click()
            expect(page.locator("#closed-incidents")).to_contain_text("Resolved")
            page.get_by_role("link", name="Career readiness", exact=True).click()
            row = page.locator(".evidence-row").filter(
                has_text="Incident investigation and handover"
            )
            row.locator("summary").click()
            expect(row.locator(".mock-recent")).to_contain_text(
                "Independent simulation"
            )
            page.get_by_text("Incident performance", exact=False).click()
            expect(page.locator(".career-sections")).to_contain_text("1 independent")
            row.locator(".mock-recent a").click()
            expect(page.locator(".incident-grade")).to_be_visible()
            page.get_by_role("link", name="Preview case study").click()
            expect(page.locator(".portfolio pre")).to_contain_text(
                "Independent simulation"
            )
            expect(page.locator(".portfolio pre")).not_to_contain_text("Synthetic case")
            page.locator("#review-export").check()
            with page.expect_download() as output:
                page.get_by_role("button", name="Download Markdown").click()
            self.assertEqual(
                output.value.path().read_text(),
                page.locator(".portfolio pre").text_content(),
            )
            self.assertEqual(errors, [])

    @patch.dict(os.environ, ALLSAFE_OPS_PVE_MOCK="1")
    def test_pve_rehearsal(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))

            def click(text):
                page.get_by_role("button", name=text, exact=True).click()

            def check_width():
                for width in (320, 1280):
                    page.set_viewport_size({"width": width, "height": 860})
                    self.assertLessEqual(
                        page.evaluate("document.documentElement.scrollWidth"), width
                    )

            page.goto(url + "/#incidents")
            page.locator("#new-incident select[name=mode]").select_option("pve_mock")
            check_width()
            click("Start incident")
            click("Accept ticket")
            expect(page.get_by_text("Recent lab operations")).to_be_visible()
            page.get_by_label("Incident summary").fill("Synthetic observation")
            click("Save draft")
            expect(page.locator(".incident-message")).to_have_text("Draft saved")
            check_width()
            page.get_by_role("link", name="Incident queue").click()
            page.once("dialog", lambda d: d.accept())
            click("Simulate outage")
            expect(
                page.get_by_text("Paused offline", exact=False).first
            ).to_be_visible()
            page.locator(".incident-row[href]").first.click()
            expect(page.get_by_label("Incident summary")).to_have_value(
                "Synthetic observation"
            )
            page.get_by_label("Incident summary").fill("Offline note")
            click("Save draft")
            expect(page.locator(".incident-message")).to_have_text("Draft saved")
            page.get_by_role("link", name="Incident queue").click()
            page.once("dialog", lambda d: d.accept())
            click("Reconnect model")
            expect(page.get_by_role("button", name="Simulate outage")).to_be_visible()
            page.locator(".incident-row[href]").first.click()
            click("Resume investigation")
            expect(page.get_by_label("Incident summary")).to_have_value("Offline note")
            page.once("dialog", lambda d: d.accept())
            click("Cancel incident")
            expect(
                page.get_by_text("Clean baseline verified.", exact=False)
            ).to_be_visible()
            check_width()
            self.assertEqual(errors, [])

    @patch.dict(os.environ, ALLSAFE_OPS_INCIDENT_AI="mock", ALLSAFE_OPS_AI_DAILY="2")
    def test_incident_coach(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))

            def click(name):
                page.get_by_role("button", name=name, exact=True).click()

            page.set_viewport_size({"width": 320, "height": 840})
            page.goto(url + "/#incidents")
            selection = page.locator("select[name=selection]")
            expect(selection).to_have_value("offline")
            selection.select_option("local")
            page.locator("select[name=difficulty]").select_option("beginner")
            click("Start incident")
            click("Accept ticket")
            expect(page.get_by_text("Scenario · Test adapter")).to_be_visible()
            expect(page.locator(".incident-feedback")).to_have_count(0)
            page.once("dialog", lambda d: d.accept())
            click("Request hint 1 of 5")
            expect(page.locator(".incident-message")).to_contain_text(
                "Which user action"
            )
            page.locator("#mock-setting").select_option("service")
            page.locator("#mock-value").select_option("running")
            click("Apply change")
            expect(page.locator(".incident-message")).to_contain_text("running")
            for field in page.locator("#mock-report textarea").all():
                field.fill("Synthetic private observation")
            click("Submit report")
            feedback = page.locator(".incident-feedback")
            expect(feedback).to_contain_text("Offline rules")
            grade = page.locator(".incident-grade").inner_text()
            click("Prioritize with Test adapter")
            expect(feedback).to_contain_text("Test adapter")
            page.reload()
            expect(feedback).to_contain_text("Test adapter")
            expect(page.locator("#coach-review")).to_have_count(0)
            self.assertEqual(page.locator(".incident-grade").inner_text(), grade)
            for width in (320, 1280):
                page.set_viewport_size({"width": width, "height": 840})
                self.assertLessEqual(
                    page.evaluate("document.documentElement.scrollWidth"), width
                )
            page.get_by_role("link", name="Incident queue").click()
            expect(page.locator("#selection-note")).to_contain_text("0 requests")
            self.assertEqual(errors, [])

    def test_portfolio_and_interview(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))

            def layout():
                for width in (1280, 768, 320):
                    page.set_viewport_size({"width": width, "height": 850})
                    self.assertLessEqual(
                        page.evaluate("document.documentElement.scrollWidth"), width
                    )

            page.goto(url + "/#readiness/freelance-linux")
            page.get_by_text("Interview practice", exact=False).press("Enter")
            compare = page.get_by_role("button", name="Compare reasoning")
            expect(compare).to_be_disabled()
            page.locator("#rehearsal").fill("Synthetic interview response")
            compare.click()
            expect(page.locator("#interview-review")).to_contain_text("scope")
            page.get_by_text("Incident performance", exact=False).click()
            page.get_by_label("Filter evidence").select_option("limit")
            expect(page.locator(".evidence-row:visible")).to_have_count(0)
            expect(page.locator(".evidence-matrix .empty-state")).to_be_visible()
            page.get_by_label("Filter evidence").select_option("gap")
            expect(page.locator(".evidence-row:visible")).to_have_count(11)
            layout()
            page.get_by_role("link", name="Portfolio projects", exact=True).click()
            cards = page.locator(".project-list article:visible")
            expect(cards).to_have_count(15)
            page.get_by_label("Search projects").fill("Isla Books")
            expect(cards).to_have_count(1)
            layout()
            cards.get_by_role("link").click()
            page.get_by_text("Rehearse a freelance proposal").click()
            page.get_by_label("Hourly rate").fill("350")
            page.get_by_label("Contingency percent").fill("25")
            page.get_by_role("button", name="Append to private scope").click()
            expect(page.locator("[name=scope]")).to_have_value(re.compile("10 hours"))
            layout()
            page.get_by_text("GitHub README template").press("Enter")
            page.get_by_text("Zchown Labs episode outline").click()
            marker = "Synthetic marker </textarea><script>invalid()</script>"
            page.locator("[name=scope]").fill(marker)
            page.get_by_role("button", name="Save draft").click()
            expect(page.locator("#work-state")).to_contain_text("Draft")
            page.reload()
            expect(page.locator("[name=scope]")).to_have_value(marker)
            page.get_by_role("button", name="Complete project").click()
            expect(page.locator("#workbook [role=alert]")).to_contain_text("safety")
            layout()
            for field in page.locator(".project-mark textarea").all():
                field.fill("Test evidence " + field.get_attribute("name"))
            page.get_by_label("Actual hours").fill("6")
            for mark in page.locator(".project-mark input").all():
                mark.fill("100")
            for check in page.locator("#workbook input[type=checkbox]").all():
                check.check()
            page.get_by_role("button", name="Complete project").click()
            page.get_by_role("link", name="Preview Markdown").click()
            expect(page.locator(".portfolio pre")).to_contain_text("Isla Books")
            layout()
            download = page.get_by_role("button", name="Download Markdown")
            expect(download).to_be_disabled()
            page.locator("#review-export").check()
            with page.expect_download() as output:
                download.click()
            self.assertEqual(output.value.suggested_filename, "allsafe-server.md")
            markdown = output.value.path().read_text()
            self.assertNotIn("Synthetic marker", markdown)
            self.assertEqual(markdown, page.locator(".portfolio pre").text_content())
            page.goto(url + "/#readiness")
            page.get_by_text("Recent evidence and portfolio", exact=False).click()
            expect(page.locator(".career-sections")).to_contain_text("1 completed")
            expect(page.locator(".evidence-overview")).to_contain_text(
                "0 of 17 targets met"
            )
            self.assertFalse(errors)

    def test_readiness_fallback_and_stale_portfolio_tab(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            page.set_viewport_size({"width": 320, "height": 780})
            page.get_by_role("button", name="Switch to light theme").press("Enter")
            expect(page.locator("html")).to_have_attribute("data-theme", "light")
            page.route("**/api/career", lambda route: route.abort(), times=1)
            page.goto(url + "/#readiness/cloud-operations")
            expect(page.locator(".readiness [role=alert]")).to_contain_text(
                "Practice history is unavailable"
            )
            expect(page.locator(".evidence-row")).to_have_count(13)
            page.reload()
            expect(page.locator(".career-plan")).to_be_visible()
            expect(page.locator(".readiness [role=alert]")).to_have_count(0)
            page.get_by_role("link", name="Portfolio projects").press("Enter")
            page.get_by_role("link", name="Bash administration toolkit").press("Enter")
            page.locator("[name=scope]").fill("First draft")
            stale = page.context.browser.new_page(
                storage_state=page.context.storage_state()
            )
            stale.goto(url + "/#projects/bash")
            stale.locator("[name=scope]").fill("Second draft")
            page.get_by_role("button", name="Save draft").press("Enter")
            expect(page.locator("#work-state")).to_contain_text("Draft")
            stale.get_by_role("button", name="Save draft").press("Enter")
            expect(stale.locator("#workbook [role=alert]")).to_contain_text(
                "This workbook changed"
            )
            expect(stale.locator("[name=scope]")).to_have_value("Second draft")
            stale.reload()
            expect(stale.locator("[name=scope]")).to_have_value("First draft")
            stale.close()

    def test_mobile_role_interviews_and_profile_limits(self):
        from playwright.sync_api import expect
        from allsafe_ops.skills import ROLES

        with self.signed_in() as (page, url):
            page.set_viewport_size({"width": 320, "height": 780})
            page.goto(url + "/#readiness/all")
            expect(page.locator(".evidence-row")).to_have_count(56)
            profile = page.get_by_role("combobox", name="Readiness profile")
            for key, role in ROLES.items():
                with self.subTest(role=key):
                    profile.select_option(key)
                    label = page.get_by_text(
                        "Interview practice · " + role.title, exact=True
                    )
                    label.press("Enter")
                    expect(page.locator(".evidence-overview")).to_contain_text(
                        f"0 of {len(role.targets)} targets met"
                    )
                    expect(page.locator("#rehearsal")).to_have_value("")
                    page.locator("#rehearsal").fill("Synthetic practice note")
                    page.get_by_role("button", name="Compare reasoning").press("Enter")
                    expect(page.locator("#interview-review")).to_be_visible()
                    self.assertLessEqual(
                        page.evaluate("document.documentElement.scrollWidth"), 320
                    )
            profile.select_option("all")
            expect(page.locator(".evidence-row")).to_have_count(56)
            expect(page.locator("#rehearsal")).to_have_count(0)

    def test_curriculum(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, _):
            for width in (1280, 320):
                page.set_viewport_size({"width": width, "height": 800})
                page.get_by_role("link", name="Explore pathways").press("Enter")
                expect(page.locator(".path-grid section")).to_have_count(16)
                self.assertLessEqual(
                    page.evaluate("document.documentElement.scrollWidth"), width
                )
                page.get_by_role("link", name="Linux fundamentals", exact=True).press(
                    "Enter"
                )
                rows = page.locator("#path-units details")
                expect(rows).to_have_count(9)
                search = page.get_by_label("Find a unit")
                search.fill("L37")
                expect(rows).to_have_count(1)
                rows.locator("summary").press("Enter")
                expect(rows).to_contain_text("Shared")
                expect(rows.locator("a")).to_have_attribute("href", "#linux/1")
                page.locator(".curriculum select").select_option("available")
                expect(rows).to_have_count(0)
                search.fill("")
                expect(rows).to_have_count(1)
                rows.locator("summary").press("Enter")
                expect(rows).to_contain_text("conflicting OS inventories")
                self.assertLessEqual(
                    page.evaluate("document.documentElement.scrollWidth"), width
                )
                rows.locator("a").press("Enter")
                expect(
                    page.get_by_role(
                        "heading",
                        name=re.compile("Introduction to Linux Administration"),
                    ).first
                ).to_be_visible()
                page.goto(page.url.split("#")[0] + "#dashboard")

            page.set_viewport_size({"width": 320, "height": 800})
            page.get_by_role("link", name="Explore pathways").click()
            cards = page.locator(".path-grid a")
            expect(cards).to_have_count(16)
            for i in range(16):
                title = cards.nth(i).inner_text()
                cards.nth(i).click()
                expect(page.get_by_role("heading", level=1)).to_have_text(title)
                self.assertLessEqual(
                    page.evaluate("document.documentElement.scrollWidth"), 320
                )
                page.get_by_role("link", name="All pathways").click()
                expect(cards).to_have_count(16)

    def test_full_rotation_mobile(self):
        from playwright.sync_api import expect

        with self.signed_in() as (page, url):
            page.set_viewport_size({"width": 320, "height": 850})
            page.goto(url + "/#incidents")
            page.locator("select[name=difficulty]").select_option("advanced")
            page.locator("select[name=category]").select_option("rotation")
            page.get_by_role("button", name="Start incident").click()
            page.get_by_role("button", name="Accept ticket").click()
            page.get_by_role("button", name="Read unit and process events").click()
            expect(page.locator("main")).to_contain_text("startup=")
            expect(page.get_by_role("heading", name="Incident debrief")).to_have_count(
                0
            )
            self.assertLessEqual(
                page.evaluate("document.documentElement.scrollWidth"), 320
            )
            page.once("dialog", lambda dialog: dialog.accept())
            page.get_by_role("button", name="Surrender", exact=True).click()
            expect(page.get_by_role("heading", name="Incident debrief")).to_be_visible()
