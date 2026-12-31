-- Mock tickets never use operational guest slots or enter the notification outbox.
CREATE TABLE incidents(
    id TEXT PRIMARY KEY,
    uid INTEGER NOT NULL REFERENCES users,
    request_key TEXT NOT NULL,
    request_body TEXT NOT NULL,
    day TEXT NOT NULL,
    created TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    minutes INTEGER,
    number TEXT UNIQUE,
    ticket TEXT,
    state TEXT NOT NULL DEFAULT 'REQUESTED',
    revision INTEGER NOT NULL DEFAULT 0,
    hints INTEGER NOT NULL DEFAULT 0 CHECK(hints BETWEEN 0 AND 5),
    elapsed INTEGER NOT NULL DEFAULT 0 CHECK(elapsed>=0),
    since TEXT,
    report TEXT NOT NULL DEFAULT '{}',
    outcome TEXT,
    review TEXT,
    closed TEXT,
    UNIQUE(uid,request_key),
    CHECK((state='ARCHIVED')=(closed IS NOT NULL)),
    CHECK((state='IN_PROGRESS')=(since IS NOT NULL))
);
CREATE UNIQUE INDEX mock_open ON incidents(uid) WHERE closed IS NULL;
CREATE INDEX mock_queue ON incidents(uid,created DESC,id DESC);
CREATE TABLE incident_private(
    incident TEXT PRIMARY KEY REFERENCES incidents,
    fixture TEXT NOT NULL
);
CREATE TABLE incident_events(
    incident TEXT NOT NULL REFERENCES incidents,
    revision INTEGER NOT NULL,
    at TEXT NOT NULL,
    elapsed INTEGER NOT NULL,
    state TEXT NOT NULL,
    event TEXT NOT NULL,
    PRIMARY KEY(incident,revision)
);
CREATE TABLE incident_reports(
    incident TEXT NOT NULL REFERENCES incidents,
    revision INTEGER NOT NULL,
    submitted TEXT NOT NULL,
    report TEXT NOT NULL,
    hints INTEGER NOT NULL,
    elapsed INTEGER NOT NULL,
    PRIMARY KEY(incident,revision)
);
CREATE TABLE incident_verdicts(
    incident TEXT NOT NULL,
    revision INTEGER NOT NULL,
    at TEXT NOT NULL,
    result TEXT NOT NULL,
    PRIMARY KEY(incident,revision),
    FOREIGN KEY(incident,revision) REFERENCES incident_reports
);
CREATE TRIGGER retain_incident_event BEFORE UPDATE ON incident_events BEGIN SELECT RAISE(ABORT,'Keep event history'); END;
CREATE TRIGGER retain_incident_report BEFORE UPDATE ON incident_reports BEGIN SELECT RAISE(ABORT,'Keep submitted reports'); END;
CREATE TRIGGER retain_incident_verdict BEFORE UPDATE ON incident_verdicts BEGIN SELECT RAISE(ABORT,'Keep assessment history'); END;
CREATE TRIGGER retain_archived BEFORE UPDATE ON incidents WHEN OLD.closed IS NOT NULL BEGIN SELECT RAISE(ABORT,'Archived incident'); END;
PRAGMA user_version=10;
