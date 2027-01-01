"""The expanded rotation must stay private and reversible for every approved fault."""

import json
import os
import unittest
from unittest.mock import patch

from test_incidents import IncidentClient, REPORT
from allsafe_ops import db
from allsafe_ops.incidents import fixture, catalog, observer
from allsafe_ops.skills import SKILLS


class Rotation(unittest.TestCase):
    def test_generation_reproduction_and_approved_alternatives(self):
        seen = set()
        for level in catalog.LEVELS:
            for i in range(180):
                seed = str(i)
                env = fixture.provision(seed)
                fixture.rotation(env, "rotation")
                self.assertTrue(observer.healthy(env))
                plan = fixture.generate(env, level, seed)
                self.assertTrue(fixture.approved(env, level, plan))
                self.assertFalse(
                    fixture.approved(
                        env, level, dict(plan, delta={**plan["delta"], "other": "op"})
                    )
                )
                fixture.apply(env, plan)
                self.assertTrue(observer.reproduced(env, plan))
                spec = fixture.template(env, level)
                self.assertEqual(len(spec.hints), 5)
                if plan["code"] in catalog.CASES:
                    self.assertIn(spec.skill, SKILLS)
                seen.add(plan["code"])
                for key in plan["delta"]:
                    alternative = (
                        catalog.PARTS[key].alternate if key in catalog.PARTS else None
                    )
                    fixture.change(env, key, alternative or env["baseline"][key], True)
                self.assertTrue(observer.healthy(env), plan["code"])
        self.assertEqual({int(code[1:]) for code in seen}, set(range(1, 31)))

    def test_reject_wrong_difficulty_or_category(self):
        env = fixture.provision("x")
        fixture.rotation(env, "data")
        plan = {"code": "I18", "delta": catalog.delta("I18")}
        self.assertFalse(fixture.approved(env, "beginner", plan))
        self.assertTrue(fixture.approved(env, "intermediate", plan))
        env["rotation"] = "delivery"
        self.assertFalse(fixture.approved(env, "intermediate", plan))


class RotationAPI(IncidentClient):
    def test_all_new_templates_through_private_api(self):
        with patch.dict(os.environ, ALLSAFE_OPS_MOCK_DAILY="40"):
            for code, spec in catalog.CASES.items():
                level = {"B": "beginner", "I": "intermediate", "A": "advanced"}[code[0]]
                with (
                    self.subTest(code=code),
                    patch.object(catalog, "choose", return_value=code),
                ):
                    self.create(
                        "rotation-case-" + code,
                        difficulty=level,
                        categories=[spec.category],
                    )
                    self.assertEqual(self.item["state"], "READY")
                    self.send("accept")
                    self.assertNotIn(spec.cause, json.dumps(self.item))
                    self.assertNotIn(spec.explanation, json.dumps(self.item))
                    self.assertNotIn('"delta"', json.dumps(self.item))

                    def probe(name):
                        self.send("probe", target=name)
                        return self.item["revision"]

                    primary, *other = spec.fields
                    diagnostic = catalog.PARTS[primary].probe
                    self.save(dict(REPORT, diagnosis={"test": diagnostic}))
                    first = probe("request")
                    evidence = [probe(diagnostic), probe("boot"), probe("health")]
                    for key in spec.fields:
                        self.send(
                            "change",
                            target=key,
                            value=catalog.BASE.get(key, "transaction"),
                        )
                    edit = self.item["revision"]
                    client = probe("request")
                    probe("visitor")
                    boot = probe("boot")
                    ticket = self.item["ticket"]
                    self.save(
                        dict(
                            REPORT,
                            diagnosis=dict(
                                primary=primary,
                                contributor=other[0] if other else "",
                                effect=ticket["symptoms"].split()[4],
                                test=diagnostic,
                            ),
                            impact=ticket["title"],
                            timeline=f"#{first} then #{client}",
                            resolution=f"Applied #{edit}",
                            verification=f"Verified #{client}",
                            evidence=" ".join(f"#{n}" for n in evidence),
                            prevention=f"Confirm #{boot}",
                        )
                    )
                    self.send("submit")
                    self.assertEqual(self.item["outcome"], "RESOLVED")
                    self.assertTrue(
                        self.item["attempts"][0]["assessment"]["cause_supported"]
                    )
                    self.assertEqual(self.item["review"]["cause"], spec.cause)
                    preview = self.c.get(
                        "/api/portfolio/incidents/" + self.item["id"] + "/preview"
                    ).json()["markdown"]
                    self.assertIn(spec.title, preview)
                    self.assertNotIn("Private synthetic", preview)
                    self.assertNotIn(self.item["id"], preview)
        self.clean()

    def test_hint_and_scope(self):
        self.create(categories=["data", "systems"], status=422)
        self.create(categories=["data"])
        self.send("accept")
        self.send("hint")
        self.assertEqual(len(self.item["help"]), 1)
        self.assertIsNone(self.item["review"])
        self.send("surrender")
        self.assertTrue(self.item["review"])
        with db.transaction() as conn:
            self.assertIsNone(conn.execute("SELECT 1 FROM incident_private").fetchone())


class OutcomeChecks(unittest.TestCase):
    def setUp(self):
        self.env = fixture.provision("observer")
        fixture.rotation(self.env, "rotation")
        fixture.apply(self.env, {"code": "I20", "delta": catalog.delta("I20")})

    def test_static_success_cannot_mask_missing_data(self):
        original = fixture.request

        def superficial(config, records, **kwargs):
            if kwargs.get("visitor"):
                return original(config, records, **kwargs)
            return (200, 201, records + 1)

        with patch.object(fixture, "request", side_effect=superficial):
            result = observer.validate(self.env)
            self.assertFalse(result["checks"][observer.WRITE])
            self.assertFalse(result["checks"][observer.RESTART])
            self.assertNotEqual(result["outcome"], "RESOLVED")

    def test_missing_or_invalid_state_needs_reassessment(self):
        for layer in ("running", "saved", "baseline"):
            with patch.dict(self.env[layer], volume="unobserved"):
                with self.assertRaises(TimeoutError):
                    observer.validate(self.env)
        del self.env["running"]["startup"]
        with self.assertRaises(TimeoutError):
            observer.validate(self.env)

    def test_unrelated_changes_and_transient_repairs(self):
        fixture.change(self.env, "archive", "verified", False)
        self.assertEqual(observer.validate(self.env)["reason"], "Temporary workaround")
        fixture.change(self.env, "archive", "verified", True)
        self.assertEqual(observer.validate(self.env)["outcome"], "RESOLVED")
        fixture.change(self.env, "image", "hotfix", True)
        self.assertEqual(observer.validate(self.env)["reason"], "New operational risk")
