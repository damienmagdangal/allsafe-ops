"""Synthetic work samples only. No fixture connects to a guest or SQL server."""

import json
import os
import re
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops import db, evidence, placements, recovery
from allsafe_ops.api import app
from allsafe_ops.placements.checks import build
from allsafe_ops.placements.lessons import MODULES, SPECS
from allsafe_ops.skills import ROLES, LESSONS


def answer(case):
    work = case.reference
    measurement = case.run(work).measurement
    return {
        "work": work,
        "finding": case.finding,
        "rollback": case.fallback,
        "verification": measurement,
        "handover": f"Verified {case.asset} with result {measurement}. Retain {case.fallback}. confidential-fixture",
    }


class Samples(unittest.TestCase):
    def test_every_role_target_has_a_dedicated_sample(self):
        skills = {m.skill for m in MODULES.values()}
        self.assertEqual(len(skills), len(MODULES))
        for role in ROLES.values():
            self.assertTrue(role.targets.keys() <= skills)
            self.assertTrue(all(n <= 4 for n in role.targets.values()))
        for module in MODULES.values():
            track, n = module.lessons[0].split("/")
            self.assertEqual(LESSONS[track][int(n)], module.skill)

    def test_variations_and_alternatives(self):
        for module in MODULES:
            for family in range(2):
                for seed in range(20):
                    case = build(module, family, seed)
                    work = answer(case)
                    if module == "permissions" and not family:
                        work["work"] = work["work"].replace("0640", "g+r")
                    if module == "services":
                        work["work"] = "\n".join(reversed(work["work"].splitlines()))
                    if module == "reconciliation":
                        work["work"] = re.sub(
                            r">= ([23])",
                            lambda m: "> " + str(int(m[1]) - 1),
                            work["work"].replace("COUNT(*)", "COUNT(id)"),
                        ).replace(
                            "ORDER BY " + ("batch" if family else "merchant"),
                            "ORDER BY 1",
                        )
                    result = placements.grade(
                        case, placements.Work(**work), evidence.POLICY
                    )
                    self.assertTrue(result["passed"], (module, family, result))
                    self.assertEqual(result["score"], 100)
                    self.assertNotIn("reference", case.public())

    def test_reject_unsafe_changes_and_surface_fixes(self):
        case = build("permissions", 0, 1)
        unsafe = answer(case)
        unsafe["work"] = f"chmod 0777 {case.asset}\n" + unsafe["work"]
        result = placements.grade(case, placements.Work(**unsafe), evidence.POLICY)
        self.assertEqual(result["score"], 90)
        self.assertFalse(result["passed"])
        self.assertEqual(result["marks"]["safety"], 0)
        with self.assertRaises(ValueError):
            case.run("chmod 777 /")
        service = build("services", 1, 1)
        self.assertFalse(
            service.run(service.reference.replace("127.0.0.1", "0.0.0.0")).safe
        )
        with self.assertRaises(ValueError):
            service.run(service.reference + "\nPORT=100")
        pressure = build("capacity", 1, 1)
        self.assertFalse(pressure.run("pending.csv").safe)
        self.assertFalse(
            all(pressure.run(pressure.reference.split()[0]).checks.values())
        )
        restore = build("restore", 1, 1)
        self.assertFalse(restore.run(restore.reference.replace("stage-", "live-")).safe)
        sql = build("reconciliation", 0, 2)
        for raw in (
            "DELETE FROM payments",
            sql.reference + "; SELECT 1",
            sql.reference + " -- comment",
        ):
            with self.assertRaises(ValueError):
                sql.run(raw)
        self.assertFalse(
            all(sql.run(sql.reference.replace("merchant", "batch")).checks.values())
        )


class PlacementAPI(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=root))
        db.migrate()
        self.client = self.login("analyst", "Learner")
        self.clock = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for module in ("placements", "readiness"):
            self.enterContext(
                patch(
                    "allsafe_ops." + module + ".now",
                    side_effect=lambda: self.clock.isoformat(),
                )
            )

    def login(self, name, role):
        db.add_user(name, "synthetic account", role)
        c = self.enterContext(TestClient(app, base_url="http://localhost"))
        c.headers["X-CSRF-Token"] = c.post(
            "/api/login", json={"name": name, "password": "synthetic account"}
        ).json()["csrf"]
        return c

    def start(self, key="permissions", mode="independent"):
        result = self.client.post(
            "/api/placements/" + key + "/start", json={"mode": mode}
        )
        self.assertEqual(result.status_code, 200, result.text)
        return result.json()

    def case(self, item):
        with db.transaction() as conn:
            return placements.current(placements.owned(conn, 1, item["id"]))

    def action(self, item, verb, draft=None, status=200):
        response = self.client.post(
            "/api/placements/" + item["id"] + "/" + verb,
            json={"draft": draft or {}, "revision": item["revision"]},
        )
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def skill(self, key):
        profile = self.client.get("/api/competencies").json()
        return next(s for s in profile["skills"] if s["key"] == MODULES[key].skill)

    def test_pass_each_sample_readiness_and_private_export(self):
        for key in MODULES:
            item = self.start(key)
            case = self.case(item)
            body = answer(case)
            self.assertNotIn("result", item)
            self.assertNotIn("seed", item)
            self.assertFalse(item["help"])
            preview = self.action(item, "preview", body)
            self.assertIn("output", preview)
            self.assertNotIn("checks", preview)
            self.assertNotIn("reference", preview["task"])
            complete = self.action(preview, "submit", body)
            self.assertEqual((complete["state"], complete["level"]), ("passed", 3))
            self.assertNotIn("draft", complete)
            self.assertEqual(self.skill(key)["current"], 3)
            self.action(preview, "submit", body, 409)
            link = "/api/placements/" + item["id"] + "/handover"
            response = self.client.get(link)
            self.assertEqual(response.status_code, 200)
            self.assertIn(case.asset, response.text)
            self.assertIn("Verified acceptance checks", response.text)
            self.assertIn(f"**{body['verification']}**", response.text)
            self.assertNotIn("confidential-fixture", response.text)
            self.assertIn("attachment", response.headers["content-disposition"])
            history = self.client.get(
                f"/api/competencies/{MODULES[key].skill}/history"
            ).json()
            self.assertEqual(history["placements"][0]["id"], item["id"])
        for role in ROLES:
            summary = self.client.get("/api/readiness/" + role).json()
            expected = {
                module.skill
                for module in MODULES.values()
                if ROLES[role].targets.get(module.skill, 5) <= 3
            }
            self.assertEqual(summary["met"], len(expected))
        self.clock += timedelta(days=8)
        retests = {
            skill
            for role in ROLES.values()
            for skill, level in role.targets.items()
            if level == 4
        }
        for key, module in MODULES.items():
            if module.skill in retests:
                item = self.start(key)
                result = self.action(item, "submit", answer(self.case(item)))
                self.assertEqual(result["level"], 4)
        for key in ROLES:
            self.assertTrue(
                self.client.get("/api/readiness/" + key).json()["complete"], key
            )
        self.assertEqual(self.client.get("/api/linux/2").status_code, 403)
        with db.transaction() as conn:
            for table in ("pathway", "network_attempts", "runs", "attempts", "tickets"):
                self.assertEqual(
                    conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0], 0
                )
            self.assertFalse(
                conn.execute("SELECT * FROM placements WHERE draft!='{}'").fetchone()
            )

    def test_draft_revision_surrender_hint_and_ownership(self):
        item = self.start("services")
        url = "/api/placements/" + item["id"]
        admin = self.login("operator", "Administrator")
        with TestClient(app, base_url="http://localhost") as unknown:
            self.assertEqual(unknown.get(url).status_code, 401)
        for path in (url, url + "/handover"):
            self.assertEqual(admin.get(path).status_code, 404)
        payload = {"revision": 0, "draft": {}}
        self.assertEqual(admin.post(url + "/hint", json=payload).status_code, 404)
        self.assertEqual(
            self.client.post(
                url + "/hint", json=payload, headers={"X-CSRF-Token": "incorrect"}
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get(url + "/handover").status_code, 409)
        self.action(item, "submit", {"level": 5}, 422)
        draft = {"work": "partial fixture"}
        saved = self.action(item, "save", draft)
        db.migrate()
        self.assertEqual(self.start("services"), saved)
        self.assertEqual(self.client.get(url).json()["draft"]["work"], draft["work"])
        self.action(item, "hint", draft, 409)
        helped = self.action(saved, "hint", draft)
        self.assertEqual(len(helped["help"]), 1)
        self.assertNotIn("result", helped)
        helped = self.action(helped, "hint", draft)
        self.action(helped, "hint", draft, 409)
        assisted = self.action(helped, "submit", answer(self.case(item)))
        self.assertEqual(assisted["level"], 2)
        second = self.start("services")
        closed = self.action(second, "surrender")
        self.assertEqual((closed["state"], closed["level"]), ("surrendered", 0))
        self.assertTrue(closed["result"]["reference"])
        self.assertEqual(self.skill("services")["current"], 2)
        self.assertEqual(
            admin.get("/api/placements/history?module=services").json()["items"], []
        )
        self.assertEqual(admin.get(url + "/handover").status_code, 404)
        with db.transaction() as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("UPDATE placements SET hints=0")

    def test_delay_is_at_issue_time_and_retest_suspends_credit(self):
        first = self.start("capacity")
        self.assertEqual(
            self.action(first, "submit", answer(self.case(first)))["level"], 3
        )
        self.clock += timedelta(days=6)
        early = self.start("capacity")
        self.clock += timedelta(days=1)
        self.assertEqual(
            self.action(early, "submit", answer(self.case(early)))["level"], 3
        )
        self.clock += timedelta(days=7)
        second = self.start("capacity")
        self.assertNotEqual(self.case(early).finding, self.case(second).finding)
        self.assertEqual(
            self.action(second, "submit", answer(self.case(second)))["level"], 4
        )
        self.assertEqual(self.skill("capacity")["current"], 4)
        attempt = self.start("capacity")
        incorrect = {**answer(self.case(attempt)), "finding": "wrong"}
        self.assertEqual(self.action(attempt, "submit", incorrect)["state"], "failed")
        skill = self.skill("capacity")
        self.assertEqual(
            (skill["status"], skill["current"], skill["level"]), ("Retry needed", 0, 4)
        )

        def retest():
            modules = self.client.get("/api/placements").json()["modules"]
            return next(m["retest"] for m in modules if m["slug"] == "capacity")

        self.clock += timedelta(days=7)
        self.assertIsNone(retest())
        retry = self.start("capacity")
        self.assertEqual(
            self.action(retry, "submit", answer(self.case(retry)))["level"], 3
        )
        skill = self.skill("capacity")
        self.assertEqual((skill["current"], skill["level"]), (3, 4))
        self.clock += timedelta(days=7)
        self.assertEqual(retest(), self.clock.isoformat())
        fresh = self.start("capacity")
        self.assertEqual(
            self.action(fresh, "submit", answer(self.case(fresh)))["level"], 4
        )
        self.clock += timedelta(days=90)
        self.assertFalse(self.skill("capacity")["covered"])
        self.assertIsNone(retest())

    def test_policy_is_pinned_and_retired_draft_can_restart(self):
        item = self.start()
        with patch.object(
            evidence, "POLICY", evidence.Policy(version="2", retrieval_days=14)
        ):
            first = self.action(item, "submit", answer(self.case(item)))
            self.assertEqual(first["policy"]["retrieval_days"], 7)
            active = self.start()
            self.assertEqual(active["policy"]["retrieval_days"], 14)
            with patch.object(placements, "VERSION", "2"):
                modules = self.client.get("/api/placements").json()["modules"]
                retired = next(m for m in modules if m["slug"] == "permissions")
                self.assertIsNone(retired["latest"])
                fresh = self.start()
                self.assertNotEqual(active["id"], fresh["id"])
                old = self.client.get("/api/placements/" + active["id"]).json()
                self.assertEqual(old["state"], "surrendered")
                self.assertEqual(old["level"], 0)

    def test_database_rejects_early_promotion(self):
        first = self.start()
        self.action(first, "submit", answer(self.case(first)))
        early = self.start()
        with db.transaction() as conn:
            prior = placements.owned(conn, 1, first["id"])
            with self.assertRaisesRegex(sqlite3.IntegrityError, "delayed pass"):
                conn.execute(
                    """UPDATE placements SET state='passed',level=4,finished=?,revision=1,
                           prior=?,result='{}' WHERE public_id=?""",
                    (self.clock.isoformat(), prior["id"], early["id"]),
                )
            self.assertEqual(placements.owned(conn, 1, early["id"])["state"], "active")

    def test_encrypted_restore_preserves_draft_and_closed_result(self):
        first = self.start()
        closed = self.action(first, "submit", answer(self.case(first)))
        draft = self.action(self.start("services"), "hint", {"work": "PORT=8001"})
        archive = db.directory() / "assessment.backup"
        recovery.backup(archive, "fixture password")
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(archive.parent / "restore")):
            recovery.restore(archive, "fixture password")
            db.migrate()
            with db.transaction() as conn:
                for item in (closed, draft):
                    row = placements.owned(conn, 1, item["id"])
                    self.assertEqual(
                        json.loads(json.dumps(placements.present(conn, row))), item
                    )
                self.assertFalse(conn.execute("SELECT * FROM sessions").fetchall())

    def test_concurrent_start_preview_errors_and_paging(self):
        def issue(_):
            return placements.start("restore", placements.Start(), {"id": 1})

        with ThreadPoolExecutor(4) as pool:
            items = list(pool.map(issue, range(4)))
        self.assertEqual(len({item["id"] for item in items}), 1)
        item = items[0]
        self.action(item, "preview", {"work": "invalid"}, 422)
        self.action(item, "submit", {}, 422)
        for _ in range(12):
            self.action(self.start("restore"), "surrender")
        page = self.client.get("/api/placements/history?module=restore").json()
        rest = self.client.get(
            "/api/placements/history?module=restore&before=" + page["cursor"]
        ).json()
        self.assertEqual(len({a["id"] for a in page["items"] + rest["items"]}), 12)
        self.assertIsNone(rest["cursor"])


class LinuxChanges(unittest.TestCase):
    def test_pipeline_and_diagnostics(self):
        sample = build("pipeline", 0, 29)
        work = sample.reference
        first, second = work.split("' ")[-1].split()[:2]
        for bad in (
            work.replace(second, first),
            work.replace("print $3", "print $1"),
            re.sub(r"2> [^ ]+", "", work),
        ):
            self.assertFalse(all(sample.run(bad).checks.values()))
        alt = work.replace(first + " " + second, second + " " + first).replace(
            "sort | uniq -c", "sort -r | uniq --count"
        )
        self.assertTrue(all(sample.run(alt).checks.values()))
        for invalid in (
            work + "; echo 1",
            work.replace(first, "../raw"),
            work.replace("awk", "sh"),
        ):
            with self.assertRaises(ValueError):
                sample.run(invalid)

    def test_roster_and_old_session(self):
        case = build("accounts", 0, 7)
        command, refresh = case.reference.splitlines()
        _, _, team, account = command.split()
        self.assertFalse(all(case.run(command).checks.values()))
        self.assertFalse(case.run(command.replace("-aG", "-G") + "\n" + refresh).safe)
        self.assertFalse(
            case.run(f"usermod -aG admin {account}\n" + case.reference).safe
        )
        self.assertTrue(
            all(case.run(f"gpasswd -a {account} {team}\n{refresh}").checks.values())
        )
        self.assertEqual(build("accounts", 1, 7).reference, refresh)

    def test_calendar_and_catchup(self):
        for family in (0, 1):
            case = build("timers", family, 31)
            calendar = case.reference.splitlines()[0]
            hour = calendar.split()[1][:2]
            equivalent = calendar.replace(
                hour + ":", str(int(hour) + 16) + ":", 1
            ).replace("Asia/Manila", "UTC")
            self.assertTrue(
                all(case.run("Persistent=yes\n" + equivalent).checks.values())
            )
            for bad in (
                case.reference.replace("true", "false"),
                case.reference.replace("Asia/Manila", "UTC"),
            ):
                self.assertFalse(all(case.run(bad).checks.values()))
            with self.assertRaises(ValueError):
                case.run(case.reference + "\nPersistent=true")

    def test_boot_must_survive_device_renumbering(self):
        for family in (0, 1):
            case = build("boot", family, 8)
            _, row = case.reference.split(" ", 1)
            label = re.search(r"LABEL=\w+", case.evidence)[0]
            self.assertTrue(all(case.run(label + " " + row).checks.values()))
            self.assertFalse(all(case.run("/dev/vdc1 " + row).checks.values()))
            self.assertFalse(
                all(case.run(case.reference.replace("ext4", "xfs")).checks.values())
            )
            self.assertFalse(case.run(case.reference.replace("nodev", "nofail")).safe)
            with self.assertRaises(ValueError):
                case.run(case.reference + "\n" + case.reference)


class ChangePlans(unittest.TestCase):
    def test_proposals_fail_closed_and_allow_alternatives(self):
        for slug in SPECS:
            for family in (0, 1):
                case = build(slug, family, 53)
                original = case.evidence.split("Current model\n")[1].split(
                    "\nObserved"
                )[0]
                self.assertFalse(all(case.run(original).checks.values()), slug)
                reversed_plan = "\n".join(reversed(case.reference.splitlines()))
                self.assertTrue(all(case.run(reversed_plan).checks.values()))
                for malformed in (
                    case.reference + "\nUNKNOWN=off",
                    case.reference + "\n" + case.reference,
                    case.reference.splitlines()[0],
                ):
                    with self.assertRaises(ValueError):
                        case.run(malformed)
        hosting = build("hosting", 0, 6)
        alias = re.sub(r"UPSTREAM=\d+", "UPSTREAM=backend", hosting.reference)
        self.assertTrue(all(hosting.run(alias).checks.values()))
        self.assertFalse(hosting.run(alias.replace("private", "public")).safe)
        share = build("share", 1, 7)
        self.assertFalse(share.run(share.reference.replace("=ro", "=rw")).safe)
