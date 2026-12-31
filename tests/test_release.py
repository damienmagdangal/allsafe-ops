"""Offline release drills. Use temporary records and no external services."""

import json
import os
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from time import perf_counter
from unittest.mock import patch

from fastapi.testclient import TestClient

from allsafe_ops import db, portfolio, recovery
from allsafe_ops.api import app
from test_career import ONE, PRIVATE, workbook
from test_incidents import IncidentClient, REPORT


class Release(IncidentClient):
    def test_atomic_project_save_and_interrupted_session(self):
        data = dict(version=1, workbook={"scope": PRIVATE})
        self.c.put(ONE, headers={"If-Match": '"0"'}, json=data).raise_for_status()
        prior = self.c.get(ONE).json()
        with patch.object(
            portfolio, "audit", side_effect=sqlite3.OperationalError("interrupted")
        ):
            with self.assertRaises(sqlite3.OperationalError):
                self.c.put(
                    ONE,
                    headers={"If-Match": '"1"'},
                    json=dict(version=1, workbook=workbook(), complete=True),
                )
        self.c.post("/api/logout")
        self.assertEqual(self.c.get(ONE).status_code, 401)
        db.migrate()
        with TestClient(app, base_url="http://localhost") as new:
            csrf = new.post(
                "/api/login", json=dict(name="engineer", password="synthetic password")
            ).json()["csrf"]
            self.assertEqual(new.get(ONE).json(), prior)
            self.assertEqual(new.get(ONE + "/preview").status_code, 409)
            new.put(
                ONE,
                headers={"If-Match": '"1"', "X-CSRF-Token": csrf},
                json=dict(version=1, workbook=workbook(), complete=True),
            ).raise_for_status()
            self.assertEqual(new.get(ONE).json()["revision"], 2)

    def test_restored_lab_holds_review_and_case_until_cleanup(self):
        with patch.dict(
            os.environ, ALLSAFE_OPS_PVE_MOCK="1", ALLSAFE_OPS_INCIDENT_AI="mock"
        ):
            self.create(use_ai=True, mode="pve_mock")
            self.send("accept")
            self.save(dict(REPORT, summary=PRIVATE))
            self.send("pause")
            archive = db.directory() / "pending.backup"
            recovery.backup(archive, "synthetic backup")
            with patch.dict(os.environ, ALLSAFE_OPS_DATA=str(archive.parent / "copy")):
                recovery.restore(archive, "synthetic backup")
                db.migrate()
                with TestClient(app, base_url="http://localhost") as c:
                    c.post(
                        "/api/login",
                        json=dict(name="engineer", password="synthetic password"),
                    ).raise_for_status()
                    ticket = c.get(self.path).json()
                    self.assertEqual(ticket["state"], "RECOVERY_REQUIRED")
                    self.assertEqual(ticket["report"]["summary"], PRIVATE)
                    self.assertIsNone(ticket["review"])
                    self.assertIsNone(ticket["coaching"])
                    self.assertEqual(
                        c.get(
                            "/api/portfolio/incidents/" + ticket["id"] + "/preview"
                        ).status_code,
                        409,
                    )
                    stats = c.get("/api/career").json()["practice"]
                    self.assertEqual((stats["pending"], stats["assessed"]), (1, 0))
            self.assertEqual(self.c.get(self.path).json()["state"], "PAUSED")
            self.send("cancel")
            self.clean()

    def test_large_history_and_concurrent_readers(self):
        # Replicate one genuine synthetic scorecard. Never read the configured user database.
        other = self.login("peer", "Administrator")
        self.create()
        self.send("accept")
        self.send("change", target="service", value="running")
        self.save(dict(REPORT, summary=PRIVATE))
        self.send("submit")
        self.assertEqual(self.item["outcome"], "RESOLVED")
        with db.transaction() as conn:
            conn.execute("CREATE TEMP TABLE series(n INTEGER PRIMARY KEY)")
            conn.executemany(
                "INSERT INTO series VALUES(?)", ((i,) for i in range(1, 2001))
            )
            conn.execute(
                """INSERT INTO incidents(id,uid,request_key,request_body,day,created,difficulty,number,
                state,report,outcome,review,closed,elapsed)
                SELECT 'sample'||n,CASE WHEN n<=1000 THEN 1 ELSE 2 END,'series'||n,'{}',day,created,difficulty,
                'INC-demo-'||n,state,report,outcome,review,closed,n FROM incidents,series WHERE id=?""",
                (self.item["id"],),
            )
            for table, fields in (
                ("incident_rubrics", "policy"),
                ("incident_events", "revision,at,elapsed,state,event"),
                ("incident_reports", "revision,submitted,report,hints,elapsed"),
                ("incident_verdicts", "revision,at,result"),
                ("incident_scores", "revision,skill,card"),
            ):
                conn.execute(
                    f"""INSERT INTO {table} SELECT 'sample'||n,{fields} FROM {table},series
                        WHERE incident=?""",
                    (self.item["id"],),
                )
            self.assertIsNone(conn.execute("PRAGMA foreign_key_check").fetchone())

        def read(client):
            started = perf_counter()
            response = client.get("/api/career")
            elapsed = perf_counter() - started
            response.raise_for_status()
            self.assertLess(len(response.content), 16384)
            self.assertNotIn("private-marker", response.text)
            p = response.json()["practice"]
            self.assertEqual(p["concluded"], 1001 if client is self.c else 1000)
            self.assertEqual(
                p["times"]["all"]["median"], 500 if client is self.c else 1500.5
            )
            return elapsed

        results = [read(self.c) for _ in range(5)]
        with ThreadPoolExecutor(2) as pool:
            overlap = list(pool.map(read, [self.c, other]))
        if os.getenv("ALLSAFE_OPS_QA_TIMINGS") == "1":
            print(
                json.dumps(
                    dict(
                        rows=2001,
                        median_ms=round(median(results) * 1000, 1),
                        max_ms=round(max(results) * 1000, 1),
                        parallel_max_ms=round(max(overlap) * 1000, 1),
                    )
                )
            )
        # A generous ceiling catches query explosions without relying on hardware-specific timings.
        self.assertLess(max(results + overlap), 5)
