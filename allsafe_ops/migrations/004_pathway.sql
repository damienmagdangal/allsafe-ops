-- Keep the original network_progress table intact for read-only review.
CREATE TABLE pathway(
    uid INTEGER NOT NULL REFERENCES users,
    unit INTEGER NOT NULL,
    answers TEXT NOT NULL DEFAULT '{}',
    checks TEXT NOT NULL DEFAULT '[]',
    hints TEXT NOT NULL DEFAULT '[]',
    seconds INTEGER NOT NULL DEFAULT 0,
    ready INTEGER NOT NULL DEFAULT 0,
    completed TEXT,
    PRIMARY KEY(uid, unit)
);
-- Practice records have no provider guest, operational slot or daily quota.
CREATE TABLE network_tickets(
    uid INTEGER NOT NULL,
    unit INTEGER NOT NULL,
    status TEXT NOT NULL,
    notes TEXT NOT NULL,
    updated TEXT NOT NULL,
    PRIMARY KEY(uid, unit),
    FOREIGN KEY(uid, unit) REFERENCES pathway(uid, unit)
);
CREATE TABLE network_attempts(
    id INTEGER PRIMARY KEY,
    uid INTEGER NOT NULL,
    unit INTEGER NOT NULL,
    question INTEGER NOT NULL,
    answer TEXT NOT NULL,
    correct INTEGER NOT NULL,
    at TEXT NOT NULL,
    FOREIGN KEY(uid, unit) REFERENCES pathway(uid, unit)
);
CREATE INDEX network_history ON network_attempts(uid, unit, id);
PRAGMA user_version=4;
