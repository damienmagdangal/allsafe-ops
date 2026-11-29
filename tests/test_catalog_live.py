"""Opt-in, destructive only to freshly allocated, provider-owned test guests."""

import json
import os
import unittest

from allsafe_ops.catalog.verify import FIXTURES, verify
from allsafe_ops.scenarios import handlers, originals


class LiveCatalog(unittest.TestCase):
    def verify_provider(self, kind):
        fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
        registry = handlers()
        terminal_checked = False
        for key, case in originals().items():
            if kind in case["providers"]:
                with self.subTest(provider=kind, scenario=key):
                    verify(
                        kind,
                        case,
                        registry[case["handler"]],
                        fixtures[key],
                        check_terminal=not terminal_checked,
                    )
                    terminal_checked = True

    @unittest.skipUnless(
        os.getenv("ALLSAFE_OPS_LIVE_CATALOG") == "docker",
        "requires approved Docker lab image",
    )
    def test_docker_catalog(self):
        self.verify_provider("docker")

    @unittest.skipUnless(
        os.getenv("ALLSAFE_OPS_LIVE_CATALOG") == "virtualbox",
        "requires an enrolled VirtualBox template",
    )
    def test_virtualbox_catalog(self):
        self.verify_provider("virtualbox")
