"""Upgrade and rollback exercises use synthetic accounts and fresh data directories."""

import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from allsafe_ops import db, evidence, recovery


class Upgrade(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, ALLSAFE_OPS_DATA=str(self.root)))

    def original(self, version):
        db.directory().mkdir(exist_ok=True)
        with closing(db.connect()) as conn:
            for path in sorted((db.ROOT / "migrations").glob("*.sql"))[:version]:
                conn.executescript(path.read_text())
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], version)
            if version:
                conn.execute(
                    "INSERT INTO users(id,name,hash,role) VALUES(1,'analyst','fixture','Learner')"
                )

    def test_every_supported_starting_schema(self):
        for version in range(14):
            with (
                self.subTest(version=version),
                patch.dict(os.environ, ALLSAFE_OPS_DATA=str(self.root / str(version))),
            ):
                self.original(version)
                db.migrate()
                db.migrate()
                with closing(db.connect()) as conn:
                    self.assertEqual(
                        conn.execute("PRAGMA user_version").fetchone()[0], 14
                    )
                    self.assertIsNone(
                        conn.execute("PRAGMA foreign_key_check").fetchone()
                    )
                    self.assertEqual(
                        conn.execute("SELECT count(*) FROM users").fetchone()[0],
                        int(bool(version)),
                    )

    def test_schema_13_collision_recovery_and_rollback(self):
        self.original(13)
        with db.transaction() as conn:
            conn.execute("""INSERT INTO incident_inference(uid,purpose,reference,request,day,started,
                provider,model,policy,decision) VALUES(1,'review','fixture','example','2026-01-01',
                '2026-01-01','mock','test-double','local-v1','timeout')""")
            prior = db.rows(conn, "SELECT * FROM incident_inference")
        archive = self.root / "previous.bin"
        recovery.backup(archive, "synthetic fixture")
        with db.transaction() as conn:
            conn.execute("CREATE TABLE portfolio_work(unexpected TEXT)")
        with self.assertRaises(sqlite3.OperationalError):
            db.migrate()
        with db.transaction() as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 13)
            self.assertEqual(db.rows(conn, "SELECT * FROM incident_inference"), prior)
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(self.root / "clean")):
            recovery.restore(archive, "synthetic fixture")
            with db.transaction() as conn:
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 13)
            db.migrate()
            db.migrate()
            with db.transaction() as conn:
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 14)
                self.assertEqual(
                    db.rows(conn, "SELECT * FROM incident_inference"), prior
                )
                self.assertEqual(db.rows(conn, "SELECT * FROM portfolio_work"), [])

    def test_schema_12_preserves_assessed_ticket_and_key(self):
        from allsafe_ops.incidents import Start

        self.original(12)
        old = '{"mode":"mock","difficulty":"random","categories":[],"minutes":null}'
        self.assertEqual(Start().model_dump_json(exclude={"use_ai"}), old)
        with db.transaction() as conn:
            conn.execute(
                """INSERT INTO incidents(id,uid,request_key,request_body,day,created,difficulty,state,report,closed,review)
                VALUES('case',1,'start-key-original',?,'2026-01-01','2026-01-01','beginner','ARCHIVED','{}','2026-01-02','{}')""",
                (old,),
            )
            conn.execute("INSERT INTO incident_rubrics VALUES('case','{}')")
            conn.execute(
                "INSERT INTO incident_reports VALUES('case',1,'2026-01-01','{}',80,0)"
            )
            conn.execute(
                "INSERT INTO incident_verdicts VALUES('case',1,'2026-01-01','{}')"
            )
            conn.execute(
                """INSERT INTO incident_scores VALUES('case',1,'linux.services','{"score":87,"independent":true}')"""
            )
            prior = db.rows(conn, "SELECT * FROM reviewed_practice")
        db.migrate()
        db.migrate()
        with db.transaction() as conn:
            self.assertEqual(db.rows(conn, "SELECT * FROM reviewed_practice"), prior)
            self.assertEqual(
                conn.execute("SELECT request_body FROM incidents").fetchone()[0], old
            )
            self.assertEqual(db.rows(conn, "SELECT * FROM incident_inference"), [])

    def test_schema_11_preserves_active_rehearsal_and_legacy_scoring(self):
        from allsafe_ops.incidents import Action, Report, engine, fixture, lab, pve

        self.original(11)
        stamp = "2026-01-01T00:00:00+00:00"
        env = fixture.provision("synthetic")
        fixture.apply(env, fixture.generate(env, "beginner", "synthetic"))
        with db.transaction() as conn:
            conn.execute(
                """INSERT INTO incidents(id,uid,request_key,request_body,day,created,difficulty,state,report,mode,since)
                VALUES('example',1,'synthetic-key','{}','2026-01-01',?,'beginner','IN_PROGRESS',?,'pve_mock',?)""",
                (
                    stamp,
                    json.dumps({name: "Original note" for name in Report.model_fields}),
                    stamp,
                ),
            )
            conn.execute(
                "INSERT INTO incident_private VALUES('example',?)", (json.dumps(env),)
            )
            conn.execute(
                "INSERT INTO lab_device(slot,power,inventory) VALUES(1,'running',?)",
                (json.dumps(pve.inventory()),),
            )
            conn.execute(
                """INSERT INTO lab_leases(slot,incident,expires,state,seed,checkpoint)
                VALUES(1,'example','2026-01-01T02:00:00+00:00','ACTIVE','synthetic',?)""",
                (lab.fingerprint(env),),
            )
            original = dict(lab.current(conn))
        db.migrate()
        db.migrate()
        with patch.dict(os.environ, ALLSAFE_OPS_PVE_MOCK="1"), db.transaction() as conn:
            self.assertEqual(dict(lab.current(conn)), original)
            row = engine.owned(conn, 1, "example")
            engine.act(
                conn,
                row,
                stamp,
                Action(action="change", target="service", value="running"),
            )
            engine.act(conn, row, stamp, Action(action="submit"))
            self.assertIsNone(lab.current(conn))
            attempt = engine.verdicts(conn, "example")[0]
            self.assertEqual(attempt["result"]["restoration"], 25)
            self.assertEqual(attempt["report"]["summary"], "Original note")
            self.assertIsNone(attempt["assessment"])
            self.assertFalse(db.rows(conn, "SELECT * FROM reviewed_practice"))

    def test_schema_10_keeps_mock_reports_and_fixture(self):
        self.original(10)
        with db.transaction() as conn:
            conn.execute("""INSERT INTO incidents(id,uid,request_key,request_body,day,created,difficulty,state,report)
                VALUES('example',1,'synthetic-key','{}','2026-01-01','2026-01-01T00:00:00+00:00',
                'beginner','PAUSED','{"summary":"draft"}')""")
            conn.execute(
                """INSERT INTO incident_private VALUES('example','{"version":1}')"""
            )
            conn.execute(
                """INSERT INTO incident_reports VALUES('example',1,'2026-01-01','{"summary":"earlier"}',0,2)"""
            )
            original = dict(conn.execute("SELECT * FROM incidents").fetchone())
        db.migrate()
        db.migrate()
        with closing(db.connect()) as conn:
            self.assertEqual(
                dict(conn.execute("SELECT * FROM incidents").fetchone()),
                dict(original, mode="mock"),
            )
            self.assertEqual(
                conn.execute("SELECT fixture FROM incident_private").fetchone()[0],
                '{"version":1}',
            )
            self.assertEqual(
                conn.execute("SELECT report FROM incident_reports").fetchone()[0],
                '{"summary":"earlier"}',
            )
            self.assertFalse(db.rows(conn, "SELECT * FROM lab_leases"))

    def test_schema_9_saved_placement_survives_incident_upgrade(self):
        from allsafe_ops import placements

        self.original(9)
        user = {"id": 1}
        active = placements.start("restore", placements.Start(), user)
        saved = placements.edit(
            active["id"],
            "hint",
            placements.Edit(
                revision=active["revision"],
                draft=placements.Work(work="Synthetic draft"),
            ),
            user,
        )
        db.migrate()
        db.migrate()
        self.assertEqual(saved, placements.detail(active["id"], user))
        with closing(db.connect()) as conn:
            self.assertFalse(db.rows(conn, "SELECT * FROM incidents"))

    def test_schema_8_observations_survive_upgrade(self):
        self.original(8)
        tables = (
            "network_attempts",
            "assessment_policy",
            "assessment_sessions",
            "skill_evidence",
        )

        def snapshot(conn):
            return [db.rows(conn, f"SELECT * FROM {name}") for name in tables]

        with db.transaction() as conn:
            conn.execute("INSERT INTO pathway(uid,unit) VALUES(1,1001)")
            attempt = conn.execute(
                """INSERT INTO network_attempts(uid,unit,question,answer,correct,at)
                   VALUES(1,1001,1,'"fixture"',1,'2026-01-01T00:00:00+00:00')"""
            ).lastrowid
            evidence.record_lesson(
                conn,
                attempt,
                "linux",
                1,
                [{"kind": "choice"}],
                {"1": {"correct": True}},
                0,
            )
            before = snapshot(conn)
            self.assertTrue(all(before))
        db.migrate()
        db.migrate()
        with closing(db.connect()) as conn:
            self.assertEqual(snapshot(conn), before)
            self.assertFalse(db.rows(conn, "SELECT * FROM placements"))

    def seed(self):
        self.original(7)
        with db.transaction() as conn:
            conn.executescript("""
                INSERT INTO users VALUES(2,'second','fixture','Learner',7,'light');
                INSERT INTO network_progress VALUES(1,1,'{}','[]',100,1);
                INSERT INTO articles(id,uid,kind,title,body,category,tags,status,version,updated)
                VALUES('draft',1,'Personal note','Test','Private','Training','[]','Draft',1,'2026-01-01');
                INSERT INTO linux_labs VALUES(1,0,'{"sample":true}');
                INSERT INTO sql_practice VALUES(1,'review','{"saved":true}','2026-01-01');
                INSERT INTO inventories VALUES(1,2,'[]');
                INSERT INTO campaigns VALUES(1,1,1,NULL,'[{"index":0}]');
                INSERT INTO runs(id,uid,scenario,provider,operational,state,created)
                VALUES('old',1,'handoff-permissions','docker',1,'finished','2026-01-01');
                INSERT INTO attempts VALUES(1,'old','2026-01-01',100,
                    '[{"competency":"File permissions","passed":true}]',94,1);
            """)
            for uid in (1, 2):
                for unit in (1, 1001, 2001, 3055, 4057, 5066):
                    conn.execute(
                        """INSERT INTO pathway VALUES(?,?,?,'[1]','[-1]',120,1,?,'Direct assessment',25,?)""",
                        (
                            uid,
                            unit,
                            json.dumps(
                                {
                                    "1": {
                                        "answer": "sample",
                                        "correct": False,
                                        "first": False,
                                        "retries": 1,
                                    }
                                }
                            ),
                            "2026-01-01" if uid == 1 else None,
                            "draft" if uid == 1 else None,
                        ),
                    )
                    conn.execute(
                        "INSERT INTO network_tickets VALUES(?,?,'New','note','2026-01-01')",
                        (uid, unit),
                    )
                    conn.execute(
                        """INSERT INTO network_attempts(uid,unit,question,answer,correct,at)
                           VALUES(?,?,1,'"sample"',0,'2026-01-01')""",
                        (uid, unit),
                    )

    def snapshot(self):
        tables = (
            "users",
            "network_progress",
            "pathway",
            "network_attempts",
            "network_tickets",
            "linux_labs",
            "articles",
            "sql_practice",
            "inventories",
            "campaigns",
            "runs",
            "attempts",
        )
        with closing(db.connect()) as conn:
            return {
                name: db.rows(conn, f"SELECT * FROM {name} ORDER BY rowid")
                for name in tables
            }

    def test_progress_and_encrypted_rollback(self):
        self.seed()
        before = self.snapshot()
        archive = self.root / "prior.backup"
        recovery.backup(archive, "fixture password")
        db.migrate()
        db.migrate()
        self.assertEqual(self.snapshot(), before)
        with closing(db.connect()) as conn:
            self.assertFalse(db.rows(conn, "SELECT * FROM skill_evidence"))
        with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(self.root / "restore")):
            recovery.restore(archive, "fixture password")
            with closing(db.connect()) as conn:
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 7)
            self.assertEqual(self.snapshot(), before)
            db.migrate()
            self.assertEqual(self.snapshot(), before)

    def test_interrupted_upgrade_rolls_back_ddl(self):
        self.seed()
        before = self.snapshot()
        with db.transaction() as conn:
            conn.execute("CREATE TABLE skill_evidence(unexpected TEXT)")
        with self.assertRaises(sqlite3.OperationalError):
            db.migrate()
        self.assertEqual(self.snapshot(), before)
        with closing(db.connect()) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 7)
            self.assertIsNone(
                conn.execute(
                    "SELECT name FROM sqlite_master WHERE name='assessment_sessions'"
                ).fetchone()
            )
