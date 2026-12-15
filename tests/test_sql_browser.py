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
            expect(p.locator(".hero")).to_contain_text("360 minutes")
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


del _Nav
