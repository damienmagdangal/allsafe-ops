import hashlib
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
MANILA = ZoneInfo("Asia/Manila")


def directory():
    return Path(os.environ.get("ALLSAFE_OPS_DATA", "data")).resolve()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def localday(at=None):
    return (at or datetime.now(timezone.utc)).astimezone(MANILA).date().isoformat()


def connect():
    db = sqlite3.connect(
        directory() / "allsafe_ops.db", timeout=15, isolation_level=None
    )
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def migrate():
    directory().mkdir(parents=True, exist_ok=True, mode=0o700)
    db = connect()
    try:
        for attempt in range(30):
            try:
                db.execute("PRAGMA journal_mode=WAL")
                break
            except sqlite3.OperationalError as exc:
                if "locked" not in str(exc) or attempt == 29:
                    raise
                time.sleep(0.1)
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14) or (
            version
            and not db.execute(
                "SELECT 1 FROM sqlite_master WHERE name='runs'"
            ).fetchone()
        ):
            raise RuntimeError("Unrecognized database. Preserve a copy for migration.")
        if (
            version == 0
            and db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()
        ):
            raise RuntimeError("Unrecognized database. Preserve a copy for migration.")
        for path in sorted((ROOT / "migrations").glob("*.sql")):
            if int(path.name.split("_")[0]) > version:
                statement = ""
                for line in path.read_text().splitlines(keepends=True):
                    statement += line
                    if sqlite3.complete_statement(statement):
                        db.execute(statement)
                        statement = ""
                if statement.strip():
                    raise RuntimeError("Incomplete migration statement in " + path.name)
        db.commit()
    finally:
        db.close()


@contextmanager
def transaction():
    db = connect()
    try:
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    finally:
        db.close()


def rows(db, sql, args=()):
    return [dict(r) for r in db.execute(sql, args)]


def identifier(db, prefix):
    year = int(localday()[:4])
    n = db.execute(
        "INSERT INTO sequences VALUES(?,?,1) ON CONFLICT(prefix,year) DO UPDATE SET n=n+1 RETURNING n",
        (prefix, year),
    ).fetchone()[0]
    return f"{prefix}-{year}-{n:04d}"


def audit(db, action, uid=None, run=None, detail=""):
    db.execute(
        "INSERT INTO audit(at,uid,run,action,detail) VALUES(?,?,?,?,?)",
        (now(), uid, run, action, detail),
    )


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    result = hashlib.scrypt(
        password.encode(),
        salt=bytes.fromhex(salt),
        n=32768,
        r=8,
        p=1,
        maxmem=64 * 1024**2,
    )
    return salt + "." + result.hex()


def add_user(name, password, role):
    if (
        not re.fullmatch(r"[a-z][a-z0-9_-]{1,31}", name)
        or not 12 <= len(password) <= 200
    ):
        raise ValueError(
            "Use a 2–32 character lowercase account name and a 12–200 character password."
        )
    hashed = password_hash(password)
    with transaction() as db:
        db.execute(
            "INSERT INTO users(name,hash,role) VALUES(?,?,?)", (name, hashed, role)
        )
        audit(db, "account.created", detail=name)
