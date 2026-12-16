import { table } from "./lab.js";
import { diagnostics } from "./diagnostics.js";

export function transform(root, c) {
  const { esc: e, schema } = c;
  const names = [
    "FROM",
    "JOIN",
    "WHERE",
    "GROUP BY",
    "HAVING",
    "SELECT",
    "DISTINCT",
    "ORDER BY",
    "LIMIT",
  ];
  let index = 0;
  root.innerHTML = `<h3>Logical query order</h3><p>Follow the first four seed campaigns. This describes the logical result. The optimizer can choose a different physical plan.</p><label>Minimum campaign spend<input type="number" value="5" min="0" max="20"></label><div class="actions">${names.map((n) => "<button>" + n + "</button>").join("")}</div><div class="trace"></div>`;
  function show() {
    const min = Number(root.querySelector("input").value);
    const input = schema.campaigns.rows.map(
      ([id, owner, , , budget, spend]) => [id, owner, +spend],
    );
    const joined = input.map(([id, owner, s]) => [
      id,
      schema.advertisers.rows.find((a) => a[0] === owner)[1],
      s,
    ]);
    const filtered = joined.filter((r) => r[2] >= min);
    const grouped = [...new Set(filtered.map((r) => r[1]))].map((name) => [
      name,
      filtered.filter((r) => r[1] === name).reduce((a, b) => a + b[2], 0),
    ]);
    const having = grouped.filter((r) => r[1] > 6);
    const projected = having.map((r) => [Math.floor(r[1] / 10)]);
    const unique = [...new Set(projected.map(([x]) => x))].map((x) => [x]);
    const ordered = unique.slice().sort((a, b) => b[0] - a[0]);
    const stages = [
      input,
      joined,
      filtered,
      grouped,
      having,
      projected,
      unique,
      ordered,
      ordered.slice(0, 1),
    ];
    const labels = [
      ["id", "advertiser_id", "spent_today"],
      ["id", "name", "spent_today"],
      ["id", "name", "spent_today"],
      ["name", "sum"],
      ["name", "sum"],
    ];
    const notes = [
      "Read the four-row campaign sample.",
      "Match each owner by advertiser ID.",
      "Keep spend at or above the minimum.",
      "Total spend for each advertiser.",
      "Only groups above PHP 6 remain.",
      "Project each whole PHP 10 band.",
      "Remove repeated bands.",
      "Sort bands from high to low.",
      "Keep the first band.",
    ];
    root
      .querySelectorAll("button")
      .forEach((b, i) => b.setAttribute("aria-pressed", i === index));
    root.querySelector(".trace").innerHTML =
      `<pre>SELECT DISTINCT floor(sum(c.spent_today)/10) AS band
FROM (SELECT * FROM campaigns WHERE id &lt;= 4) c
JOIN advertisers a ON a.id=c.advertiser_id
WHERE c.spent_today &gt;= ${min}
GROUP BY a.name HAVING sum(c.spent_today)&gt;6
ORDER BY band DESC LIMIT 1</pre><p>${index + 1}/9 · ${notes[index]} · ${stages[index].length} rows</p>${table(e, labels[index] || ["band"], stages[index])}`;
  }
  root.querySelectorAll("button").forEach(
    (b, i) =>
      (b.onclick = () => {
        index = i;
        show();
      }),
  );
  root.querySelector("input").oninput = show;
  show();
}

export function transactionModel(level = "Read Committed") {
  const committed = [100, 200],
    sessions = [{}, {}];
  function end(i, commit = false) {
    const t = sessions[i];
    if (commit)
      for (const [key, value] of Object.entries(t.edits))
        committed[key] = value;
    sessions[i] = {};
    if (sessions[1 - i].wait != null) sessions[1 - i].wait = null;
  }
  function act(i, op, k = 0) {
    const s = sessions[i],
      other = sessions[1 - i];
    if (op === "BEGIN") {
      if (s.edits) return "Transaction already open.";
      s.edits = {};
      return "Transaction open.";
    }
    if (!s.edits) return "Use BEGIN first.";
    if (op === "ROLLBACK") {
      end(i);
      return "Changes discarded. Locks released.";
    }
    if (s.wait != null) return "Still waiting for the other session.";
    if (op === "COMMIT") {
      end(i, true);
      return "Committed. Retry any waiting update.";
    }
    s.snapshot ??= committed.slice();
    const visible = level === "Read Committed" ? committed : s.snapshot;
    if (op === "READ")
      return "Row " + (k + 1) + " = " + (s.edits[k] ?? visible[k]);
    if (other.edits?.[k] != null) {
      if (other.wait != null) {
        end(i);
        return "Deadlock · 40P01. This session rolled back. Retry the surviving update.";
      }
      s.wait = k;
      return "Waiting on row " + (k + 1);
    }
    if (visible[k] !== committed[k]) {
      end(i);
      return "Serialization failure · 40001. Retry the transaction.";
    }
    s.edits[k] = (s.edits[k] ?? visible[k]) + 10;
    return "Row " + (k + 1) + " locked · pending " + s.edits[k];
  }
  return { committed, sessions, act };
}
function locks(root, c) {
  root.innerHTML = `<h3>Two-session simulator</h3><p>Read and update two synthetic balances. Updates add 10. The last requester loses a deadlock in this model. Real victim selection varies.</p><label>Isolation · changing this resets both sessions<select><option>Read Committed</option><option>Repeatable Read</option></select></label><button>Reset transactions</button><div class="split">${["A", "B"].map((x) => `<div><h3>Session ${x}</h3><div class="actions">${["BEGIN", "READ 1", "READ 2", "UPDATE 1", "UPDATE 2", "COMMIT", "ROLLBACK"].map((a) => "<button>" + a + "</button>").join("")}</div><output></output></div>`).join("")}</div><pre role="log"></pre>`;
  let model, history;
  function render() {
    root.querySelectorAll("output").forEach((o, i) => {
      const s = model.sessions[i];
      o.textContent = !s.edits
        ? "Idle"
        : (s.wait != null ? "Waiting for row " + (s.wait + 1) : "Open") +
          " · Locks " +
          (Object.keys(s.edits)
            .map((k) => +k + 1)
            .join(", ") || "none");
    });
    root.querySelector("pre").textContent =
      "Committed · " +
      model.committed.join(" / ") +
      "\n" +
      history.slice(-8).join("\n");
  }
  function reset() {
    model = transactionModel(root.querySelector("select").value);
    history = [];
    render();
  }
  root.querySelector("select").onchange = root.querySelector("button").onclick =
    reset;
  root.querySelectorAll(".actions").forEach((a, i) =>
    a.querySelectorAll("button").forEach(
      (b) =>
        (b.onclick = () => {
          const [op, k] = b.textContent.split(" ");
          history.push(
            "AB"[i] +
              " " +
              b.textContent +
              " → " +
              model.act(i, op, k ? +k - 1 : 0),
          );
          render();
        }),
    ),
  );
  reset();
}
function plan(root, c) {
  const plans = [
    [
      "Sequential scan",
      "Seq Scan on events\n  Filter: campaign_id = 6\n  Rows removed: 99958",
      10,
      42,
      100000,
      5200,
      94,
      "Read the entire heap. Check statistics and selectivity.",
    ],
    [
      "Indexed lookup",
      "Index Scan using events_campaign_time\n  Index Cond: campaign_id = 6",
      40,
      42,
      42,
      18,
      8,
      "An index helps a selective lookup. It also needs write maintenance.",
    ],
    [
      "Join",
      "Hash Join · events.campaign_id = campaigns.id\n  Seq Scan on events\n  Hash on campaigns.id",
      80000,
      100000,
      100032,
      6200,
      97,
      "Build a hash on campaigns. Probe it once per event. This query asks for all campaigns.",
    ],
  ];
  root.innerHTML = `<h3>Simulated EXPLAIN · 100,000 event fixture</h3><p>Compare the same lookup with and without an index. The join has a different output. Measurements are illustrative.</p><div class="actions">${plans.map((p) => "<button>" + p[0] + "</button>").join("")}</div><div class="trace"></div>`;
  const buttons = root.querySelectorAll("button");
  buttons.forEach(
    (b, i) =>
      (b.onclick = () => {
        buttons.forEach((x) => x.setAttribute("aria-pressed", x === b));
        const [, plan, est, rows, reads, ms, cpu, note] = plans[i];
        root.querySelector(".trace").innerHTML =
          `<pre>${plan}</pre>${table(c.esc, ["Estimated rows", "Actual rows", "Rows read", "Elapsed ms", "CPU %"], [[est, rows, reads, ms, cpu]])}<progress aria-label="Simulated CPU" max="100" value="${cpu}"></progress><p>${note}</p>`;
      }),
  );
  buttons[0].click();
}
const components =
  `User|Requests campaign totals|Browser and DNS|Page renders old values|Check report timestamp
DNS|Resolves adops.test|Resolver|UnknownHostException|Compare address from app host
Reverse proxy|Terminates TLS|Certificate and upstream|502 Bad Gateway|Compare upstream health
Load balancer|Chooses healthy nodes|Probes and routing|No ready targets|Compare node versions
REST API|Validates report requests|Java handler|GET /reports 500|Trace request r18
Java application|Applies business rules|Runtime and heap|OutOfMemoryError|Review memory and restart history
JDBC|Connects the driver|Host and TLS|SQLException 28P01|Verify endpoint and role
Connection pool|Lends connections|Database and timeouts|23 pending borrowers|Compare hold time with SQL waits
Database|Stores payment facts|Storage and grants|42501 reports|Check table privilege with DBA
Cache|Serves recent snapshots|Refresh policy|Stale key|Compare age with the writer
Scheduled jobs|Dispatch refresh work|Scheduler clock|Missing start|Read job_runs
Background worker|Writes reporting rows|Queue and role|Retry failed|Check last successful write
Reporting service|Builds aggregates|Worker and source data|Watermark 09:00|Reconcile daily totals
Monitoring|Collects metrics|Exporter|403 on scrape|Compare direct health
Centralized logs|Correlates events|Collector and time sync|No recent logs|Verify ingestion timestamp`
    .split("\n")
    .map((x) => x.split("|"));
export function architecture(root) {
  root.innerHTML =
    "<h3>AdOps architecture · simulated</h3>" +
    [
      ["Request", 0, 1, 2, 3, 4, 5, 6, 7, 8],
      ["Read cache", 5, 9],
      ["Refresh", 10, 11, 12, 8],
      ["Telemetry", 8, 13, 14],
    ]
      .map(
        ([label, ...ids]) =>
          "<h4>" +
          label +
          '</h4><div class="flow">' +
          ids
            .map(
              (i) =>
                '<button data-node="' +
                i +
                '">' +
                components[i][0] +
                "</button>",
            )
            .join(" → ") +
          "</div>",
      )
      .join("") +
    '<div class="callout" role="status"></div>';
  const buttons = root.querySelectorAll("button");
  buttons.forEach(
    (b) =>
      (b.onclick = () => {
        buttons.forEach((x) =>
          x.setAttribute("aria-pressed", x.dataset.node === b.dataset.node),
        );
        const [k, d, dep, log, test] = components[b.dataset.node];
        root.querySelector(".callout").innerHTML =
          `<strong>${k} · ${d}</strong><p>Depends on ${dep}</p><pre>${log}</pre><p>${test}</p>`;
      }),
  );
  buttons[0].click();
}
function workflow(root) {
  let high = 0,
    opened = false;
  root.innerHTML =
    '<h3>Manual alert simulation</h3><p>Fingerprint · db01 / CPU. Three consecutive high samples trigger one incident. All notifications stay local.</p><div class="actions"><button>Receive 92%</button><button>Receive 43%</button><button disabled>Approve simulated recovery</button></div><output>Waiting for samples</output>';
  const [a, b, d] = root.querySelectorAll("button"),
    o = root.querySelector("output");
  a.onclick = () => {
    high++;
    if (high >= 3) opened = true;
    d.disabled = !opened;
    o.textContent =
      high +
      " high · " +
      Number(opened) +
      " open incident" +
      (opened ? " · update owner, await approval" : "");
  };
  b.onclick = () => {
    high = 0;
    o.textContent = opened
      ? "Normal sample. Verify recovery before approval."
      : "Counter cleared.";
  };
  d.onclick = () => {
    high = 0;
    opened = false;
    d.disabled = true;
    o.textContent = "Approved · CPU 43% · recovery verified · incident closed.";
  };
}
export function visual(root, c, d, join) {
  const tools = {
    query: transform,
    app: architecture,
    locks,
    plan,
    join,
    monitor: (r, c) => diagnostics(r, c, d.case_id),
  };
  tools[d.tool](root, c);
  if ([53, 57].includes(d.id)) {
    const extra = document.createElement("div");
    root.after(extra);
    workflow(extra);
  }
  if (d.id === 57)
    for (const func of [plan, locks, (r, c) => diagnostics(r, c, 17)]) {
      const extra = document.createElement("div");
      root.after(extra);
      func(extra, c);
    }
}
