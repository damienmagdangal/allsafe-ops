import json
import os
import unittest
import uuid
from allsafe_ops.db import ROOT
from allsafe_ops.providers import DockerLab

@unittest.skipUnless(os.getenv("ALLSAFE_OPS_LIVE_DOCKER")=="1","requires Docker and the approved lab image")
class LiveDocker(unittest.TestCase):
    def test_checkpoint_incident_and_cleanup(self):
        spec=next(s for s in json.loads((ROOT/"catalog/scenarios.json").read_text()) if s["id"]=="handoff-permissions")
        h=json.loads((ROOT/"catalog/handlers.json").read_text())[spec["handler"]]
        provider=DockerLab(str(uuid.uuid4()),spec)
        self.addCleanup(provider.destroy)
        provider.provision()
        self.assertEqual(provider.inspect()["network"],"none")
        checkpoint=provider.snapshot()
        for step in ("preflight","prepare","fault","symptom"):
            self.assertTrue(provider.execute(h[step]),step)
        self.assertFalse(provider.execute(h["checks"][0]["script"]))
        self.assertTrue(provider.execute("chmod g+r /srv/allsafe/handoff/shift.txt"))
        self.assertTrue(provider.execute(h["checks"][0]["script"]))
        provider.restore(checkpoint)
        self.assertTrue(provider.execute("test ! -e /srv/allsafe/handoff/shift.txt"))
