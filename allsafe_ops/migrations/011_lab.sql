-- All rows describe one synthetic rehearsal device. Nothing identifies a live endpoint.
ALTER TABLE incidents ADD COLUMN mode TEXT NOT NULL DEFAULT 'mock'
    CHECK(mode IN ('mock','pve_mock'));

CREATE TABLE lab_device(
    slot INTEGER PRIMARY KEY CHECK(slot=1),
    online INTEGER NOT NULL DEFAULT 1 CHECK(online IN (0,1)),
    power TEXT NOT NULL DEFAULT 'stopped' CHECK(power IN ('stopped','running')),
    inventory TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE lab_leases(
    generation INTEGER PRIMARY KEY AUTOINCREMENT,
    slot INTEGER NOT NULL REFERENCES lab_device,
    incident TEXT UNIQUE NOT NULL REFERENCES incidents,
    expires TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('PREPARING','ACTIVE','OFFLINE','RECOVERY_REQUIRED','RELEASED')),
    previous TEXT,
    seed TEXT,
    checkpoint TEXT,
    released TEXT,
    CHECK((state='RELEASED')=(released IS NOT NULL))
);
CREATE UNIQUE INDEX lab_exclusive ON lab_leases(slot) WHERE released IS NULL;
CREATE TABLE lab_actions(
    id INTEGER PRIMARY KEY,
    generation INTEGER NOT NULL REFERENCES lab_leases,
    at TEXT NOT NULL,
    operation TEXT NOT NULL,
    result TEXT NOT NULL,
    task TEXT UNIQUE
);
CREATE TRIGGER lab_action_locked BEFORE UPDATE ON lab_actions BEGIN SELECT RAISE(ABORT,'Keep lab actions'); END;
CREATE TRIGGER lab_action_retained BEFORE DELETE ON lab_actions BEGIN SELECT RAISE(ABORT,'Keep lab actions'); END;
CREATE TRIGGER lab_lease_retained BEFORE DELETE ON lab_leases BEGIN SELECT RAISE(ABORT,'Keep lab leases'); END;
CREATE TRIGGER lab_fence BEFORE UPDATE ON lab_leases
  WHEN NEW.generation!=OLD.generation OR NEW.incident!=OLD.incident OR NEW.slot!=OLD.slot
       OR NEW.expires!=OLD.expires OR OLD.released IS NOT NULL
  BEGIN SELECT RAISE(ABORT,'Invalid lab lease'); END;
PRAGMA user_version=11;
