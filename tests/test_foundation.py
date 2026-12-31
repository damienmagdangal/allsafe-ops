import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from allsafe_ops.db import add_user, migrate, password_hash, transaction


class Database(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        conf = patch.dict(os.environ, ALLSAFE_OPS_DATA=temp.name)
        conf.start()
        self.addCleanup(conf.stop)

    def test_migrate_twice_and_password_storage(self):
        migrate()
        add_user("analyst01", "example-only-password", "Learner")
        migrate()
        with transaction() as db:
            hashed = db.execute("SELECT hash FROM users").fetchone()[0]
        self.assertEqual(
            password_hash("example-only-password", hashed.split(".")[0]), hashed
        )
        self.assertNotIn("password", hashed)

    def test_concurrent_migrations(self):
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda _: migrate(), range(12)))
        with transaction() as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 10)

    def test_unknown_database_preserved(self):
        with sqlite3.connect(
            Path(os.environ["ALLSAFE_OPS_DATA"]) / "allsafe_ops.db"
        ) as db:
            db.execute("CREATE TABLE legacy_notes(body)")
        with self.assertRaises(RuntimeError):
            migrate()
