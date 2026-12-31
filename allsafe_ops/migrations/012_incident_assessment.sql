-- Each new ticket keeps its rubric. Existing tickets keep restoration-only checks.
CREATE TABLE incident_rubrics(
    incident TEXT PRIMARY KEY NOT NULL REFERENCES incidents,
    policy TEXT NOT NULL
);
CREATE TABLE incident_observations(
    incident TEXT NOT NULL REFERENCES incident_rubrics,
    revision INTEGER NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('probe','change','restart','hypothesis','hint')),
    target TEXT NOT NULL,
    facts TEXT NOT NULL,
    PRIMARY KEY(incident,revision),
    FOREIGN KEY(incident,revision) REFERENCES incident_events
);
CREATE TABLE incident_scores(
    incident TEXT NOT NULL REFERENCES incident_rubrics,
    revision INTEGER NOT NULL,
    skill TEXT NOT NULL,
    card TEXT NOT NULL,
    PRIMARY KEY(incident,revision),
    FOREIGN KEY(incident,revision) REFERENCES incident_verdicts
);
-- A retry, a cancelled case or a pending recovery must not disclose a diagnosis.
CREATE VIEW reviewed_practice AS
    SELECT i.uid,i.id,i.number,i.closed,i.hints,s.skill,
           json_extract(s.card,'$.score') AS score,
           json_extract(s.card,'$.independent') AS independent
    FROM incidents i JOIN incident_scores s ON s.incident=i.id
    WHERE i.closed IS NOT NULL AND i.review IS NOT NULL
      AND s.revision=(SELECT MAX(revision) FROM incident_reports WHERE incident=i.id);

CREATE TRIGGER rubric_no_edit BEFORE UPDATE ON incident_rubrics BEGIN SELECT RAISE(ABORT,'Keep rubric'); END;
CREATE TRIGGER rubric_no_delete BEFORE DELETE ON incident_rubrics BEGIN SELECT RAISE(ABORT,'Keep rubric'); END;
CREATE TRIGGER observation_no_edit BEFORE UPDATE ON incident_observations BEGIN SELECT RAISE(ABORT,'Keep observation'); END;
CREATE TRIGGER observation_no_delete BEFORE DELETE ON incident_observations BEGIN SELECT RAISE(ABORT,'Keep observation'); END;
CREATE TRIGGER score_no_edit BEFORE UPDATE ON incident_scores BEGIN SELECT RAISE(ABORT,'Keep score'); END;
CREATE TRIGGER score_no_delete BEFORE DELETE ON incident_scores BEGIN SELECT RAISE(ABORT,'Keep score'); END;
PRAGMA user_version=12;
