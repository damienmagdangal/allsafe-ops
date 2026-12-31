-- The original lesson and guest ledgers retain their ceilings and identifiers.
CREATE TABLE placements(
    id INTEGER PRIMARY KEY,
    public_id TEXT UNIQUE NOT NULL,
    uid INTEGER NOT NULL REFERENCES users,
    module TEXT NOT NULL,
    skill TEXT NOT NULL,
    skill_version TEXT NOT NULL,
    version TEXT NOT NULL,
    policy TEXT NOT NULL REFERENCES assessment_policy(version),
    seed TEXT NOT NULL,
    family INTEGER NOT NULL CHECK(family IN (0,1)),
    started TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 0 CHECK(revision>=0),
    hints INTEGER NOT NULL DEFAULT 0 CHECK(hints BETWEEN 0 AND 2),
    draft TEXT NOT NULL DEFAULT '{}',
    state TEXT NOT NULL DEFAULT 'active' CHECK(state IN ('active','failed','passed','surrendered')),
    finished TEXT,
    result TEXT,
    level INTEGER NOT NULL DEFAULT 0,
    prior INTEGER,
    UNIQUE(uid, id),
    UNIQUE(uid,module,seed),
    FOREIGN KEY(uid, prior) REFERENCES placements(uid,id),
    CHECK((state='active' AND finished IS NULL AND result IS NULL)
       OR (state!='active' AND finished IS NOT NULL AND result IS NOT NULL)),
    CHECK((state!='passed' AND level=0) OR (state='passed' AND
       ((hints>0 AND level=2) OR (hints=0 AND level IN (3,4))))),
    CHECK((level=4)=(prior IS NOT NULL))
);
CREATE UNIQUE INDEX placement_open ON placements(uid,module) WHERE state='active';
CREATE INDEX placement_history ON placements(uid,skill,id DESC);
CREATE TRIGGER placement_start BEFORE INSERT ON placements WHEN NEW.state!='active' BEGIN
    SELECT RAISE(ABORT,'Start an active placement first');
END;
CREATE TRIGGER placement_guard BEFORE UPDATE ON placements BEGIN
    SELECT RAISE(ABORT,'Invalid placement update') WHERE OLD.state!='active'
      OR NEW.revision!=OLD.revision+1 OR NEW.hints<OLD.hints
      OR NEW.id!=OLD.id OR NEW.public_id!=OLD.public_id OR NEW.uid!=OLD.uid
      OR NEW.module!=OLD.module OR NEW.skill!=OLD.skill OR NEW.version!=OLD.version
      OR NEW.skill_version!=OLD.skill_version OR NEW.policy!=OLD.policy
      OR NEW.seed!=OLD.seed OR NEW.family!=OLD.family OR NEW.started!=OLD.started;
    SELECT RAISE(ABORT,'A distinct delayed pass is required') WHERE NEW.level=4 AND NOT EXISTS (
        SELECT 1 FROM placements p JOIN assessment_policy a ON a.version=NEW.policy
         WHERE p.uid=NEW.uid AND p.id=NEW.prior AND p.module=NEW.module
           AND p.skill=NEW.skill AND p.skill_version=NEW.skill_version AND p.version=NEW.version
           AND p.family!=NEW.family AND p.hints=0 AND p.level>=3
           AND NOT EXISTS (
               SELECT 1 FROM placements later
               WHERE later.uid=p.uid AND later.module=p.module AND later.id>p.id
                 AND later.skill_version=p.skill_version AND later.version=p.version
                 AND later.hints=0 AND later.state IN ('passed','failed')
           )
           AND unixepoch(NEW.started)-unixepoch(p.finished)>=86400*json_extract(a.definition,'$.retrieval_days')
           AND unixepoch(NEW.started)-unixepoch(p.finished)<86400*json_extract(a.definition,'$.freshness_days')
    );
END;
CREATE TRIGGER placement_no_delete BEFORE DELETE ON placements BEGIN
    SELECT RAISE(ABORT,'Keep assessment history');
END;
PRAGMA user_version=9;
