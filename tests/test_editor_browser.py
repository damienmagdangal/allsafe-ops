"""Optional headless Chromium tests of the shipped browser assets, with no provider or account."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1] / "allsafe_ops" / "static"

class AssetHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def end_headers(self):
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self'; frame-src 'self'; frame-ancestors 'self'")
        super().end_headers()

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b'<!doctype html><main id="test"></main>')
        else:
            super().do_GET()


@unittest.skipUnless(os.getenv("ALLSAFE_OPS_BROWSER_TESTS") == "1", "set ALLSAFE_OPS_BROWSER_TESTS=1 for real Chromium asset tests")
class EditorBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        cls.server = ThreadingHTTPServer(("127.0.0.1",0),partial(AssetHandler,directory=ROOT))
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.driver = sync_playwright().start()
        cls.addClassCleanup(cls.driver.stop)
        cls.browser = cls.driver.chromium.launch(executable_path=os.getenv("ALLSAFE_OPS_CHROMIUM") or shutil.which("chromium"),
                                                 headless=True, args=["--no-sandbox"])
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        self.page.evaluate("""async () => {
          window.assets = await import('./knowledge-editor.js');
          window.root = document.querySelector('#test');
        }""")

    def mount(self, text=""):
        self.page.evaluate("""async source => { window.ed = await assets.mountEditor(root,{
          markdown:source, draftKey:'analyst:kb-test', onChange:v=>window.lastEdit=v
        }); }""", text)

    def test_formatting_and_draft_recovery(self):
        self.mount("# Heading\n")
        source = self.page.get_by_role("textbox",name="Article Markdown")
        original = "Title\n=====\n\n## Notes\n\n[[KB-2026-0001]]\n"
        source.fill(original)
        self.page.get_by_role("button",name="Visual",exact=True).click()
        self.page.get_by_text("Review converted Markdown").wait_for()
        self.assertEqual(self.page.evaluate("ed.getMarkdown()"),original)
        self.page.get_by_role("button",name="Accept conversion and edit").click()
        rich=self.page.get_by_role("textbox",name="Visual article editor")
        rich.click()
        self.page.keyboard.press("Control+End")
        self.page.keyboard.type("Added evidence")
        self.assertIn("Added evidence",self.page.evaluate("ed.getMarkdown()"))
        self.page.get_by_role("button",name="Markdown",exact=True).click()
        self.assertIn("Added evidence",source.input_value())
        self.page.evaluate("ed.destroy()")
        self.mount("# Heading\n")
        self.page.get_by_role("button",name="Restore draft").click()
        self.assertIn("Added evidence",source.input_value())
        self.page.evaluate("ed.clearDraft()")
        self.assertIsNone(self.page.evaluate("localStorage.getItem('allsafe-ops:kb-draft:analyst:kb-test')"))

    def test_preview_limits_images_links_and_raw_html(self):
        events=[]
        self.page.on("request",lambda req: events.append(req.url))
        md = '<div id="raw">A</div>\n\n![blocked](https://invalid.example/img)\n\n[bad](javascript:void)\n\n[manual](https://example.test/manual)\n\n```bash\necho done\n```\n'
        self.page.evaluate("async md=>assets.renderMarkdown(root,md)",md)
        self.assertEqual(self.page.locator("img,#raw").count(),0)
        self.assertIn('<div id="raw">',self.page.locator("main").inner_text())
        self.assertEqual(self.page.locator('a').count(),1)
        self.assertGreater(self.page.locator('pre span').count(),0)
        self.assertFalse(any("invalid.example" in url for url in events))

    def test_visual_image_does_not_request_remote_content(self):
        requests=[]
        self.page.on("request",lambda req:requests.append(req.url))
        self.mount("![blocked](https://invalid.example/image.png)\n")
        self.page.get_by_role("button",name="Visual",exact=True).click()
        self.page.locator(".milkdown").wait_for()
        self.assertEqual(self.page.locator('img[src^="http"]').count(),0)
        self.assertFalse(any("invalid.example" in url for url in requests))

    def test_sandbox_diagram_and_terminal(self):
        self.page.evaluate("async () => assets.renderMarkdown(root,'```mermaid\\nflowchart LR\\nA --> B\\n```')")
        diagram=self.page.frame_locator('iframe').locator('main svg')
        diagram.wait_for(timeout=15000)
        self.assertEqual(self.page.locator("iframe").get_attribute("sandbox"),"allow-scripts")
        value=self.page.evaluate("""async () => {
          const {Terminal,FitAddon}=await import('./vendor/terminal.js');
          const terminal=new Terminal({cols:80,rows:24});
          terminal.loadAddon(new FitAddon());const host=document.createElement('div');
          root.append(host);terminal.open(host);await new Promise(done=>terminal.write('Linux',done));
          const value=terminal.buffer.active.getLine(0).translateToString(true);
          terminal.dispose();return value;
        }""")
        self.assertEqual(value,"Linux")
