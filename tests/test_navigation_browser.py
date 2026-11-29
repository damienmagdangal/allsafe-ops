"""Exercise keyboard navigation and reflow on the authenticated web application."""

import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from unittest.mock import patch

from allsafe_ops.db import add_user, migrate


@unittest.skipUnless(
    os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "requires Playwright and Chromium"
)
class Navigation(unittest.TestCase):
    def test_modules_at_desktop_and_mobile_widths(self):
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
                    menu = page.get_by_role("button", name="Toggle navigation")
                    expect(nav).to_be_visible()
                    links = nav.get_by_role("link").all_text_contents()
                    self.assertEqual(len(links), 12)
                    for width in (1280, 320):
                        page.set_viewport_size({"width": width, "height": 800})
                        for title in links[1:] + links[:1]:
                            with self.subTest(width=width, module=title):
                                if width == 320:
                                    menu.press("Enter")
                                    expect(menu).to_have_attribute(
                                        "aria-expanded", "true"
                                    )
                                    expect(
                                        nav.locator('[aria-current="page"]')
                                    ).to_be_focused()
                                dest = nav.get_by_role("link", name=title, exact=True)
                                dest.press("Enter")
                                expect(page).to_have_title(title + " · Allsafe Ops")
                                expect(page.get_by_role("main")).to_be_focused()
                                expect(
                                    page.locator("#navigation [aria-current=page]")
                                ).to_have_text(title)
                                self.assertLessEqual(
                                    page.evaluate(
                                        "document.documentElement.scrollWidth"
                                    ),
                                    width,
                                )
                                if width == 320:
                                    expect(menu).to_have_attribute(
                                        "aria-expanded", "false"
                                    )
                                    expect(nav).to_be_hidden()
                                if width == 320:
                                    for region in page.locator(".kanban, .table-wrap").all():
                                        if region.evaluate("el => el.scrollWidth > el.clientWidth"):
                                            self.assertEqual(region.get_attribute("tabindex"), "0")
                                            region.focus()
                                            expect(region).to_be_focused()
                    menu.press("Enter")
                    page.keyboard.press("Escape")
                    expect(menu).to_be_focused()
                    expect(nav).to_be_hidden()
                    page.get_by_role("link", name="Skip to content").press("Enter")
                    expect(page.get_by_role("main")).to_be_focused()
                    self.assertTrue(page.url.endswith("#dashboard"))
                    browser.close()
            finally:
                proc.terminate()
                proc.wait(timeout=10)
