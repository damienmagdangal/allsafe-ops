"""Exercise the deployed web/worker boundary, a real PTY and a local webhook receiver."""

import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

from allsafe_ops.db import add_user, migrate, transaction


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@unittest.skipUnless(
    os.getenv("ALLSAFE_OPS_SHIFT_TEST") == "1",
    "requires Docker, Playwright and Chromium",
)
class LiveShift(unittest.TestCase):
    def test_analyst_shift(self):
        from playwright.sync_api import sync_playwright

        received = []
        secret = secrets.token_urlsafe(32)

        class Receiver(BaseHTTPRequestHandler):
            def do_POST(self):
                if self.headers.get("X-Allsafe-Token") == secret:
                    received.append(
                        json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                    )
                self.send_response(204)
                self.end_headers()

            def log_message(self, *args):
                pass

        receiver = ThreadingHTTPServer(("127.0.0.1", 0), Receiver)
        threading.Thread(target=receiver.serve_forever, daemon=True).start()
        self.addCleanup(receiver.server_close)
        self.addCleanup(receiver.shutdown)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = port()
        env = patch.dict(
            os.environ,
            ALLSAFE_OPS_DATA=tmp.name,
            ALLSAFE_OPS_WORKER_PORT=str(port()),
            ALLSAFE_OPS_WEBHOOK_TOKEN=secret,
            ALLSAFE_OPS_WEBHOOK_IP="127.0.0.1",
            ALLSAFE_OPS_WEBHOOK_URL=f"http://127.0.0.1:{receiver.server_port}/hook",
        )
        env.start()
        self.addCleanup(env.stop)
        migrate()
        pwd = secrets.token_urlsafe(18)
        add_user("analyst01", pwd, "Learner")
        with transaction() as db:
            db.execute("UPDATE settings SET integration=1")

        def cleanup_guests():
            from allsafe_ops.providers import DockerLab

            with transaction() as db:
                for r in db.execute("SELECT id FROM runs WHERE state!='finished'"):
                    DockerLab(r[0], {}).destroy()

        self.addCleanup(cleanup_guests)
        for args in (["serve", "--port", str(p)], ["worker"]):
            proc = subprocess.Popen(
                [sys.executable, "-m", "allsafe_ops", *args], stdout=subprocess.DEVNULL
            )
            self.addCleanup(proc.wait, 10)
            self.addCleanup(proc.terminate)
        url = f"http://127.0.0.1:{p}"
        for _ in range(100):
            try:
                urllib.request.urlopen(url + "/health", timeout=1).close()
                break
            except OSError:
                time.sleep(0.1)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=shutil.which("chromium"), args=["--no-sandbox"]
            )
            page = browser.new_page()
            page.set_default_timeout(20000)
            page.goto(url)
            page.get_by_label("Username").fill("analyst01")
            page.get_by_label("Password").fill(pwd)
            page.get_by_role("button", name="Sign in").click()
            page.get_by_role("heading", name="Operations Center").wait_for()
            page.get_by_role("link", name="Browse labs").click()
            page.locator('a[href="#scenario/handoff-permissions"]').click()
            page.get_by_role("button", name="Start lab").click()
            page.get_by_role("button", name="Assign", exact=True).click()
            page.get_by_role("button", name="Start investigation").click()
            page.get_by_role("button", name="Connect terminal").click()
            page.locator(".xterm-helper-textarea").wait_for(state="attached")
            time.sleep(1)
            page.locator(".xterm-helper-textarea").focus()
            page.keyboard.type("chmod g+r /srv/allsafe/handoff/shift.txt")
            page.keyboard.press("Enter")
            for label, value in (
                ("Investigation notes", "Compared team access bits"),
                ("Approved evidence", "Read check for the assigned reader"),
                ("Resolution summary", "Restored team read access"),
            ):
                page.get_by_label(label).fill(value)
            page.get_by_role("button", name="Save notes").click()
            page.get_by_role("button", name="Validate", exact=True).click()
            page.get_by_role("link", name="Review report", exact=False).first.click()
            markdown = page.get_by_label("Article Markdown")
            markdown.fill(markdown.input_value() + "\n\nReviewed by assigned analyst.")
            page.get_by_role("button", name="Save draft", exact=True).click()
            page.get_by_text("Draft saved.", exact=True).wait_for()
            page.get_by_role("button", name="Publish", exact=True).click()
            page.get_by_role("link", name="Service Desk", exact=True).click()
            page.get_by_role("link", name="INC-", exact=False).first.click()
            page.get_by_role("button", name="Close ticket").click()
            page.get_by_text("Closed", exact=True).first.wait_for()
            page.set_viewport_size({"width": 390, "height": 844})
            page.get_by_role("button", name="Toggle navigation").click()
            page.get_by_role("link", name="Settings", exact=True).click()
            page.get_by_label("Theme", exact=True).select_option("light")
            page.get_by_role("button", name="Save settings").click()
            page.locator('html[data-theme="light"]').wait_for(state="attached")
            browser.close()
        with transaction() as db:
            self.assertEqual(
                db.execute("SELECT score FROM attempts").fetchone()[0], 100
            )
            self.assertEqual(
                db.execute("SELECT state FROM runs").fetchone()[0], "finished"
            )
        for _ in range(40):
            if any(x["event_type"] == "ticket.closed" for x in received):
                break
            time.sleep(0.2)
        self.assertEqual(
            {x["event_type"] for x in received}, {"ticket.created", "ticket.closed"}
        )
