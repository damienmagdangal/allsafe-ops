-- Keep all previous progress in place. Only new assessment events enter this ledger.
CREATE TABLE assessment_policy(
    version TEXT PRIMARY KEY NOT NULL,
    definition TEXT NOT NULL
);
CREATE TABLE assessment_sessions(
    id INTEGER PRIMARY KEY,
    uid INTEGER NOT NULL REFERENCES users,
    source TEXT NOT NULL CHECK(source IN ('lesson','guest')),
    source_id INTEGER NOT NULL,
    reference TEXT NOT NULL,
    source_version TEXT NOT NULL,
    assessor TEXT NOT NULL CHECK(assessor IN ('course','browser','worker','simulation')),
    environment TEXT NOT NULL,
    policy TEXT NOT NULL REFERENCES assessment_policy(version),
    at TEXT NOT NULL,
    hints INTEGER NOT NULL CHECK(hints>=0),
    score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
    CHECK((source='lesson' AND assessor IN ('course','browser'))
       OR (source='guest' AND assessor IN ('worker','simulation'))),
    UNIQUE(uid,source,source_id),
    UNIQUE(uid,id)
);
CREATE TABLE skill_evidence(
    uid INTEGER NOT NULL,
    session INTEGER NOT NULL,
    skill TEXT NOT NULL,
    version TEXT NOT NULL,
    outcome TEXT NOT NULL CHECK(outcome IN ('passed','failed','unverified')),
    level INTEGER NOT NULL CHECK(level BETWEEN 0 AND 5),
    checks_passed INTEGER NOT NULL CHECK(checks_passed BETWEEN 0 AND checks_total),
    checks_total INTEGER NOT NULL CHECK(checks_total>0),
    CHECK((outcome='passed')=(level>0)),
    PRIMARY KEY(session,skill),
    FOREIGN KEY(uid,session) REFERENCES assessment_sessions(uid,id)
);
CREATE INDEX skill_history ON skill_evidence(uid,skill,session DESC);
-- The two graders have different owner paths and different evidence ceilings.
CREATE TRIGGER session_owner BEFORE INSERT ON assessment_sessions BEGIN
    SELECT RAISE(ABORT,'Invalid assessment source') WHERE
      (NEW.source='lesson' AND NOT EXISTS (
        SELECT 1 FROM network_attempts WHERE id=NEW.source_id AND uid=NEW.uid))
      OR (NEW.source='guest' AND NOT EXISTS (
        SELECT 1 FROM attempts a JOIN runs r ON a.run=r.id
        WHERE a.id=NEW.source_id AND r.uid=NEW.uid AND r.scenario=NEW.reference));
END;
CREATE TRIGGER evidence_ceiling BEFORE INSERT ON skill_evidence BEGIN
    SELECT RAISE(ABORT,'Unsupported evidence') WHERE NOT EXISTS (
        SELECT 1 FROM assessment_sessions s WHERE s.id=NEW.session AND s.uid=NEW.uid AND (
            (s.assessor IN ('browser','simulation') AND NEW.outcome='unverified')
            OR (s.assessor='course' AND NEW.level<=1 AND (NEW.level=0 OR s.score>=80))
            OR (s.assessor='worker' AND (NEW.level=0 OR
                (NEW.level=2 AND s.score=100 AND NEW.checks_passed=NEW.checks_total)))
        )
    );
END;
CREATE TRIGGER policy_no_edit BEFORE UPDATE ON assessment_policy BEGIN SELECT RAISE(ABORT,'Policy versions are immutable'); END;
CREATE TRIGGER policy_no_delete BEFORE DELETE ON assessment_policy BEGIN SELECT RAISE(ABORT,'Policy versions are immutable'); END;
CREATE TRIGGER assessment_no_edit BEFORE UPDATE ON assessment_sessions BEGIN SELECT RAISE(ABORT,'Assessment sessions are immutable'); END;
CREATE TRIGGER assessment_no_delete BEFORE DELETE ON assessment_sessions BEGIN SELECT RAISE(ABORT,'Assessment sessions are immutable'); END;
CREATE TRIGGER evidence_no_edit BEFORE UPDATE ON skill_evidence BEGIN SELECT RAISE(ABORT,'Evidence is append-only'); END;
CREATE TRIGGER evidence_no_delete BEFORE DELETE ON skill_evidence BEGIN SELECT RAISE(ABORT,'Evidence is append-only'); END;
PRAGMA user_version=8;
