-- A revision guards against losing changes from another tab.
CREATE TABLE inventories(
 uid INTEGER PRIMARY KEY REFERENCES users,
 revision INTEGER NOT NULL,
 items TEXT NOT NULL
);
CREATE TABLE campaigns(
 uid INTEGER PRIMARY KEY REFERENCES users,
 enabled INTEGER NOT NULL DEFAULT 1,
 revision INTEGER NOT NULL DEFAULT 0,
 active TEXT,
 history TEXT NOT NULL DEFAULT '[]'
);
PRAGMA user_version=7;
