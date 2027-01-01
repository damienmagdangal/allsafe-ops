import unittest
from datetime import UTC, datetime
from scripts.commissioning import CHECKS, inspect, worksheet, unique


class Worksheet(unittest.TestCase):
    def test_static_review_cannot_enable_live_access(self):
        now = datetime(2027, 1, 1, tzinfo=UTC)
        self.assertTrue(inspect(worksheet(), now)["gaps"])
        full = dict(
            worksheet(),
            observed_at=now.isoformat(),
            free_mib=14000,
            free_gib=150,
            store_gib=256,
            storage_healthy=True,
            checks=dict.fromkeys(CHECKS, True),
        )
        self.assertEqual(
            inspect(full, now),
            dict(live=False, review="ready for human review", gaps=[]),
        )
        for k in CHECKS:
            self.assertTrue(
                inspect(dict(full, checks={**full["checks"], k: False}), now)["gaps"]
            )
        for patch in (
            {"free_mib": 11000},
            {"storage_healthy": False},
            {"free_gib": 90},
            {"observed_at": "2024-01-01T00:00:00Z"},
        ):
            self.assertTrue(inspect({**full, **patch}, now)["gaps"])
        with self.assertRaises(ValueError):
            inspect(dict(full, token="forbidden"), now)
        with self.assertRaises(ValueError):
            unique([("one", True), ("one", False)])
