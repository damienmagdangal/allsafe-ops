export const cases =
  `Campaign dashboard displays outdated data|Reporting|12:00 page 200 · watermark 09:00 · API 500 · worker SQLSTATE 42501|3 h stale|Compare the last successful run with the first rejected write.|Escalate table permission review to the DBA. Check the release diff and verify a controlled backfill.|job_runs
Duplicate advertising transactions|Payments|TX-23 appears twice · one success and one failure|9 duplicate keys|Group by reference. Check status and settlement separately.|Escalate reconciliation to Finance. Two attempts do not prove two charges.|transactions
Application cannot connect to PostgreSQL|Java API|JDBC db.test:5433 Connection refused · ss LISTEN :5432|0 successful connections|Compare JDBC port and listener configuration.|Escalate endpoint correction to Engineering. Verify an approved login on the expected service.|deployments
MySQL connection limit reached|Billing|ERROR 1040 (08004): Too many connections|150 of 150 sessions|Check Threads_connected and group sleeping sessions by application.|Escalate saturation to the DBA. Verify session recovery before increasing traffic.|database_metrics
Oracle listener connectivity failure|Invoices|ORA-12514 service ADOPS · registered service ADPDB|0 accepted logins|Compare the requested service with lsnrctl services.|Escalate the descriptor mismatch. Verify the correct PDB with the DBA.|invoices
Database authentication failure|Worker|FATAL: password authentication failed for user reporter · SQLSTATE 28P01|12 failed logins|Check role and secret rotation time. Never display credentials.|Escalate the account mismatch. Verify one authorized login after correction.|application_logs
Scheduled reporting job failed|Worker|last success 09:00 · report job failed at 09:15|11 failed runs|Compare job status and finished_at. Check worker grants.|Obtain replay approval. Verify the next run and reconcile report totals.|job_runs
API returns HTTP 500|Dashboard|GET /reports 500 · request r18 · SQLException 42501|HTTP 500 burst|Match request ID, SQLSTATE and role.|Escalate the rejected query. Confirm API recovery with fresh data.|api_requests
Database query exceeds timeout|Reports|SQLTimeoutException · elapsed 5200 ms · limit 5000 ms · sequential scan|5.2 s latency|Review estimated rows and filter selectivity. Compare plans.|Ask Engineering to review the query and DBA to check statistics. Verify p95 under threshold.|api_requests
Database storage reaches capacity|Storage|ERROR could not extend file · No space left on device|100% disk|Compare df -h and df -i. Identify the affected mount.|Escalate blocked writes immediately. Require verified free space and successful writes.|database_metrics
JDBC connection pool exhaustion|Java API|HikariPool connection timeout · 10 active · 0 idle · 23 pending|96 of 100 sessions|Compare pool hold time, slow statements and blocked sessions.|Escalate sustained saturation. Confirm borrowers recover and queue clears.|database_metrics
Database transaction blocked|Payments|pid 42 waits on transactionid · blocker 17 idle in transaction|8 lock waits|Record blocker, duration, owner and affected write.|Escalate to DBA. Verify waits clear and payment integrity remains intact.|transactions
Customer reporting discrepancy|Dashboard|campaign 6 · spend 24.90 · report 19.90|PHP 5 gap|Join reports and campaign snapshots at the same date.|Escalate reconciliation before rebilling. Verify both totals and source cutoff.|reports
Missing conversion records|Ingestion|click 25 has conversion amount NULL · ingest warning|80 missing amounts in full seed|Separate absent rows from incomplete values.|Escalate missing source attributes. Validate corrected counts without assuming zero.|conversions
High database CPU utilization|Reports|top postgres 92% · report scan · waits 8|CPU 92%|Compare CPU, query rate, wait types and query history.|Escalate sustained degradation. Confirm lower CPU and stable latency.|database_metrics
Database backup failure|Backup|archive upload failed · target quota exceeded|last good copy 27 h old|Check last verified restore and recovery target.|Escalate recovery exposure. Require a verified backup and isolated restore.|scheduled_jobs
Replication delay|Read replica|replay behind writer · primary read newer than replica|80 s lag|Compare timestamps, replay progress and read routing.|Escalate lag over the service target. Verify catch-up against the writer.|database_metrics
Application failure after deployment|Dashboard|11:30 version 7.1 · only new nodes return 502|50% nodes failing|Compare release groups and backend ports.|Request an approved rollback decision. Test both backend pools.|deployments
Monitoring reports database unavailable|Telemetry|probe down · psql SELECT 1 succeeds · exporter 403|0 metrics received|Compare exporter credentials with application access.|Escalate the monitoring gap. Verify fresh samples and a working alert.|database_metrics
Timezone mismatch affects daily reports|Reporting|16:00 UTC assigned to same Manila day · expected next day|8 h boundary shift|Convert timestamps before grouping. Compare UTC and Asia/Manila boundaries.|Request a reviewed time-zone correction. Reconcile both adjacent days.|reports`
    .split("\n")
    .map((x, i) => {
      const [title, service, log, metric, goal, action, table] = x.split("|");
      return {
        title,
        service,
        log,
        metric,
        goal,
        action,
        table,
        id: "INC-SQL-" + (101 + i),
      };
    });
const terminals = {
  Linux: [
    "Ubuntu · Read authorized logs only. Docker and Kubernetes require separate approved access.",
    `systemctl status dashboard|active (running) since 08:00 UTC
journalctl -u worker --since 09:00|09:15 SQLException 42501 permission denied for table reports
tail -n 3 app.log|11:45 HikariPool connection timeout · SQLTimeoutException · HTTP 500
grep -n ERROR app.log|18 ERROR worker permission denied · 27 ERROR gateway HTTP 502
less app.log|Archive examples · UnknownHostException · Connection refused · Connection timed out · Authentication failure · OutOfMemoryError · HTTP 503 · HTTP 504
ps aux|postgres PID 17 · java PID 106
top|CPU 92% · postgres 71% · java 21%
free -h|Mem 8Gi · available 3Gi
df -h|/data 40G 26G 14G 65%
du -sh /var/log|214M /var/log
ss -lnt|LISTEN 0 128 10.0.0.4:5432
ip route|10.0.0.0/24 dev ens18
dig db.test|db.test. A 10.0.0.4
curl -i https://adops.test/health|HTTP/2 200 · GET /reports sometimes 500
docker logs worker|09:15 report insert failed · 42501
kubectl logs dashboard|11:55 GET /reports 500 · request r18`,
  ],
  PostgreSQL: [
    "PostgreSQL · Ordinary roles see limited details for other users. Ask for approved pg_read_all_stats visibility. Check the configured log destination.",
    `pg_isready -h db.test|db.test:5432 - accepting connections
psql -h db.test -d adops -c 'SELECT 1'|1 row · 1
SELECT pid,state,wait_event_type FROM pg_stat_activity|17 idle in transaction · 42 active Lock
SELECT datname,numbackends FROM pg_stat_database|adops 96
SELECT pid,granted FROM pg_locks|42 f · 17 t
EXPLAIN SELECT * FROM reports|Seq Scan on reports · rows=27
tail -n 2 postgresql.log|09:15 ERROR permission denied for table reports · role reporter · SQLSTATE 42501`,
  ],
  MySQL: [
    "MySQL 8.4 · InnoDB supports transactions. PROCESS exposes other sessions. Performance Schema requires authorized SELECT access.",
    `mysql -h db.test -u reader -p|Connected to MySQL 8.4
mysqladmin -h db.test ping|mysqld is alive
SHOW PROCESSLIST|42 app Sleep 180 · 58 worker Query 34
SHOW GLOBAL STATUS LIKE 'Threads_connected'|Threads_connected 150
SHOW VARIABLES LIKE 'max_connections'|max_connections 150
SELECT COUNT(*) FROM performance_schema.threads|192 · includes background threads
EXPLAIN SELECT * FROM reports|type ALL · rows 27
tail -n 2 error.log|Connection rejected · ERROR 1040 Too many connections`,
  ],
  Oracle: [
    "Oracle 19c · A SID identifies an instance. Clients request a service. Ask the DBA for specific dynamic view grants. Listener and alert logs need host permission.",
    `sqlplus reader@//db.test:1521/ADOPS|ORA-12514 · listener does not currently know of service requested in connect descriptor
lsnrctl services|Service ADPDB · Instance ORCL · READY
sqlplus reader@//db.test:1521/ADPDB|Connected · SQL*Plus
SELECT sid,status FROM v$session|18 ACTIVE · 42 INACTIVE
SELECT instance_name,status FROM v$instance|ORCL OPEN
SELECT name,open_mode FROM v$database|ADCDB READ WRITE
SELECT sql_id,executions FROM v$sql|7ch6cs3kjq120 84
tail -n 2 alert_ORCL.log|Instance ORCL opened · PDB ADPDB opened`,
  ],
};
export function diagnostics(root, c, index = 0) {
  const { esc: e } = c;
  root.innerHTML = `<h3>Simulated monitoring · separate incident snapshots</h3><label>Case<select>${cases.map((t, i) => `<option value="${i}">${t.id} · ${t.title}</option>`).join("")}</select></label><div class="signals"></div>
 <h3>Read-only diagnostic terminal · simulation</h3><p>Each terminal has its own recording. Select a command or enter it below.</p><div class="actions">${Object.keys(
   terminals,
 )
   .map((k) => "<button>" + k + "</button>")
   .join("")}</div><div class="term"></div>`;
  const select = root.querySelector("select");
  select.value = index;
  select.onchange = () => {
    const i = +select.value,
      t = cases[i],
      pool = i === 10 || i === 3,
      delay = pool || [8, 11, 14, 16, 17].includes(i),
      limit = i === 3 ? 150 : 100,
      active = i === 3 ? 130 : delay ? 88 : 25,
      idle = i === 3 ? 20 : delay ? 8 : 11;
    const metrics = {
      Service: [2, 4, 5].includes(i) ? "Login fails" : "Up",
      Active: active,
      Idle: idle,
      Connections: active + idle + "/" + limit,
      "Queries/s": delay ? 32 : 160,
      Latency: delay ? "5200 ms" : "90 ms",
      "Lock waits": delay ? 8 : 0,
      Deadlocks: i === 11 ? 1 : 0,
      Disk: i === 9 ? "100%" : "65%",
      CPU: delay ? "92%" : "43%",
      Memory: "63%",
      "Replica lag": i === 16 ? "80 s" : "1 s",
      "Failed logins": [2, 3, 4, 5].includes(i) ? 12 : 0,
    };
    root.querySelector(".signals").innerHTML =
      `<p>${e(t.metric)}</p><div class="kpi">${Object.entries(metrics)
        .map(([k, v]) => `<div>${k}<b>${v}</b></div>`)
        .join(
          "",
        )}</div><pre>${e(t.log)}</pre><p>${e(t.goal)}</p><details><summary>Review response</summary>${e(t.action)}</details>`;
  };
  select.onchange();
  function display(k) {
    const [desc, logs] = terminals[k],
      pairs = logs.split("\n").map((l) => l.split("|")),
      box = root.querySelector(".term");
    box.innerHTML = `<p>${e(desc)}</p><div class="actions">${pairs.map(([q]) => "<button>" + e(q) + "</button>").join("")}</div><form><label>Simulated ${k} command<input maxlength="250"></label><button>Inspect</button></form><pre role="log"></pre>`;
    const input = box.querySelector("input");
    function run() {
      const pair = pairs.find(
        ([q]) =>
          q.toLowerCase() ===
          input.value.trim().replace(/;$/, "").toLowerCase(),
      );
      box.querySelector("pre").textContent =
        "$ " + input.value + "\n" + (pair?.[1] || "Select a listed command.");
    }
    box.querySelectorAll("button[type],.actions button").forEach(
      (b) =>
        (b.onclick = () => {
          input.value = b.textContent;
          run();
        }),
    );
    box.querySelector("form").onsubmit = (ev) => {
      ev.preventDefault();
      run();
    };
  }
  root
    .querySelectorAll(".actions button")
    .forEach((b) => (b.onclick = () => display(b.textContent)));
  display(
    index === 3
      ? "MySQL"
      : index === 4
        ? "Oracle"
        : index === 2
          ? "PostgreSQL"
          : "Linux",
  );
}
