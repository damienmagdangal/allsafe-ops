-- Keep 1–57 for Network. Linux uses 1001–1057 in the same account tables.
ALTER TABLE pathway ADD COLUMN method TEXT;
ALTER TABLE pathway ADD COLUMN assessment_seconds INTEGER NOT NULL DEFAULT 0;
ALTER TABLE pathway ADD COLUMN draft TEXT REFERENCES articles(id) ON DELETE SET NULL;
CREATE TABLE linux_labs(
    uid INTEGER NOT NULL REFERENCES users,
    unit INTEGER NOT NULL,
    state TEXT NOT NULL,
    PRIMARY KEY(uid,unit)
);
PRAGMA user_version=5;
