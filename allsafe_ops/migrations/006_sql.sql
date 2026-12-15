-- The shared pathway uses 2001–2057. Interview practice has no prerequisites.
CREATE TABLE sql_practice(
 uid INTEGER NOT NULL REFERENCES users,
 item TEXT NOT NULL,
 value TEXT NOT NULL,
 updated TEXT NOT NULL,
 PRIMARY KEY(uid,item)
);
PRAGMA user_version=6;
