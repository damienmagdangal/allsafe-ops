-- One local inference reservation per start key or private review. No free text.
CREATE TABLE incident_inference(
    id INTEGER PRIMARY KEY,
    uid INTEGER NOT NULL REFERENCES users,
    purpose TEXT NOT NULL CHECK(purpose IN ('scenario','review')),
    reference TEXT NOT NULL,
    request TEXT NOT NULL,
    day TEXT NOT NULL,
    started TEXT NOT NULL,
    provider TEXT NOT NULL CHECK(provider IN ('mock','ollama')),
    model TEXT NOT NULL,
    policy TEXT NOT NULL,
    decision TEXT NOT NULL CHECK(decision IN ('pending','accepted','invalid','unavailable','timeout','interrupted','stopped')),
    selection TEXT,
    latency_ms INTEGER,
    input_tokens INTEGER,
    output_tokens INTEGER,
    CHECK((decision='accepted')=(selection IS NOT NULL)),
    UNIQUE(uid,purpose,reference)
);
CREATE INDEX incident_inference_usage ON incident_inference(day,uid);
CREATE UNIQUE INDEX incident_inference_busy ON incident_inference(decision) WHERE decision='pending';
CREATE TRIGGER keep_inference BEFORE UPDATE ON incident_inference
WHEN OLD.decision!='pending' OR NEW.decision='pending' OR NEW.id!=OLD.id OR NEW.uid!=OLD.uid
 OR NEW.purpose!=OLD.purpose OR NEW.reference!=OLD.reference OR NEW.request!=OLD.request
 OR NEW.started!=OLD.started OR NEW.provider!=OLD.provider OR NEW.model!=OLD.model
 OR NEW.policy!=OLD.policy OR NEW.day!=OLD.day
BEGIN SELECT RAISE(ABORT,'Keep inference record'); END;
CREATE TRIGGER retain_inference BEFORE DELETE ON incident_inference BEGIN SELECT RAISE(ABORT,'Keep inference record'); END;
PRAGMA user_version=13;
