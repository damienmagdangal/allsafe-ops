import graphlib
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from pydantic import ValidationError

from allsafe_ops.scenarios import Scenario, handlers, originals, reviewable

MANDATORY_COMPETENCIES = {
    "Linux essential commands", "User management", "Group management", "File ownership",
    "File permissions", "Access control lists", "Package management", "Repository configuration",
    "Process management", "Service management", "systemd", "Cron", "systemd timers",
    "SSH administration", "TCP/IP fundamentals", "DNS troubleshooting", "DHCP fundamentals",
    "Routing", "Network troubleshooting", "Firewall administration", "Network services",
    "Nginx or Apache", "File system management", "Disk and partition management",
    "Mount points and fstab", "LVM", "Backup and restore", "Log management", "journald",
    "logrotate", "Resource monitoring", "CPU troubleshooting", "Memory troubleshooting",
    "Disk troubleshooting", "Security hardening", "Bash scripting", "Docker fundamentals",
    "Incident management", "Change management", "Technical documentation",
}
MODES = {
    "Guided practice", "Service request", "Incident troubleshooting", "Change request",
    "Practical assessment", "Free practice",
}


class CatalogContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = originals()
        cls.handlers = handlers()
        cls.fixtures = json.loads((
            Path(__file__).resolve().parents[1] / "allsafe_ops" / "catalog" / "acceptance_fixtures.json"
        ).read_text(encoding="utf-8"))

    def test_competencies_have_real_guest_checks(self):
        self.assertEqual(set(self.cases), set(self.handlers))
        self.assertEqual(set(self.cases), set(self.fixtures))
        skills = set()
        for key, case in self.cases.items():
            checks = self.handlers[case["handler"]]["checks"]
            self.assertEqual(set(case["competencies"]), {c["competency"] for c in checks}, key)
            for check in checks:
                self.assertNotIn(check["script"].strip(), {"", ":", "true", "exit 0"}, key)
            skills.update(case["competencies"])
        self.assertEqual(skills, MANDATORY_COMPETENCIES)
        self.assertEqual({case["mode"] for case in self.cases.values()}, MODES)

    def test_acyclic_valid_prerequisites_and_entry_paths(self):
        for case in self.cases.values():
            self.assertLessEqual(set(case["prerequisites"]), set(self.cases), case["id"])
        order = list(graphlib.TopologicalSorter({
            key: case["prerequisites"] for key, case in self.cases.items()
        }).static_order())
        self.assertEqual(len(order), len(self.cases))
        for key in ["handoff-permissions", "free-shell", "log-inventory"]:
            self.assertFalse(self.cases[key]["prerequisites"])

    def test_public_metadata_excludes_private_handlers(self):
        for item in self.cases.values():
            for name in ["prepare", "fault", "root_cause", "checks", "hints", "solution"]:
                self.assertNotIn(name, item)
            self.assertEqual(self.handlers[item["id"]]["rollback"], "restore-checkpoint")

    def test_import_rejects_external_code_and_incompatible_provider(self):
        base = self.cases["handoff-permissions"].copy()
        with self.assertRaises(ValidationError):
            Scenario.model_validate(dict(base, shell="echo unwanted"))
        copy = Scenario.model_validate(dict(base, id="alternate-handoff"))
        reviewable(copy.model_dump())
        with self.assertRaises(ValueError):
            reviewable(Scenario.model_validate(dict(base, id="alternate-handoff", providers=["virtualbox"])).model_dump())

    @unittest.skipUnless(shutil.which("sh"), "requires POSIX shell for syntax checks")
    def test_all_reviewed_scripts_parse(self):
        for key, item in self.handlers.items():
            scripts = {s: item[s] for s in ("preflight", "prepare", "fault", "symptom")}
            scripts["fixture"] = self.fixtures[key]
            scripts.update({c["label"]: c["script"] for c in item["checks"]})
            for label, script in scripts.items():
                with self.subTest(scenario=key, stage=label):
                    result = subprocess.run(["sh", "-n"], input=script, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
