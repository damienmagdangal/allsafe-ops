// A third field supplies the exact accepted responses for short technical questions.
export const groups = [
  "SQL",
  "Fundamentals",
  "PostgreSQL",
  "MySQL",
  "Oracle",
  "Linux",
  "Application support",
  "Behavioral",
  "Escalation",
];
const data = `How do WHERE and HAVING differ?|WHERE filters individual rows. HAVING filters completed groups.
How do INNER and LEFT JOIN differ?|INNER returns matches. LEFT adds missing left records with NULL on the right.
Compare COUNT(*) and COUNT(email).|The first counts rows. The second counts known emails.
How do you identify duplicate payment references?|Group by reference. Use HAVING count(*) > 1. Reconcile amounts and statuses before acting.
Which predicate detects an unknown amount?|Use amount IS NULL.|is null;amount is null
Which clause sorts the result?|ORDER BY specifies the sequence.|order by
Which direction shows recent rows first?|Use DESC on the timestamp and a unique tie breaker.|desc
Why avoid SELECT * in a support export?|Select only approved fields. This reduces disclosure and protects the output contract.
What does UNION remove that UNION ALL keeps?|UNION removes duplicate rows.|duplicates;duplicate rows
How do you match names beginning with Ad?|Use LIKE 'Ad%'. The percent sign matches any suffix.
Which aggregate finds the oldest timestamp?|MIN selects the earliest known value.|min;min()
What does a scalar subquery return?|One column and at most one row. Zero rows produce NULL.
Why use a CTE?|Name intermediate work so others can verify each step.
Which function picks the first known value?|COALESCE evaluates arguments in order.|coalesce;coalesce()
How would you find customers without campaigns?|LEFT JOIN on advertiser ID. Filter missing campaign IDs with IS NULL.
Which binds first, AND or OR?|AND binds first. Add parentheses for clarity.|and
What is the result of NULL = NULL?|The comparison is unknown. Use IS NULL to test missing data.|unknown;null
Why use a half-open date range?|It includes fractional seconds without including the next midnight.
What does DISTINCT apply to?|It compares all projected column values together.
Which clause partitions a window by advertiser?|PARTITION BY starts a separate window per advertiser.|partition by
How do you avoid inflated revenue across two child tables?|Aggregate each child to campaign grain before joining.
Which expression labels successes and failures conditionally?|CASE evaluates conditions in order.|case;case when
How would you calculate an HTTP error rate?|Average a decimal flag for status_code >= 400. Keep all calls in the denominator.
What happens if a filter on the right table rejects NULL after a LEFT JOIN?|Unmatched rows disappear. Put the right-side filter in ON to retain them.
Which SQL keyword limits rows in MySQL?|LIMIT caps the returned rows.|limit
How do you return the most recent event per job?|Rank by time and ID descending within each job. Filter rank one in an outer query.
What does a correlated subquery reference?|It reads a value from its outer query.
How do you compare two report snapshots for missing IDs?|Use EXCEPT in PostgreSQL or a left anti-join. Check both directions.
Why bind parameters?|Binding keeps values separate from SQL syntax and preserves types.
What does SUM return over zero rows in PostgreSQL?|SUM returns NULL. Apply COALESCE if the rule requires zero.|null

What is a database?|An organized set of data with rules for storing and retrieving facts.
How does a table differ from a database?|A table describes one subject. A database can contain many related tables.
Which product category manages relational tables?|An RDBMS manages relations and integrity rules.|rdbms
What identifies a row uniquely and cannot be NULL?|A primary key enforces both rules.|primary key;pk
What references another table’s unique key?|A foreign key protects the relationship.|foreign key;fk
Describe a one-to-many relationship.|One advertiser owns several campaigns. Each campaign has one owner.
How would you store many-to-many membership?|Create a junction table with both foreign keys and a unique pair.
What does normalization reduce?|It reduces repeated facts and inconsistent updates.
Which type stores exact currency fractions?|Use NUMERIC or DECIMAL with a defined scale.|numeric;decimal
What does NULL represent?|Missing or unknown data. Zero is a known value.
Which constraint requires a positive amount?|A CHECK constraint can require amount > 0. Also require NOT NULL.|check;check constraint
What is a transaction?|A unit of work whose changes commit together or roll back.
Expand ACID.|Atomicity, consistency, isolation and durability protect transactions.
Which command discards uncommitted changes?|ROLLBACK cancels the transaction.|rollback
What is a deadlock?|Transactions form a cycle of waits. The database aborts a victim.
Why can an index slow writes?|Each write can require extra index maintenance and storage.
What is a schema in PostgreSQL?|A namespace for tables and other objects in one database.
What is a database instance?|It is the running database processes and memory that serve clients.
Which workload focuses on short operational transactions?|OLTP handles frequent small changes.|oltp
Why test restores?|A readable backup alone cannot prove the application can recover on time.

What is the usual PostgreSQL port?|The default port is 5432. Verify local configuration.|5432
Which client runs PostgreSQL SQL interactively?|psql is the command-line client.|psql
Which utility tests whether the server accepts connections?|pg_isready checks server response.|pg_isready
Which view lists PostgreSQL session activity?|pg_stat_activity shows sessions and waits.|pg_stat_activity
Where can you review cumulative database statistics?|pg_stat_database aggregates counters by database.|pg_stat_database
Which view exposes held and requested locks?|pg_locks lists lock requests.|pg_locks
How would you identify a blocker?|Inspect wait_event_type and pg_blocking_pids(pid) with authorized visibility. Record the owner.
Which file controls host-based authentication?|pg_hba.conf uses the first matching rule.|pg_hba.conf
What does SQLSTATE 42501 indicate?|The role lacks the required privilege.|insufficient privilege;permission denied;insufficient_privilege
How do EXPLAIN and EXPLAIN ANALYZE differ?|ANALYZE executes the statement. Plain EXPLAIN estimates a plan.
What does VACUUM do?|It makes dead tuple space reusable. Ordinary VACUUM usually keeps disk space in the relation.
What does ANALYZE refresh?|It samples data to refresh planner statistics.|statistics;planner statistics
What enables point-in-time recovery with a base backup?|A continuous sequence of archived write-ahead logs allows replay to the target.|wal;archived wal
What might idle in transaction mean?|A client left a transaction open. Check its age and lock impact before escalation.
How do you verify a service on Ubuntu?|Check the cluster unit and pg_isready. Test an approved psql connection and SELECT 1.

What is the usual MySQL port?|The classic protocol uses 3306 by default.|3306
Which command-line client opens MySQL?|The mysql client opens a session.|mysql
Which administrative utility offers ping?|mysqladmin ping checks reachability. Access denied can still mean a live server.|mysqladmin
Which statement lists session threads?|SHOW PROCESSLIST displays visible sessions.|show processlist;show full processlist
Which variable controls the connection ceiling?|max_connections caps ordinary concurrent sessions.|max_connections
Which status counter shows open client connections?|Threads_connected reports connected clients.|threads_connected
Which error number means too many connections?|1040 reports connection exhaustion.|1040
How would you investigate error 1040?|Compare connection counts, sources, sleeping threads and timeouts. Escalate before raising any limit.
What is InnoDB?|A transactional storage engine with row locking, crash recovery and foreign keys.
Which schema contains MySQL instrumentation?|Performance Schema exposes events and waits.|performance_schema;performance schema
What does SHOW GLOBAL STATUS provide?|It shows server counters. Compare samples and account for uptime.
Why check the host part of a MySQL account?|The account includes both user and connecting host. Confirm the approved source.
Which log supports MySQL replication and point-in-time recovery?|The binary log records changes.|binary log;binlog
Which clause caps result rows in MySQL 8?|LIMIT bounds output after ordering.|limit
How would you find the MySQL error log?|Check the log_error variable and service journal. The destination depends on configuration.

What is the common Oracle listener port?|The usual TCP listener uses 1521. Verify the endpoint.|1521
What does an Oracle listener do?|It receives connection requests and directs clients to registered services.
What does SID identify?|A system identifier names an Oracle instance on a host.|instance;an instance;oracle instance
How does a service name differ from a SID?|A service is a logical connection target. Several instances may support it.
Which ORA code indicates an unknown requested service?|ORA-12514 means the listener does not know that service.|ora-12514;12514
What does ORA-12541 suggest?|No listener is available at the supplied endpoint. Verify the address first.|no listener
Which client runs Oracle SQL interactively?|SQL*Plus is a command-line client.|sql*plus;sqlplus
Which view lists current sessions?|V$SESSION reports session details.|v$session
Which view reports instance status?|V$INSTANCE contains instance state.|v$instance
Which view shows database open mode?|V$DATABASE includes OPEN_MODE.|v$database
Which view contains shared SQL statistics?|V$SQL contains cached cursor statistics.|v$sql
Where do you look for startup and serious database errors?|Review the Oracle alert log for the relevant instance.|alert log;oracle alert log
How do CDB and PDB relate?|A container database hosts pluggable databases. Verify the target service and container.
How does Oracle handle an empty character string?|Oracle currently treats a zero-length character value as NULL.|null
Can a junior analyst assume access to V$ views?|No. Request approved read access or ask a DBA for sanitized evidence.|no

Which tool checks a systemd service?|systemctl status shows state and recent errors.|systemctl;systemctl status
Which command filters the journal by unit?|journalctl -u selects the unit.|journalctl -u
How do you find recent ERROR events?|Use a bounded journal time range or tail the log and grep for ERROR. Preserve timestamps.
Which command shows filesystem capacity in readable units?|df -h shows space per mount.|df -h
Which command checks inode use?|df -i shows inode exhaustion.|df -i
How do you compare directory sizes?|Run du -sh on approved paths. Account for mount boundaries and permissions.
Which command reports available memory?|free -h separates available memory from free memory.|free;free -h
What does a high Linux load average prove?|Runnable or uninterruptible work accumulated. Check CPU and I/O separately.
Which command lists listening TCP sockets numerically?|ss -lnt shows local listeners.|ss -lnt;ss -ntl
How do you verify name resolution?|Compare getent hosts and dig from the affected environment. Check resolver and search domain.
Which command displays the IPv4 routing table?|ip route shows the default and connected routes.|ip route;ip route show
How do you distinguish refused and timed out connections?|Refusal reports rejection. Timeout means a deadline expired. Compare the endpoint, path and listener.
What does EIO indicate?|An input/output operation failed. Correlate the timestamp with kernel storage messages.
What does EROFS mean?|The filesystem is read-only. Investigate why before requesting changes.|read-only filesystem;read-only file system
How did you investigate a storage failure?|In my Proxmox lab I correlated application EIO and EROFS with kernel logs. I checked the SATA path and separated evidence from suspicion.
Why might a process restart repeatedly?|Compare exit status, dependencies, resource limits and configuration with the last successful start.
Which Docker command reads container output?|docker logs reads captured output.|docker logs
Which kubectl flag reads the previous container’s logs?|Use kubectl logs --previous for the last terminated instance.|--previous;-p
How do you verify a scheduled job ran?|Compare the timer or cron record with exit status, output and the newest database row.
What evidence should precede a restart?|Record impact, service status, logs, change history and authorization. Preserve evidence before changing state.

What is JDBC?|Java Database Connectivity provides a Java API for accessing databases.
What is a connection pool?|It lends reusable database sessions to requests. Borrowers must return connections promptly.
Which status means internal server error?|HTTP 500 reports an internal failure.|500;http 500
Which status means bad gateway?|HTTP 502 indicates an invalid upstream response.|502;http 502
Which status means unavailable?|HTTP 503 reports service unavailability.|503;http 503
Which status means gateway timeout?|HTTP 504 means an upstream deadline expired.|504;http 504
What would you check if the database runs but Java cannot connect?|Check DNS, route, port, TLS, JDBC target, credentials, pool limits and correlated server logs.
How do you investigate a slow application?|Measure user impact. Compare API latency, dependency timing, resource use, SQL waits and deployment timing.
How do you investigate a failed scheduled job?|Find the last good run. Check scheduler state, worker logs, input freshness and permissions. Avoid duplicate replay.
What can cause stale data on a healthy page?|A stopped worker, stale cache or replica delay can leave old results. Compare timestamps across boundaries.
Which exception suggests failed host lookup?|UnknownHostException indicates name resolution failure.|unknownhostexception;java.net.unknownhostexception
What evidence supports pool exhaustion?|Compare active, idle, pending borrowers, acquire time and database waits. One timeout alone is insufficient.
What does OutOfMemoryError suggest?|The JVM could not satisfy an allocation. Check memory limits and evidence of restarts.
What should accompany an API escalation?|Include UTC timestamps, sanitized request IDs, status, affected operation, latency and the last known good result.
How do you verify recovery after an application change?|Repeat a safe customer journey. Confirm error rate, latency and data freshness across a monitoring window.

Tell me about yourself.|I have more than four years of software development experience and a background in data quality. I completed Linux Fundamentals and hold cybersecurity certifications. I practice troubleshooting in my Proxmox lab. I want to apply these skills in application support.
Why transition into application support?|I like tracing symptoms across code, data and Linux. Support lets me use development experience while improving incident communication.
Why are you interested in CSlash?|The role combines Linux monitoring, SQL and advertising data. My development and data quality experience fits that work. I want to learn your escalation process.
Describe a technical problem you investigated.|Situation · My Proxmox lab reported EIO and EROFS. Task · Identify why writes failed. Action · I reviewed kernel messages and investigated the SATA SSD. Result · I connected application failures to storage symptoms. I would describe only the recovery I verified.
How do you learn an unfamiliar database?|I start with the team runbook and vendor documentation. I reproduce a small case in a disposable lab before suggesting action.
How do you prioritize incidents?|I compare affected customers, data integrity risk and urgency. I identify a current owner and communicate the next update.
How would you handle rotating shifts?|I would confirm the roster, plan rest and reserve time for structured handovers. I would flag conflicts early.
How would you hand over an unresolved issue?|I would describe impact, timeline, evidence, unknowns, actions, owner and next review time. I would confirm the incoming analyst accepts it.
How does data quality experience help support?|I compare source counts and business keys before trusting a dashboard. I separate missing records from duplicate or delayed ones.
How would you handle a mistake?|I would stop further impact, notify the owner, preserve evidence and document the correction. I would add a check to reduce recurrence.

A customer asks you to delete a duplicate payment. Delete or escalate?|Escalate. Preserve references and verify settlement with the authorized finance owner.|escalate
A database volume has 1% free and writes fail. Wait or escalate?|Escalate immediately with the mount, rate of growth and impact. Do not remove files.|escalate
A listener rejects a new service after deployment. What do you send?|Share the redacted descriptor, timestamp, ORA code and registered services. Ask the DBA to verify registration.
A colleague requests the production password in chat. Share or refuse?|Refuse. Direct the request to the approved access process.|refuse
One report is stale. Should you replay the billing job without authorization?|No. Check idempotency, scope and approval before any replay.|no
A release coincides with rising latency. Is causation confirmed?|No. Compare changed paths and controls. Ask Engineering to assess rollback.|no
An idle transaction blocks customer writes. Terminate or escalate?|Escalate with blocker, wait duration and impact. The DBA decides how to release it.|escalate
What if a customer demands an exact recovery time?|Give confirmed impact and the next update time. Avoid an unsupported recovery promise.
Your shift ends during a major incident. What happens next?|Confirm the new owner, timeline, active mitigation, open decisions and escalation channel before leaving.
A restore test fails before planned maintenance. Proceed or pause?|Pause. Notify the change manager and DBA. Require verified recovery before proceeding.|pause`;
export const bank = data.split("\n\n").map((g, i) =>
  g.split("\n").map((row, j) => {
    const [prompt, model, key] = row.split("|");
    return { group: groups[i], id: i + "." + j, prompt, model, key };
  }),
);
export const accept = (key, text) =>
  key
    .split(";")
    .includes(text.trim().toLowerCase().replace(/\s+/g, " ").replace(/;$/, ""));
