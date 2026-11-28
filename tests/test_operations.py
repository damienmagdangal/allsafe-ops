import concurrent.futures
import hashlib
import hmac
import json
import os
import tempfile
import unittest
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import Mock, patch
from fastapi import HTTPException
from fastapi.testclient import TestClient
from cryptography.exceptions import InvalidTag
from allsafe_ops import events, operations as ops
from allsafe_ops.api import app
from allsafe_ops.db import migrate,transaction,add_user,localday
from allsafe_ops.recovery import backup,restore


class ControlPlane(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        p=patch.dict(os.environ,ALLSAFE_OPS_DATA=self.folder.name)
        p.start()
        self.addCleanup(p.stop)
        migrate()
        add_user("learner","test account secret","Learner")
        self.client=TestClient(app,base_url="http://localhost")
        self.addCleanup(self.client.close)
        self.client.headers["X-CSRF-Token"]=self.client.post("/api/login",json={"name":"learner","password":"test account secret"}).json()["csrf"]
        self.user={"id":1,"role":"Learner"}
        self.provider=Mock()
        self.provider.inspect.return_value={"network":"none"}
        self.provider.snapshot.return_value="clean"
        self.provider.execute.return_value=True

    def reserve(self):
        with transaction() as db:
            return ops.reserve(db,1,"handoff-permissions","docker")

    def process(self):
        return ops.process_one(lambda *args:self.provider)

    def test_concurrent_quota_and_midnight(self):
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            futures=[pool.submit(self.reserve) for _ in range(5)]
        self.assertEqual(sum(f.exception() is None for f in futures),1)
        for i in range(4):
            if i:self.reserve()
            self.process()
            with transaction() as db:
                db.execute("UPDATE tickets SET status='Closed'")
                db.execute("UPDATE runs SET state='finished'")
        with self.assertRaises(HTTPException):self.reserve()
        self.assertEqual(localday(datetime(2026,11,28,16,tzinfo=timezone.utc)),"2026-11-29")

    def test_failed_symptom_and_recovery(self):
        rid=self.reserve()
        self.provider.execute.side_effect=[True,True,True,False]
        self.provider.restore.side_effect=OSError()
        self.process()
        with transaction() as db:
            self.assertEqual(db.execute("SELECT state FROM runs").fetchone()[0],"recovery")
            self.assertEqual(db.execute("SELECT count(*) FROM tickets").fetchone()[0],0)
            with self.assertRaises(HTTPException):ops.reserve(db,1,"handoff-permissions","docker")
            ops.action(db,rid,{"id":1,"role":"Administrator"},"recover")
        self.process()
        self.reserve()

    def test_failed_preparation_verified_cleanup(self):
        self.reserve()
        self.provider.execute.return_value=False
        self.process()
        self.provider.destroy.assert_called_once()
        self.reserve()

    def test_restart_and_emergency_stop(self):
        self.reserve()
        with transaction() as db:
            db.execute("UPDATE runs SET state='preparing'")
            ops.restart_recovery(db)
            self.assertEqual(db.execute("SELECT state FROM runs").fetchone()[0],"recovery")
            db.execute("UPDATE settings SET killed=1")
            with self.assertRaises(HTTPException):ops.reserve(db,1,"free-shell","docker")

    def test_authorization_and_protocol(self):
        c=self.client
        self.assertEqual(c.get("/api/admin").status_code,403)
        self.assertEqual(c.put("/api/settings",headers={"X-CSRF-Token":"invalid"},json={"theme":"dark","weekly":7}).status_code,403)
        self.assertEqual(c.get("/assets/handlers.json").status_code,404)
        self.assertNotIn("root_cause",c.get("/api/overview").text)
        self.assertEqual(c.post("/api/logout").status_code,200)
        self.assertEqual(c.get("/api/me").status_code,401)

    def test_kms_revisions_search_and_private_drafts(self):
        c=self.client
        def doc(title,body="",version=0):return {"kind":"Personal note","title":title,"body":body,"version":version}
        a=c.post("/api/knowledge",json=doc("Linux permissions","team read")).json()["id"]
        b=c.post("/api/knowledge",json=doc("Handoff","[["+a+"]]" )).json()["id"]
        self.assertEqual(c.get("/api/knowledge/"+a).json()["backlinks"][0]["id"],b)
        self.assertEqual(c.get("/api/knowledge?q=permissions").json()["articles"][0]["id"],a)
        self.assertEqual(c.put("/api/knowledge/"+a,json=doc("Changed","test",1)).status_code,200)
        self.assertEqual(c.put("/api/knowledge/"+a,json=doc("Stale","test",1)).status_code,409)
        self.assertEqual(c.post(f"/api/knowledge/{a}/restore/1?current=2").status_code,200)
        self.assertIn("team read",c.get(f"/api/knowledge/{a}/export").text)
        f=c.post(f"/api/knowledge/{a}/files?name=note.txt",content=b"synthetic observation").json()["url"]
        self.assertEqual(c.get(f).content,b"synthetic observation")
        add_user("second","second account password","Learner")
        c.post("/api/login",json={"name":"second","password":"second account password"})
        self.assertEqual(c.get(f).status_code,404)
        self.assertEqual(c.get("/api/knowledge?q=permissions").json()["articles"],[])

    def test_workboard_prerequisites(self):
        c=self.client
        tid=c.put("/api/tasks/0",json={"title":"Read course"}).json()["id"]
        nxt={"title":"Practice","stage":"Ready","prerequisite":tid}
        self.assertEqual(c.put("/api/tasks/0",json=nxt).status_code,409)
        c.put(f"/api/tasks/{tid}",json={"title":"Read course","stage":"Completed"})
        self.assertEqual(c.put("/api/tasks/0",json=nxt).status_code,200)
        self.assertEqual(len(c.get("/api/overview").json()["tasks"]),2)

    def test_outbox_failure_retry_and_signing(self):
        with transaction() as db:
            db.execute("UPDATE settings SET integration=1")
            key=events.emit(db,"integration.test","unit-test")
        with patch.object(events,"deliver",return_value=503):
            for _ in range(5):
                with transaction() as db:db.execute("UPDATE events SET due=0")
                events.send_one()
        with transaction() as db:
            self.assertEqual(db.execute("SELECT state FROM events WHERE id=?",(key,)).fetchone()[0],"failed")
            self.assertEqual(db.execute("SELECT count(*) FROM deliveries").fetchone()[0],5)
        with patch.dict(os.environ,ALLSAFE_OPS_WEBHOOK_TOKEN="x"*30,ALLSAFE_OPS_WEBHOOK_HMAC="sign",ALLSAFE_OPS_WEBHOOK_URL="http://local/hooks",ALLSAFE_OPS_WEBHOOK_IP="169.254.169.254"):
            h=events.headers(b"event")
            expected=hmac.new(b"sign",h["X-Allsafe-Timestamp"].encode()+b".event",hashlib.sha256).hexdigest()
            self.assertEqual(h["X-Allsafe-Signature"],"sha256="+expected)
            with self.assertRaises(ValueError):events.destination()

    def test_encrypted_backup_recovery(self):
        self.client.post("/api/knowledge",json={"title":"My incident","body":"confirmed repair","kind":"Incident report"})
        archive=Path(self.folder.name)/"archive.enc"
        backup(archive,"unique recovery passphrase")
        self.assertNotIn(b"confirmed repair",archive.read_bytes())
        with patch.dict(os.environ,ALLSAFE_OPS_DATA=self.folder.name+"/restore"):
            with self.assertRaises(InvalidTag):restore(archive,"incorrect passphrase")
            restore(archive,"unique recovery passphrase")
            with transaction() as db:
                self.assertEqual(db.execute("SELECT title FROM articles").fetchone()[0],"My incident")
                self.assertEqual(db.execute("SELECT count(*) FROM sessions").fetchone()[0],0)
            with self.assertRaises(ValueError):restore(archive,"unique recovery passphrase")
