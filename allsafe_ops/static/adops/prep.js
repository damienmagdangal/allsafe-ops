export const title =
  "CSlash — Junior Application Support Engineer Interview Preparation";
export const sessions = [
  "Database Fundamentals",
  "Essential SQL Queries",
  "JOINs, Aggregations and Data Investigation",
  "Database Monitoring and Troubleshooting",
  "Linux and Application Support",
  "Practical Incident Simulation",
  "Mock Technical Interview",
];
export const minutes = [35, 60, 65, 60, 50, 40, 50];
export const lessons = [
  `A database stores related facts. A database management system (DBMS) controls storage, access and recovery. A relational DBMS organizes data in tables. Each table describes one subject. Each row represents a record. Each column has a type such as integer, text, decimal or timestamp.
Inspect campaigns below. The primary key id identifies one campaign. Its advertiser_id foreign key references advertisers.id. One customer can own many campaigns or none. Advertiser 18 exists. Advertiser 99 does not. A foreign key rejects a missing parent. NOT NULL requires a value. UNIQUE prevents repeated known keys. CHECK enforces a rule such as daily_budget > 0. NULL means unknown or absent.
A schema groups tables. An instance includes running processes and memory. PostgreSQL databases contain schemas. MySQL uses schema as a synonym for database. An Oracle schema belongs to a user. A service can route clients to a pluggable database.
Online transaction processing (OLTP) handles short writes such as a click. Online analytical processing (OLAP) summarizes many events. A transaction groups changes. PostgreSQL BEGIN starts one. COMMIT saves its work. ROLLBACK discards uncommitted changes. Check business references before retrying payments.`,
  `SELECT chooses columns. FROM names a source. WHERE retains rows where a condition is true. AS names a result column. Try SELECT id, name AS campaign FROM campaigns WHERE status='active' ORDER BY id LIMIT 5.
AND requires both conditions. OR accepts either. NOT reverses a known condition. AND binds before OR. Use parentheses around alternatives. IN (1,2) accepts listed values. LIKE 'Launch 1%' matches a prefix. An underscore matches one character.
DISTINCT removes repeated result rows. ORDER BY spent_today DESC, id lists larger amounts first and breaks ties. PostgreSQL accepts LIMIT 10 and FETCH FIRST 10 ROWS ONLY. MySQL uses LIMIT. Oracle 12c and later support FETCH FIRST.
BETWEEN includes both boundaries. For one UTC day use created_at >= '2026-05-19' AND created_at < '2026-05-20'. IS NULL finds missing data. IS NOT NULL keeps known values. Equality with NULL never returns true.
Solve exercises 1–10. Inspect each table before writing the filter. Review one unexpected row before changing a condition.`,
  `An INNER JOIN returns matching pairs. LEFT JOIN keeps every left row. RIGHT JOIN reverses that choice. FULL OUTER JOIN retains unmatched rows from either side. PostgreSQL and Oracle support it. MySQL needs a union with the missing rows. Repeated keys multiply rows. Aggregate payments before joining individual clicks.
COUNT(*) counts rows. COUNT(email) skips NULL. SUM adds known amounts. AVG divides by the count of known amounts. MIN and MAX find bounds. GROUP BY makes one result per key. WHERE filters inputs. HAVING filters groups. Try SELECT reference,count(*) AS copies FROM transactions GROUP BY reference HAVING count(*)>1.
CASE WHEN status_code>=400 THEN 1 ELSE 0 END assigns a failure flag. Its average gives a fraction. COALESCE(amount,0) replaces NULL for display. Use it only when zero has the correct meaning.
A subquery supplies another result. NOT EXISTS checks for absent matches. A common table expression (CTE) names an intermediate result. Try WITH bad AS (SELECT * FROM transactions WHERE status='failed') SELECT count(*) FROM bad.
Compare JOIN results below. Find an unmatched customer. Solve exercises 11–20 and explain why a missing report differs from zero spend.`,
  `Confirm scope, time and service. Compare successful and failed requests. Check DNS, port, listener, login, database name and permissions in order. A running process alone cannot prove a query works.
A refusal means a connection was rejected. A timeout means a deadline expired. Bad credentials can reach a service and still fail authentication. Compare active and idle sessions with the connection ceiling. An application pool can run out of slots before the server does.
Compare query duration, CPU and disk use with a baseline. An index can reduce reads for selective searches. EXPLAIN estimates a plan. EXPLAIN ANALYZE executes the statement. Use plain EXPLAIN for initial review. Commit can release a lock. A cycle of waits causes deadlock. The engine aborts a victim.
Try each database terminal. Record service, UTC time and redacted error. Escalate sustained saturation, blocked writes and restore needs. Never terminate sessions, change grants or remove database files without approval.`,
  `On Ubuntu, systemctl status shows unit state. journalctl -u selects a unit. --since narrows time. tail -n shows recent lines. grep -n includes line numbers. less pages through a file. Correlate request IDs.
ps lists processes. top shows load. free -h shows available memory. df -h reports filesystem use. du -sh estimates directory size. ss -lnt lists TCP listeners. ip route shows paths. dig resolves names. curl -i includes HTTP headers. Use approved health endpoints.
In jdbc:postgresql://db.test:5432/adops, JDBC connects Java to PostgreSQL. Verify host, port, database and TLS identity. UnknownHostException points to DNS. SQLException is a general database exception. SQLTimeoutException records an expired deadline. A HikariPool timeout means borrowing a connection took too long.
HTTP 500 reports an internal error. A proxy uses 502 for a bad upstream response and 504 for a late response. HTTP 503 means unavailable. Test a read-only REST endpoint. Compare latency and request IDs with a working endpoint. Review docker logs or kubectl logs. OutOfMemoryError needs memory and restart evidence.
Try the Linux terminal. HTTP 500 is a symptom. A matching permission denial confirms a failed operation. The reason for a permission change still needs investigation.`,
  `INC-CS-001 · Advertising Dashboard Displays Outdated Campaign Data
At 12:00 UTC a customer reports three hours of stale statistics. Pages load. Some API calls return HTTP 500. The database process is running. Protect billing accuracy.
Confirm scope and last good timestamp. Trace the request path. Test availability, system resources and the database connection. Review application and database logs. Query job_runs and reports. Compare last success with deployment time.
Submit a customer update, Engineering escalation and shift handover. Separate confirmed evidence from hypotheses. Include the next owner and update time. Keep account details private. Do not change permissions or rerun financial jobs.`,
];
export const quizzes =
  `Which campaigns column uniquely identifies a campaign?|id|A primary key identifies one row.|Look for PK.
Which column links campaigns to advertisers?|advertiser_id|The foreign key holds the customer ID.|Look for FK.
Can two campaigns belong to advertiser 1?|yes|One parent permits many children.|Inspect the relationship.
Would a new campaign for advertiser 99 pass the seed foreign key?|no|The required parent is missing.|Check the advertiser count.
Which holds several tables, a database or a row?|database|A database can contain several tables.|Choose the larger container.

Which clause filters input rows?|where|WHERE evaluates before grouping.|Filter first.
Which operator checks a missing email?|is null|NULL represents an unknown value.|Equality cannot detect NULL.
Which keyword removes duplicate result rows?|distinct|DISTINCT compares the selected values.|Place it after SELECT.
Which direction places the latest timestamp first?|desc|Descending order starts with larger values.|Choose ASC or DESC.
Does BETWEEN include its upper bound?|yes|Both bounds are inclusive.|Consider a value equal to the end.

Which join keeps every left row including missing matches?|left join;left outer join|A left join supplies NULL on a missing right side.|Preserve customers without orders.
Which clause filters groups after counting?|having|HAVING compares aggregates.|WHERE acts earlier.
Two ads and three payments share one campaign. How many pairs result from joining on that campaign?|6|Each ad matches all three payments.|Multiply both counts.
Which function supplies the first non-null argument?|coalesce|COALESCE can provide a display default.|Think about missing data.
How many rows does COUNT(email) count for five users with two missing emails?|3|COUNT of a column skips NULL.|Subtract unknown values.

Which PostgreSQL utility tests readiness without proving login?|pg_isready|It checks the server response.|Try the PostgreSQL terminal.
Which MySQL variable caps server connections?|max_connections|Compare it with Threads_connected.|Inspect the configured limit.
Which Oracle error means the listener does not know the requested service?|ora-12514;12514|The listener lacks the requested service.|Inspect the Oracle service list.
Which PostgreSQL view lists current sessions?|pg_stat_activity|The view combines state, timing and waits.|Look for activity.
Two transactions each need the other’s lock. What is this cycle called?|deadlock|The engine must break the cycle.|A simple wait has no cycle.

Which command displays a systemd unit journal?|journalctl|The -u option selects a unit.|Use the Linux terminal.
Which Java exception indicates host resolution failed?|unknownhostexception;java.net.unknownhostexception|Resolve the host from the affected runtime.|Look for a name lookup.
Which HTTP status means gateway timeout?|504|The proxy waited too long.|Compare 502 and 504.
Which Linux command reports filesystem space in human-readable units?|df -h|df reports filesystem capacity.|Use the human-readable flag.
Does a pool timeout alone prove PostgreSQL is down?|no|Slow queries can occupy every slot.|Separate observation from cause.

At what UTC hour did reporting last succeed? Use HH:MM.|09:00;09:00 utc|The last successful job ended at 09:00.|Filter completed runs.
Which SQLSTATE appears in the worker error?|42501|The server rejected a table operation.|Read the worker log.
Which table rejected the operation?|reports|The operation targets report storage.|Match the application and database logs.
Do the logs prove the deployment caused the failure?|no|Timing alone cannot prove causation.|Inspect the change first.
Which L1 action fits your authority, escalate or grant?|escalate|A DBA must review the required privilege.|Use least privilege.`
    .split("\n\n")
    .map((r) => r.split("\n").map((x) => x.split("|")));
export const solution =
  "At 09:15 the reporting worker received SQLSTATE 42501 on reports. The service remained reachable. Escalate the role and deployment diff to Engineering and the DBA. Request a controlled replay with duplicate checks. Verify fresh timestamps, totals and API recovery. Schedule the next customer update. Investigate the later pool pressure separately.";
