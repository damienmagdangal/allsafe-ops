-- Topic 1 is open to everyone. A pass creates the next topic's row.
CREATE TABLE network_progress(
    uid INTEGER NOT NULL REFERENCES users,
    topic INTEGER NOT NULL CHECK(topic > 0),
    answers TEXT NOT NULL DEFAULT '{}',
    checks TEXT NOT NULL DEFAULT '[]',
    score INTEGER NOT NULL DEFAULT 0 CHECK(score BETWEEN 0 AND 100),
    passed INTEGER NOT NULL DEFAULT 0 CHECK(passed IN (0,1)),
    PRIMARY KEY(uid,topic)
);
PRAGMA user_version=3;
