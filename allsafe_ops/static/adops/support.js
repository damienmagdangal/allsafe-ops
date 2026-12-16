import { cases, diagnostics } from "./diagnostics.js";
import { transform, architecture } from "./tools.js";
import { lessons, sessions } from "./prep.js";
import { table } from "./lab.js";
import { serviceQueue } from "../network-records.js";

const docs = {
  PostgreSQL: "www.postgresql.org/docs/current/errcodes-appendix.html",
  MySQL: "dev.mysql.com/doc/mysql-errors/8.4/en/server-error-reference.html",
  Java: "docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/UnknownHostException.html",
  JDBC: "docs.oracle.com/en/java/javase/21/docs/api/java.sql/java/sql/SQLTimeoutException.html",
  Linux: "man7.org/linux/man-pages/man3/errno.3.html",
  HTTP: "www.rfc-editor.org/rfc/rfc9110.html#section-15.6",
  Docker: "docs.docker.com/engine/containers/run/",
};
const errors =
  `PostgreSQL|42501 · insufficient_privilege|A role lacks a grant or schema access.|Check current_user, operation, relation and recent role changes.|Send the rejected operation to the DBA for least-privilege review.
PostgreSQL|28P01 · invalid_password|Authentication failed. A secret may have rotated.|Check role name and the approved rotation record without printing passwords.|Stop repeated attempts. Contact the account owner.
PostgreSQL|40P01 · deadlock_detected|Conflicting locks formed a cycle.|Collect both transaction IDs and event times.|Ask Engineering to review update order and safe retries.
PostgreSQL|53100 · disk_full|The server could not allocate space.|Compare df -h and df -i on the affected mount.|Escalate blocked writes immediately. Preserve WAL.
MySQL|1040 · Too many connections|The server reached a connection limit.|Compare Threads_connected with max_connections and pooled clients.|Capture a sanitized process list. Escalate sustained saturation.
MySQL|1045 · Access denied for user|Authentication or the user and host combination failed.|Check source address and approved account mapping.|Request DBA review. Keep credentials private.
Oracle|ORA-12514|The listener does not know the requested service.|Compare the descriptor with lsnrctl services.|Escalate a missing registration to the Oracle DBA.
Oracle|ORA-12541|No listener answered at the endpoint.|Verify hostname, port and listener status with the owner.|Report endpoint failures. Avoid guessing service names.
Java|UnknownHostException|The runtime could not resolve a host.|Compare DNS results from the failing workload and a healthy peer.|Escalate inconsistent DNS answers to network support.
Java|OutOfMemoryError|The JVM could not satisfy an allocation.|Check heap pressure, container limits and restart times.|Preserve diagnostic evidence. Escalate repeat crashes.
JDBC|SQLTimeoutException|The driver reached a timeout.|Check statement duration, configured limit and lock waits.|Request query review before increasing any timeout.
JDBC|HikariPool connection timeout|The application could not borrow a connection in time.|Check active, idle and pending borrowers and session hold time.|Escalate sustained pool pressure to Engineering.
Linux|EIO · Input/output error|Storage or an I/O path failed.|Match the device, kernel timestamp and application error.|Escalate repeated errors to storage support.
Linux|EROFS · Read-only file system|A write targeted a read-only mount.|Check findmnt options and preceding storage events.|Do not force a remount. Escalate unexpected state changes.
Linux|Connection refused|The target actively rejected the connection.|Check the configured port and ss -lnt on the authorized host.|Send the endpoint mismatch to the service owner.
Linux|Connection timed out|The connection did not finish before the deadline.|Compare addresses, route and listener evidence.|Escalate path failures after checking the intended endpoint.
HTTP|500 · Internal Server Error|An internal operation failed.|Trace the request ID to the application exception.|Escalate repeat customer failures with a sanitized timeline.
HTTP|502 · Bad Gateway|The gateway received an invalid upstream response.|Compare proxy errors, backend health and ports.|Route backend failures to the release owner.
HTTP|503 · Service Unavailable|Capacity or maintenance limits service.|Check readiness, capacity and the change calendar.|Escalate if the outage exceeds the allowed window.
HTTP|504 · Gateway Timeout|An upstream response missed the proxy deadline.|Compare proxy timing with application and SQL waits.|Escalate sustained dependency latency.
Docker|Exit 125|Docker could not run the requested container.|Inspect the daemon message and deployment options.|Ask the platform owner to review the runtime failure.`
    .split("\n")
    .map((r) => r.split("|"));
async function draft(c, title, body, kind = "Personal note") {
  try {
    const item = await c.api("knowledge", "POST", {
      title,
      kind,
      category: "SQL pathway / AdOps",
      tags: "sql adops",
      body,
    });
    if (c.active()) location.hash = "article/" + item.id;
  } catch (err) {
    c.notice(err.message);
  }
}
const impact = [
  "Outdated performance statistics can misdirect spend.",
  "Finance cannot confirm settlement.",
  "The campaign API cannot read data.",
  "New billing sessions fail.",
  "Customers cannot retrieve invoices.",
  "The worker cannot open a session.",
  "Daily campaign summaries stopped.",
  "Report requests fail intermittently.",
  "Analysts cannot finish reports.",
  "Customer writes are interrupted.",
  "Dashboard requests wait for a free connection.",
  "Payment confirmation is delayed.",
  "Customer totals disagree with the source.",
  "Attribution values are incomplete.",
  "Reporting latency increases.",
  "Recovery targets are at risk.",
  "Customers read old balances.",
  "Half the application nodes return errors.",
  "Support cannot trust availability signals.",
  "Daily spend appears on the wrong date.",
];
export function tickets(root, c, mode) {
  const { esc: e, link, state: s, panel } = c;
  const i = +mode,
    t = cases[i];
  if (!t) {
    root.innerHTML =
      panel(
        "AdOps · Incident queue",
        cases
          .map(
            (r, j) =>
              `<div class="list-row">${link("sql/tickets/" + j, r.id + " · " + r.title)}<span class="badge">${e(s["ticket" + j]?.status || "Open")}</span></div>`,
          )
          .join(""),
      ) + serviceQueue(c, "sql");
    return;
  }
  const key = "ticket" + i,
    priority = [2, 3, 9, 11, 17].includes(i) ? 1 : 2,
    owner = [3, 4, 5, 9, 11, 15, 16].includes(i) ? "DBA" : "Engineering";
  const current = s[key] || {};
  const timeline = `12:00 UTC · Customer report recorded\n12:03 · ${t.service} sample captured\n12:05 · ${t.log}\n12:10 · Support update due`;
  root.innerHTML =
    link("sql/tickets", "← Incident queue") +
    panel(
      t.id + " · " + t.title,
      `<p>P${priority} · Severity ${priority} · Junior Application Support Engineer</p><p>${impact[i]}</p><p>User → API → ${t.service} → AdOps · ${t.metric}</p><pre>${e(timeline)}</pre><p>${t.goal}</p>
 <div class="actions">${link("sql/play/" + t.table, "Inspect " + t.table, "btn")}${link("sql/diagnostics/" + i, "Monitoring and logs", "btn")}</div>
 <p>Escalate persistent impact or any privileged change to ${owner}. Close after verifying recovery and customer impact. Include the next owner and update time.</p><details><summary>Resolution criteria and recommended response</summary>${t.action}</details>
 <form><label>Investigation, decision and handover<textarea required rows="6" maxlength="4000">${e(current.notes)}</textarea></label><label>Practice status<select><option>Investigating</option><option>Escalated</option><option>Resolved</option></select></label><button>Save incident</button></form><output></output><div class="actions"><button class="report">Draft incident report</button><button class="board">Add to Workboard</button></div>`,
    );
  const $ = (x) => root.querySelector(x);
  if (current.status) $("select").value = current.status;
  $("form").onsubmit = async (ev) => {
    ev.preventDefault();
    const notes = $("textarea").value.trim(),
      status = $("select").value;
    if (!notes) return;
    await c.save(key, { notes, status });
    $("output").textContent =
      "Saved · " + status + (status === "Resolved" ? " · Self-reported" : "");
  };
  $(".report").onclick = () =>
    draft(
      c,
      t.id + " · " + t.title,
      impact[i] +
        "\n\n" +
        timeline +
        "\n\n## Escalation and handover\n\n" +
        $("textarea").value,
      "Incident report",
    );
  $(".board").onclick = async () => {
    try {
      const r = await c.api("tasks/0", "PUT", {
        title: t.id + " · " + t.title,
        platform: "SQL and Database Support",
        minutes: 30,
        notes: "#sql/tickets/" + i + "\n" + $("textarea").value,
        tags: t.id,
      });
      c.notice("Added work item " + r.id);
    } catch (err) {
      c.notice(err.message);
    }
  };
}
export function library(root, c) {
  const { esc: e, panel, state: s, link } = c;
  const choices = {
    "SQL cheat sheet": lessons[1],
    "Saved SQL queries":
      (s.saved || []).join("\n\n") || "SELECT id,name FROM campaigns LIMIT 5",
    "Database error reference":
      "SQLSTATE · time · engine · likely cause · evidence · next action",
    "Troubleshooting guide":
      "Impact · scope · tests · findings · escalation criteria",
    "Database administration procedure":
      "Approval · backup · steps · verification · rollback",
    "Incident report":
      s.notes?.text.join("\n\n") ||
      "Incident · customer impact · UTC timeline · resolution",
    "Interview preparation notes": "Question · my answer · model · revision",
    "Shift handover":
      "Impact · last verified state · open decisions · owner · next update",
    "Root cause analysis":
      "Timeline · evidence · verified cause · contributing factors · prevention",
  };
  root.innerHTML =
    panel(
      "Prepare an editable draft",
      `<label>Template<select>${Object.keys(choices)
        .map((k) => "<option>" + k + "</option>")
        .join(
          "",
        )}</select></label><label>Notes<textarea rows="8" maxlength="70000"></textarea></label><button>Save to KMS</button>`,
    ) +
    panel(
      "SQL knowledge",
      '<label>Search by service, query or error<input type="search"></label><div class="matches"></div>' +
        link("knowledge", "All knowledge articles"),
    );
  const $ = (x) => root.querySelector(x);
  $("select").onchange = () =>
    ($("textarea").value = choices[$("select").value]);
  $("select").onchange();
  $("button").onclick = () =>
    draft(
      c,
      $("select").value,
      $("textarea").value,
      ["Incident report", "Root cause analysis"].includes($("select").value)
        ? $("select").value
        : "Knowledge base article",
    );
  $("input").oninput = async () => {
    const q = $("input").value;
    try {
      const { articles } = await c.api("knowledge?q=" + encodeURIComponent(q));
      if (q === $("input").value)
        $(".matches").innerHTML =
          articles
            .filter((a) => a.category.startsWith("SQL pathway"))
            .map(
              (a) =>
                "<p>" +
                link("article/" + a.id, a.title) +
                " · " +
                e(a.status) +
                "</p>",
            )
            .join("") || "No matching SQL articles.";
    } catch (err) {
      c.notice(err.message);
    }
  };
  $("input").oninput();
}
export function reference(root, c, join) {
  const { esc: e, panel } = c;
  root.innerHTML =
    panel(
      "Dialect guide",
      table(
        e,
        ["Feature", "PostgreSQL", "MySQL 8.4", "Oracle 19c"],
        [
          ["Row limit", "LIMIT / FETCH FIRST", "LIMIT", "FETCH FIRST"],
          ["Date truncation", "date_trunc('day',ts)", "DATE(ts)", "TRUNC(ts)"],
          ["Concatenate", "||", "CONCAT()", "||"],
          [
            "Empty string",
            "Distinct from NULL",
            "Distinct from NULL",
            "Treated as NULL",
          ],
          [
            "Quoted identifier",
            "Double quotes",
            "Backticks by default",
            "Double quotes",
          ],
          ["Generated number", "IDENTITY", "AUTO_INCREMENT", "IDENTITY"],
          ["Transaction", "BEGIN", "START TRANSACTION", "Implicit with DML"],
          ["Estimate plan", "EXPLAIN", "EXPLAIN", "EXPLAIN PLAN FOR"],
          ["Activity", "pg_stat_activity", "SHOW PROCESSLIST", "V$SESSION"],
          [
            "Connection target",
            "database · 5432",
            "database · 3306",
            "service · often 1521",
          ],
        ],
      ) +
        "<p>Verify the actual port, grants and configuration. Only PostgreSQL executes in the playground.</p>" +
        lessons
          .slice(0, 5)
          .map(
            (v, i) =>
              "<details><summary>" +
              sessions[i] +
              "</summary>" +
              v
                .split("\n")
                .map((p) => "<p>" + e(p) + "</p>")
                .join("") +
              "</details>",
          )
          .join(""),
    ) +
    panel(
      "Error library",
      '<label>Search errors<input type="search"></label><div class="errors"></div>',
    ) +
    panel(
      "Interactive tools",
      '<details open><summary>Query visualizer</summary><div class="query"></div></details><details><summary>JOIN visualizer</summary><div class="join"></div></details><details><summary>Architecture</summary><div class="architecture"></div></details>',
    );
  const input = root.querySelector("input");
  input.oninput = () => {
    const rows = errors.filter((row) =>
      row.join(" ").toLowerCase().includes(input.value.toLowerCase()),
    );
    root.querySelector(".errors").innerHTML =
      rows
        .map(([k, code, why, check, action]) => {
          const url =
            k === "Oracle"
              ? "docs.oracle.com/en/error-help/db/" + code.toLowerCase() + "/"
              : code === "OutOfMemoryError"
                ? "docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/OutOfMemoryError.html"
                : code.startsWith("HikariPool")
                  ? "github.com/brettwooldridge/HikariCP#configuration-knobs-baby"
                  : docs[k];
          return `<details><summary>${k} · ${e(code)}</summary><p>${e(why)}</p><p>${e(check)}</p><p>${e(action)}</p><a rel="noopener" href="https://${url}" target="_blank">Official reference</a> <button>Save reference to KMS</button></details>`;
        })
        .join("") || "No matching errors.";
    root
      .querySelectorAll(".errors button")
      .forEach(
        (b, i) =>
          (b.onclick = () =>
            draft(
              c,
              rows[i][0] + " · " + rows[i][1],
              rows[i].join("\n\n") +
                "\n\n" +
                b.parentElement.querySelector("a").href,
              "Troubleshooting note",
            )),
      );
  };
  input.oninput();
  transform(root.querySelector(".query"), c);
  join(root.querySelector(".join"), c);
  architecture(root.querySelector(".architecture"));
}
