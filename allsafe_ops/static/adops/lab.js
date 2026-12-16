import hljs from "../vendor/sql-highlight.js";
import { tasks, samples } from "./tasks.js";
export const highlight = (sql) =>
  hljs.highlight(sql, { language: "sql" }).value;
export function table(e, headers, rows, matched = []) {
  return `<div class="table-wrap" tabindex="0"><table><thead><tr>${headers.map((h) => "<th>" + e(h) + "</th>").join("")}</tr></thead><tbody>${rows.map((row, i) => `<tr class="${matched[i] ? "match" : ""}">${row.map((v) => "<td>" + (v == null ? "<em>NULL</em>" : e(v instanceof Date ? v.toISOString() : typeof v === "object" ? JSON.stringify(v) : v)) + "</td>").join("")}</tr>`).join("")}</tbody></table></div>`;
}
export function explorer(root, c, load, initial = "campaigns") {
  const { schema, esc: e, link } = c;
  function show(name) {
    const t = schema[name],
      parents = t.columns.filter((f) => f.fk),
      children = Object.entries(schema).flatMap(([k, v]) =>
        v.columns.filter((f) => f.fk === name).map((f) => [k, f]),
      );
    const node = (n, label) =>
      `<button data-table="${n}">${n} · ${label}</button>`;
    root.innerHTML = `<label>Explore table<select>${Object.keys(schema)
      .map((k) => `<option ${k === name ? "selected" : ""}>${k}</option>`)
      .join("")}</select></label>
 <p>${t.description} · ${t.count.toLocaleString()} rows in full seed</p>
 <div class="tree" aria-label="Entity relationships">${parents.map((f) => node(f.fk, "1 · id → " + f.name)).join("")}
 <strong class="callout">${name} · PK id</strong><div class="branch">${children.map(([k, f]) => node(k, (k === "conversions" ? "0 or 1" : "many") + " · " + f.name)).join("")}</div></div>
 <p>Each foreign key (FK) points to one parent when set. Select a related table to follow the link.</p>
 ${table(
   e,
   ["Column", "Type", "Key", "Nullable", "Meaning"],
   t.columns.map((f) => [
     f.name,
     f.type,
     f.name === "id" ? "PK" : f.fk ? "FK → " + f.fk + ".id" : "",
     f.nullable,
     f.fk
       ? "Parent " + f.fk + " row"
       : {
           id: "Unique row identifier",
           name: "Display name",
           reference: "Business reference across attempts",
           email: "Optional contact address",
           amount: "Amount in PHP",
           daily_budget: "Daily limit in PHP",
           spent_today: "Current UTC day spend in PHP",
           reported_at: "Last verified report time",
           application: "Service name",
           status_code: "HTTP response code",
           level: "Event severity",
           latency_ms: "Response time in milliseconds",
           status: "Recorded state",
           interval_minutes: "Expected scheduling interval",
           lag_seconds: "Replica delay in seconds",
           waits: "Waiting sessions",
           cpu_pct: "CPU use in percent",
           max_sessions: "Connection ceiling",
           sessions: "Open sessions",
           ticket: "Service Desk reference",
           version: "Release identifier",
           creative: "Advertisement label",
           message: "Event detail",
           spend: "Report spend in PHP",
           total: "Invoice value in PHP",
           report_day: "UTC reporting day",
         }[f.name] || f.name.replaceAll("_", " ") + " (UTC)",
   ]),
 )}
 <h3>Seed preview</h3>${table(
   e,
   t.columns.map((f) => f.name),
   t.rows,
 )}
 ${load ? '<button class="load">Load SELECT into editor</button>' : link("sql/play/" + name, "Query this table", "btn")}
 <h3>Related exercises</h3>${
   tasks
     .filter((s) => s.sql.includes(name))
     .map((s) => "<p>" + link("sql/challenges/" + s.id, s.goal) + "</p>")
     .join("") ||
   "Select all columns. Sort by id and limit output to four rows."
 }`;
    root.querySelector("select").onchange = (ev) => show(ev.target.value);
    root
      .querySelectorAll("[data-table]")
      .forEach((b) => (b.onclick = () => show(b.dataset.table)));
    if (load)
      root.querySelector(".load").onclick = () =>
        load("SELECT * FROM " + name + " ORDER BY id LIMIT 10");
  }
  show(initial);
}
export function query(c, data) {
  if (c.pending) return Promise.reject(Error("Wait for the current query."));
  const w = (c.worker ??= new Worker(new URL("./worker.js", import.meta.url), {
    type: "module",
  }));
  c.pending = true;
  return new Promise((resolve, reject) => {
    const stop = () => {
      clearTimeout(timer);
      c.pending = false;
    };
    const fail = (msg) => {
      stop();
      w.terminate();
      c.worker = null;
      reject(Error(msg));
    };
    let timer = setTimeout(
      () => fail("Database startup timed out. Try the mobile seed."),
      45000,
    );
    w.onerror = () =>
      fail("PostgreSQL could not start. Check WebAssembly support.");
    w.onmessage = ({ data: d }) => {
      if (d.ready) {
        clearTimeout(timer);
        timer = setTimeout(
          () =>
            fail(
              "Query exceeded five seconds. Worker stopped. Reduce the result.",
            ),
          5000,
        );
        return;
      }
      stop();
      if (d.error) reject(Error(d.error));
      else resolve(d);
    };
    c.stop = () => {
      stop();
      w.terminate();
      c.worker = null;
    };
    w.postMessage({
      ...data,
      light: c.state.scale === "mobile",
      writes: c.state.writes || [],
    });
  });
}
function download(result) {
  const cell = (v) =>
    v == null
      ? ""
      : '"' +
        String(v instanceof Date ? v.toISOString() : v)
          .replace(/^[=+@\-\t\r]/, "'$&")
          .replaceAll('"', '""') +
        '"';
  const a = document.createElement("a");
  a.download = "adops-results.csv";
  a.href = URL.createObjectURL(
    new Blob(
      [
        [result.fields.map((f) => f.name), ...result.rows]
          .map((r) => r.map(cell).join(","))
          .join("\r\n"),
      ],
      { type: "text/csv" },
    ),
  );
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export function lab(root, c, options = {}) {
  const { esc: e, state: s, save, targets } = c;
  const $ = (x) => root.querySelector(x);
  const ids = options.ids || tasks.map((t) => t.id);
  let mode =
      options.mode || (options.id ? "Guided Exercises" : "Free Practice"),
    id = options.id || ids[0],
    result;
  const fixed = !!options.fixed;
  const key = () => "task" + id;
  const entry = () => s[key()] || {};
  root.innerHTML = `<div class="inline"><span class="badge">PostgreSQL 19 · PGlite</span><small>Allsafe AdOps · UTC · PHP · 20 May 2026 12:00</small></div>
 <p>Isolated browser database. Use synthetic data only. Run one statement. Limit results to 600 rows and five seconds.</p>
 <div class="split"><label>Mode<select class="mode" ${fixed ? "disabled" : ""}>${["Free Practice", "Guided Exercises", "Interview Challenges"].map((m) => `<option ${mode === m ? "selected" : ""}>${m}</option>`).join("")}</select></label>
 <label>Seed<select class="scale"><option value="full">Full · 13,502 rows</option><option value="mobile">Mobile · 400 views</option></select></label></div>
 <div class="objective"></div>
 <div class="actions"><button class="run primary">Run Query</button><button class="check">Check Answer</button><button class="save">Save query</button><button class="export" disabled>Export CSV</button></div>
 <label>SQL editor · Ctrl or ⌘ + Enter<div class="sqlinput"><pre aria-hidden="true"></pre><textarea aria-label="SQL editor" spellcheck="false" maxlength="5000" rows="6" autocapitalize="off"></textarea></div></label>
 <label class="allow"><input type="checkbox">Enable disposable INSERT, UPDATE and DELETE</label>
 <output role="status"></output><div class="result"></div><div class="assistance"></div>
 <details><summary>Samples, saved queries and history</summary><div class="queries"></div></details>
 <details><summary>Database Explorer</summary><div class="schema"></div></details>
 <div class="actions"><button class="reset">Reset database</button><a class="btn" download href="/assets/adops/allsafe-adops.zip">Download PostgreSQL lab</a></div>`;
  const input = $("textarea"),
    out = $("output"),
    pre = $("pre");
  const sync = () => {
    pre.innerHTML = highlight(input.value) + "\n";
    pre.scrollTop = input.scrollTop;
    pre.scrollLeft = input.scrollLeft;
  };
  input.onscroll = () => {
    pre.scrollTop = input.scrollTop;
    pre.scrollLeft = input.scrollLeft;
  };
  input.oninput = sync;
  const fill = (v) => {
    input.value = v;
    sync();
  };
  $(".scale").value = s.scale || "full";
  function reset() {
    if (c.pending) return;
    c.stop?.();
    save("writes", []);
    $(".allow input").checked = false;
    out.textContent = "Seed restored. History and scores stay saved.";
  }
  $(".reset").onclick = () => {
    if (confirm("Discard all practice table edits for this account?")) reset();
  };
  $(".scale").onchange = (ev) => {
    if (
      c.pending ||
      (s.writes?.length &&
        !confirm("Changing seed clears practice edits. Continue?"))
    ) {
      ev.target.value = s.scale || "full";
      return;
    }
    save("scale", ev.target.value);
    reset();
  };
  function list() {
    const data = [...samples, ...(s.saved || []), ...(s.history || [])];
    $(".queries").innerHTML = data
      .map(
        (q, i) =>
          `<p><button>${i < samples.length ? "Sample" : i < samples.length + (s.saved || []).length ? "Saved" : "History"} · ${e(q.slice(0, 95))}</button></p>`,
      )
      .join("");
    root
      .querySelectorAll(".queries button")
      .forEach((b, i) => (b.onclick = () => fill(data[i])));
  }
  function store(k, v) {
    save(k, [v, ...(s[k] || []).filter((x) => x !== v)].slice(0, 12));
    list();
  }
  $(".save").onclick = () => {
    if (input.value.trim()) {
      store("saved", input.value);
      out.textContent = "Query saved.";
    }
  };
  $(".export").onclick = () => download(result);
  function help() {
    const t = tasks[id - 1],
      r = entry();
    $(".assistance").innerHTML =
      mode === "Free Practice" || options.mock
        ? ""
        : `<p>${r.passed ? "✓ Passed" : "Attempts · " + (r.attempts || 0)}${r.assisted ? " · Assisted" : ""}</p>
 ${t.hints
   .slice(0, r.hints || 0)
   .map((h) => "<p class='hint'>" + e(h) + "</p>")
   .join("")}
 <div class="actions">${r.hints === 3 ? "" : '<button class="hintbtn">Next hint</button>'}<button class="solution">Review solution</button></div><div class="solutiontext"></div>`;
    if ($(".hintbtn"))
      $(".hintbtn").onclick = () => {
        save(key(), { ...r, hints: (r.hints || 0) + 1 });
        help();
      };
    if ($(".solution"))
      $(".solution").onclick = () => {
        if (!r.passed) save(key(), { ...r, assisted: true });
        help();
        $(".solutiontext").innerHTML =
          "<p>" +
          (r.passed ? "Reference" : "Assisted practice") +
          " · " +
          e(t.concept) +
          "</p><pre>" +
          highlight(t.sql) +
          "</pre>";
      };
  }
  function objective() {
    let free = mode === "Free Practice",
      t = tasks[id - 1],
      target = targets[id - 1];
    $(".objective").innerHTML = free
      ? ""
      : `${fixed ? "" : `<label>Exercise<select>${ids.map((n) => `<option value="${n}" ${n === id ? "selected" : ""}>${s["task" + n]?.passed ? "✓ " : ""}${n}. ${e(tasks[n - 1].goal)}</option>`).join("")}</select></label>`}
 <p><strong>${e(t.goal)}</strong> Return <code>${e(target.cols)}</code> in this column order. ${t.ordered ? "Keep the requested row order." : "Row order is optional."}</p><p>Checks use two clean datasets. ${mode === "Guided Exercises" ? e(t.concept) : "Try without hints first."}</p>`;
    if ($(".objective select"))
      $(".objective select").onchange = (ev) => {
        id = +ev.target.value;
        objective();
      };
    $(".check").hidden = free;
    $(".allow").hidden = !free;
    fill(
      free
        ? options.sql || s.history?.[0] || samples[0]
        : options.mock
          ? ""
          : entry().query || "",
    );
    help();
    out.textContent = "";
    $(".result").innerHTML = "";
    $(".export").disabled = true;
  }
  $(".mode").onchange = (ev) => {
    mode = ev.target.value;
    objective();
  };
  async function run(grade) {
    if (c.pending) return;
    const sql = input.value.trim(),
      edit =
        mode === "Free Practice" &&
        $(".allow input").checked &&
        /^(insert|update|delete)\b/i.test(sql);
    if (!sql) return (out.textContent = "Enter a query.");
    if (
      edit &&
      ((s.writes || []).length >= 15 ||
        JSON.stringify(s.writes || []).length + sql.length > 72000)
    )
      return (out.textContent = "Edit limit reached. Reset this lab.");
    out.className = "";
    out.textContent = c.worker
      ? "Executing…"
      : "Starting PostgreSQL in a worker…";
    $(".result").innerHTML = "";
    $(".export").disabled = true;
    const busy = root.querySelectorAll(
      "button:not(.export),select:not(.mode:disabled)",
    );
    busy.forEach((b) => (b.disabled = true));
    try {
      result = await query(c, { sql, task: grade ? id : 0, edit });
      if (!root.isConnected) return;
      store("history", sql);
      if (edit) save("writes", [...(s.writes || []), sql]);
      out.textContent =
        (grade
          ? (result.problem || "Correct result on both datasets.") + " · "
          : "") +
        result.ms +
        " ms · " +
        result.rows.length +
        " rows" +
        (edit ? " · " + result.affectedRows + " changed" : "");
      if (result.fields.length) {
        $(".result").innerHTML = table(
          e,
          result.fields.map((f) => f.name),
          result.rows,
        );
        $(".export").disabled = false;
      }
      if (grade) record(!result.problem, sql);
    } catch (err) {
      out.textContent = "SQL error · " + err.message;
      if (grade && root.isConnected) record(false, sql);
    } finally {
      busy.forEach((b) => (b.disabled = false));
    }
  }
  function record(pass, sql) {
    const r = entry();
    out.className = pass ? "yes" : "no";
    save(key(), {
      ...r,
      query: sql,
      attempts: (r.attempts || 0) + 1,
      first: r.first ?? pass,
      passed: r.passed || pass,
    });
    help();
    options.onCheck?.(pass, sql, id);
  }
  input.onkeydown = (ev) => {
    if (ev.key === "Enter" && (ev.ctrlKey || ev.metaKey)) {
      ev.preventDefault();
      run(false);
    }
  };
  $(".run").onclick = () => run(false);
  $(".check").onclick = () => run(true);
  explorer($(".schema"), c, fill);
  list();
  objective();
}
