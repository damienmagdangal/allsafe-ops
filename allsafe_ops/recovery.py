import hashlib
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from .db import connect, directory

MAGIC = b"ALLSAFE-BACKUP-1\n"


def key(password, salt):
    if len(password) < 12:
        raise ValueError("Use a passphrase with at least 12 characters.")
    return hashlib.scrypt(
        password.encode(), salt=salt, n=32768, r=8, p=1, maxmem=64 * 1024**2, dklen=32
    )


def backup(path, password):
    with closing(connect()) as db, closing(sqlite3.connect(":memory:")) as snapshot:
        db.backup(snapshot)
        snapshot.execute("PRAGMA foreign_keys=ON")
        snapshot.execute("DELETE FROM grants")
        snapshot.execute("DELETE FROM sessions")
        snapshot.execute("DELETE FROM failures")
        snapshot.execute(
            "UPDATE settings SET paused=1,killed=0,integration=0,heartbeat=0,health='{}'"
        )
        snapshot.execute(
            "UPDATE runs SET state='recovery' WHERE state NOT IN ('finished','failed')"
        )
        # A restored copy cannot inherit the original rehearsal's active lease.
        if snapshot.execute("PRAGMA user_version").fetchone()[0] >= 11:
            from .incidents import engine, lab
            from .db import now

            snapshot.row_factory = sqlite3.Row
            lease = lab.current(snapshot)
            if lease and lease["state"] != "RECOVERY_REQUIRED":
                record = dict(
                    snapshot.execute(
                        "SELECT * FROM incidents WHERE id=?", (lease["incident"],)
                    ).fetchone()
                )
                engine.quarantine(snapshot, record, now(), "backup")
        snapshot.commit()
        snapshot.execute("VACUUM")
        contents = bytearray(snapshot.serialize())
        # In-memory deserialization requires rollback-journal database header bytes.
        contents[18:20] = b"\x01\x01"
    salt, nonce = os.urandom(16), os.urandom(12)
    encoded = AESGCM(key(password, salt)).encrypt(nonce, bytes(contents), MAGIC)
    with open(path, "xb") as f:
        f.write(MAGIC + salt + nonce + encoded)


def restore(path, password):
    dest = directory() / "allsafe_ops.db"
    if dest.exists():
        raise ValueError("Restore into a fresh ALLSAFE_OPS_DATA directory.")
    blob = Path(path).read_bytes()
    if not blob.startswith(MAGIC):
        raise ValueError("Invalid backup.")
    data = blob[len(MAGIC) :]
    raw = AESGCM(key(password, data[:16])).decrypt(data[16:28], data[28:], MAGIC)
    with closing(sqlite3.connect(":memory:")) as check:
        check.deserialize(raw)
        if (
            check.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
            or check.execute("PRAGMA foreign_key_check").fetchone()
        ):
            raise ValueError("Backup failed integrity verification.")
    dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as temp:
        temp.write(raw)
        temp.flush()
        os.fsync(temp.fileno())
    try:
        os.link(temp.name, dest)
    finally:
        os.unlink(temp.name)
