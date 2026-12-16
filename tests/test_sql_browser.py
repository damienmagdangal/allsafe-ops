import os
import unittest

from test_navigation_browser import Navigation as _Nav


@unittest.skipUnless(os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "requires Chromium")
class AdOps(unittest.TestCase):
    signed_in = _Nav.signed_in

    def test_prep(self):
        from playwright.sync_api import expect

        with self.signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.set_default_timeout(10000)
            p.get_by_role("link", name="SQL and Database Support", exact=True).click()
            expect(p.locator(".hero").last).to_contain_text("360 minutes")
            p.get_by_text("Start preparation").click()
            expect(p.locator(".reviewquiz form")).to_have_count(5)
            p.locator(".mark").click()
            form = p.locator(".reviewquiz form").first
            form.locator("input").fill("wrong")
            form.locator("button").click()
            expect(form).to_contain_text("Incorrect")
            form.locator("input").fill("id")
            form.locator("button").click()
            expect(form).to_contain_text("Correct")
            p.goto(url + "/#sql/prep/2")
            p.locator(".lab .hintbtn").click()
            editor = p.locator(".sqlinput textarea")
            editor.fill("select id,name from campaigns")
            p.locator(".lab .check").click()
            expect(p.locator(".lab output")).to_contain_text(
                "Unexpected rows", timeout=50000
            )
            editor.fill(
                "select id, name from campaigns where status IN ('active') order by id desc"
            )
            p.locator(".lab .check").click()
            expect(p.locator(".lab output")).to_contain_text("Correct result")
            p.locator(".lab .save").click()
            p.goto(url + "/#sql/prep")
            expect(p.locator(".db .content")).to_contain_text("Bookmarked")
            p.reload()
            p.get_by_text("Resume session").click()
            expect(p.locator(".objective select")).to_have_value("2")
            for i in [1, 3, 4, 5, 6, 7]:
                p.goto(url + "/#sql/prep/" + str(i))
                expect(
                    p.locator(".inline .badge").filter(has_text="Session " + str(i))
                ).to_be_visible()
                for width in [320, 1280]:
                    p.set_viewport_size({"width": width, "height": 850})
                    self.assertLessEqual(
                        p.evaluate("document.documentElement.scrollWidth"), width + 1, i
                    )
                if i == 6:
                    for t in p.locator(".incident textarea").all():
                        t.fill("12:00 UTC · Escalate 42501")
                    p.locator(".incident button").click()
                    expect(p.locator(".incident output")).to_contain_text("Self-review")
            p.get_by_text("Start interview", exact=True).click()
            for i in range(11):
                prompt = p.locator(".prompt")
                if prompt.locator(".sqlinput").count():
                    prompt.locator("textarea").fill("SELECT 1")
                    prompt.locator(".check").click()
                else:
                    prompt.locator("textarea").fill(
                        "I compare the last successful call with the failed request."
                    )
                    prompt.locator("button").click()
                expect(p.locator(".review")).to_contain_text(
                    "Model response", timeout=50000
                )
                if p.locator(".review select").count():
                    p.locator(".review select").select_option(index=1)
                p.locator(".review button").click()
            p.get_by_text("Finish and save review").click()
            p.get_by_text("Review progress").click()
            expect(p.locator(".content")).to_contain_text("Self-rated")
            self.assertEqual(errors, [])

    def test_pathway(self):
        from playwright.sync_api import expect

        from allsafe_ops.db import transaction
        from allsafe_ops.sql.course import COURSE, ORDER

        with self.signed_in() as (p, url):
            errors = []
            p.on("pageerror", lambda error: errors.append(str(error)))
            p.set_default_timeout(10000)
            p.goto(url + "/#sql/19/assessment")
            expect(p.locator(".db [role=alert]")).to_contain_text("locked")
            with transaction() as db:
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                    [(2000 + n,) for n in ORDER if n != 7],
                )
            p.goto(url + "/#sql/7/assessment")
            expect(p.locator("#assessment-start")).to_be_in_viewport()
            p.locator(".visual").get_by_role(
                "button", name="Result", exact=True
            ).click()
            expect(p.locator(".visual > .trace")).to_contain_text("Launch 4")
            forms = p.locator(".quiz")
            forms.first.locator("input").fill("  FROM ")
            forms.first.get_by_text("Check Answer").click()
            expect(forms.first).to_contain_text("Correct.")
            forms.nth(1).get_by_label("No", exact=True).check()
            forms.nth(1).get_by_text("Check Answer").click()
            expect(forms.nth(1)).to_contain_text("Correct.")
            sql = forms.last
            sql.locator("textarea").fill("select id from campaigns")
            sql.get_by_text("Check Answer").click()
            expect(sql).to_contain_text("Incorrect column", timeout=50000)
            sql.get_by_text("Show hint").click()
            expect(sql.get_by_text("Show hint")).to_have_count(0)
            sql.locator("textarea").fill(
                "SELECT id,name FROM campaigns WHERE status='active' ORDER BY id DESC"
            )
            sql.get_by_text("Check Answer").click()
            expect(p.locator(".quiz-score")).to_contain_text("100% · Passed")
            expect(p.locator("#review")).to_contain_text("Direct assessment")
            p.reload()
            expect(sql.locator("textarea")).to_be_disabled()
            expect(sql).to_contain_text("Reference solution")
            expect(p.locator("#review")).to_contain_text("Review your KMS draft")
            for n in ORDER:
                p.goto(url + "/#sql/" + str(n))
                expect(p.locator(".db .hero h2")).to_have_text(COURSE[n]["title"])
                expect(p.locator(".unit > .panel")).to_have_count(11)
                expect(p.locator(".unit .quiz")).to_have_count(
                    len(COURSE[n]["questions"])
                )
                expect(p.locator(".unit .visual")).not_to_be_empty()
                for width in [320, 1280]:
                    p.set_viewport_size({"width": width, "height": 850})
                    self.assertLessEqual(
                        p.evaluate("document.documentElement.scrollWidth"), width + 1, n
                    )
            p.goto(url + "/#sql/tickets/3")
            expect(
                p.get_by_role(
                    "heading",
                    name="INC-SQL-104 · MySQL connection limit reached",
                    exact=True,
                )
            ).to_have_text("INC-SQL-104 · MySQL connection limit reached")
            p.get_by_label("Investigation, decision and handover").fill(
                "Escalate to DBA. Next check 12:10 UTC."
            )
            p.locator(".content select").select_option("Escalated")
            p.get_by_text("Save incident", exact=True).click()
            expect(p.locator(".content output")).to_contain_text("Saved")
            p.reload()
            expect(p.locator(".content select")).to_have_value("Escalated")
            with p.expect_response("**/api/tasks/0") as task:
                p.get_by_text("Add to Workboard").click()
            self.assertEqual(task.value.status, 200)
            p.get_by_text("Draft incident report").click()
            p.wait_for_url("**/#article/*")
            self.assertEqual(errors, [])

    def test_disposable_lab(self):
        from playwright.sync_api import expect

        with self.signed_in() as (p, url):
            p.goto(url + "/#sql/play")
            p.locator(".scale").select_option("mobile")
            editor = p.get_by_label("SQL editor", exact=True)
            p.locator(".allow input").check()
            editor.fill("UPDATE campaigns SET name='QA TEST' WHERE id=1 RETURNING name")
            editor.press("Control+Enter")
            expect(p.locator(".result")).to_contain_text("QA TEST", timeout=50000)
            p.goto(url + "/#sql/reference")
            p.get_by_label("Search errors").fill("ORA-12514")
            expect(p.locator(".errors details")).to_have_count(1)
            p.goto(url + "/#sql/play")
            expect(p.locator(".scale")).to_have_value("mobile")
            editor.fill("SELECT name FROM campaigns WHERE id=1")
            p.get_by_text("Run Query", exact=True).click()
            expect(p.locator(".result")).to_contain_text("QA TEST", timeout=50000)
            with p.expect_download() as exported:
                p.get_by_text("Export CSV").click()
            self.assertIn("QA TEST", exported.value.path().read_text())
            p.once("dialog", lambda dialog: dialog.accept())
            p.get_by_text("Reset database").click()
            p.get_by_text("Run Query", exact=True).click()
            expect(p.locator(".result")).to_contain_text("Launch 1", timeout=50000)

    def test_mobile_tools(self):
        from playwright.sync_api import expect

        from allsafe_ops.db import transaction
        from allsafe_ops.pathway import ORDER

        with self.signed_in() as (p, url):
            p.set_default_timeout(7000)
            errors = []
            p.on("pageerror", lambda exc: errors.append(str(exc)))
            p.set_viewport_size({"width": 320, "height": 900})
            with transaction() as db:
                db.executemany(
                    "INSERT INTO pathway(uid,unit,completed) VALUES(1,?,'2026-01-01')",
                    [(2000 + n,) for n in ORDER],
                )

            def unit(n):
                p.goto(url + "/#sql/" + str(n))
                expect(p.locator(".db .hero")).to_contain_text("Topic " + str(n))
                return p.locator(".visual")

            p.goto(url + "/#sql/explorer")
            p.locator(".tool select").select_option("advertisers")
            p.locator("[data-table=campaigns]").click()
            expect(p.locator(".tool select")).to_have_value("campaigns")
            p.goto(url + "/#sql/diagnostics/3")
            expect(p.locator(".signals")).to_contain_text("150/150")
            p.get_by_text("SHOW PROCESSLIST", exact=True).click()
            expect(p.locator(".term pre")).to_contain_text("Sleep")
            p.get_by_role("button", name="Oracle", exact=True).click()
            p.get_by_role("button", name="lsnrctl services", exact=True).click()
            expect(p.locator(".term pre")).to_contain_text("ADPDB")
            p.locator(".tool select").select_option("9")
            expect(p.locator(".signals")).to_contain_text("100%")
            el = unit(15)
            el.locator("select").first.select_option("FULL")
            expect(el.locator(".tables table").last).to_contain_text("NULL")
            el = unit(26)
            el.locator(".actions").first.get_by_text("BEGIN").click()
            el.locator(".actions").first.get_by_text("UPDATE 1").click()
            el.locator(".actions").last.get_by_text("BEGIN").click()
            el.locator(".actions").last.get_by_text("UPDATE 1").click()
            expect(el.locator("output").last).to_contain_text("Waiting")
            el = unit(39)
            el.get_by_text("Indexed lookup", exact=True).click()
            expect(el.locator(".trace")).to_contain_text("Index Scan")
            p.locator("details[data-reference]").first.locator("summary").click()
            expect(
                p.locator("details[data-reference]").first.locator("div")
            ).not_to_be_empty()
            el = unit(34)
            el.locator("[data-node='6']").first.click()
            expect(el.locator(".callout")).to_contain_text("JDBC")
            el = unit(53)
            btn = p.get_by_text("Receive 92%", exact=True)
            for _ in range(3):
                btn.click()
            p.get_by_text("Approve simulated recovery", exact=True).click()
            expect(
                p.get_by_text(
                    "Approved · CPU 43% · recovery verified · incident closed."
                )
            ).to_be_visible()
            self.assertEqual(errors, [])


del _Nav
