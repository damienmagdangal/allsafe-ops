-- Private workbooks. No triggers or writes to the competency ledger.
CREATE TABLE portfolio_work(
    uid INTEGER NOT NULL REFERENCES users,
    project TEXT NOT NULL,
    version INTEGER NOT NULL,
    revision INTEGER NOT NULL CHECK(revision>0),
    updated TEXT NOT NULL,
    workbook TEXT NOT NULL,
    policy TEXT NOT NULL REFERENCES assessment_policy(version),
    completed TEXT,
    PRIMARY KEY(uid,project,version)
);
PRAGMA user_version=14;
