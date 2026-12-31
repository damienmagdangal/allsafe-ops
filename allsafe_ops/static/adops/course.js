import {
  meter,
  report,
  recordPanel,
  connectRecords,
  duration,
} from "../network-records.js";
import { question, bindLesson } from "../lesson.js";
import { related, bindReferences } from "../linux-records.js";
import { lab, query, explorer, table, highlight } from "./lab.js";
import { tasks } from "./tasks.js";
import { visual } from "./tools.js";
import { cases } from "./diagnostics.js";

const badge = (t) =>
  `<span class="badge level-${t.stage}">${["", "●", "◆", "▲"][t.stage]} ${t.difficulty}</span>`;
const label = (t) => (t.challenge ? t.ticket : "Topic " + t.id);
function actions({ link }, t) {
  const path = "sql/" + t.id;
  return t.unlocked
    ? `<div class="actions">${link(path, t.passed ? "Review lesson" : "Start Lesson", "btn")}${link(path + "/assessment", t.passed ? "Review assessment" : "Attempt Assessment", "btn primary")}</div>`
    : "";
}
export function roadmap(c, only = false, locked) {
  const { model, panel, link, esc: e } = c,
    units = model.sql,
    next = units.find((x) => !x.passed);
  const remaining = units
    .filter((x) => !x.passed)
    .reduce(
      (sum, x) =>
        sum + Math.max(5, x.minutes - Math.floor((x.seconds || 0) / 60)),
      0,
    );
  const intro = `<div class="card hero">${locked ? `<p role="alert">${label(locked)} is locked. Pass ${e(locked.requires)} first.</p>` : ""}<h2>${next ? label(next) + " · " + e(next.title) : "SQL and Database Support complete"}</h2>${meter(units)}<p>${duration(remaining)} of planned study remaining · Includes three required challenges</p>${next ? actions(c, next) : link("sql/stats", "View progress", "btn")}</div>`;
  if (only === "overview") return intro;
  const cards = (group) =>
    `<ol class="rail">${group.map((t) => `<li class="${t.unlocked ? "open" : ""}"><div class="card">${badge(t)} <span class="badge">${t.status}</span> · ${t.score}% · ${t.minutes} min<h3>${label(t)} · ${e(t.title)}</h3><p>${e(t.objectives.join(" "))}</p><small>Requires ${e(t.requires)} · ${e(t.equipment)} · ${e(t.type)}</small>${actions(c, t)}</div></li>`).join("")}</ol>`;
  if (only)
    return panel(
      "Practical challenges",
      cards(units.filter((x) => x.challenge)),
    );
  return (
    intro +
    [1, 2, 3]
      .map((i) => {
        const stage = units.filter((t) => t.stage === i),
          focus = next || units.at(-1);
        return `<details class="stage" ${focus.stage === i ? "open" : ""}><summary>${badge(stage[0])} Stage ${i} · ${stage.filter((t) => t.passed).length}/19</summary>${[
          ...new Set(stage.map((t) => t.module)),
        ]
          .map((name) => {
            const group = stage.filter((t) => t.module === name);
            return `<details class="module" ${group.includes(focus) ? "open" : ""}><summary>${e(name)} · ${group.filter((t) => t.passed).length}/${group.length}</summary>${cards(group)}</details>`;
          })
          .join("")}</details>`;
      })
      .join("")
  );
}
export function stats(c) {
  const records = tasks
    .map((t) => c.state["task" + t.id])
    .filter((x) => x?.passed);
  return (
    c.panel(
      "SQL study record",
      `<p>${records.length} of ${tasks.length} query drills passed · ${records.filter((x) => x.assisted).length} assisted · ${c.model.articles.filter((a) => a.mine && a.category.startsWith("SQL pathway")).length} KMS articles</p><p>Browser checks and simulated challenges measure practice. They do not verify external work.</p>`,
    ) + report(c, "sql")
  );
}
const script = `import psycopg

try:
    with psycopg.connect("dbname=allsafe_adops_training connect_timeout=3") as db:
        with db.cursor() as cur:
            cur.execute("SELECT count(*) FROM adops.job_runs WHERE job_id=%s AND status=%s", (1, "failed"))
            print({"failures": cur.fetchone()[0]})
except psycopg.Error as exc:
    print({"error": type(exc).__name__})
    raise SystemExit(1)`;
export async function lesson(root, c, t, direct, join) {
  const { api, link, esc: e, panel } = c;
  const d = await api("sql/" + t.id);
  if (!c.active()) return;
  const path = "sql/" + t.id,
    source = c.schema[d.table],
    ticket = cases[d.case_id];
  d.track = "sql";
  d.compose = (kind, notes) =>
    "# " +
    kind +
    " · " +
    t.title +
    "\n\n" +
    Object.entries(d.sections)
      .map(([name, value]) => "## " + name + "\n\n" + value)
      .join("\n\n") +
    "\n\n## Operator notes\n\n" +
    notes;
  const output = table(e, d.example.cols, d.example.rows);
  root.innerHTML =
    `<div class="card hero"><span class="eyebrow">Stage ${t.stage} · ${e(t.module)} · ${label(t)}</span><h2>${e(t.title)}</h2><div class="inline">${badge(t)}<span id="sql-status"></span> · ${t.minutes} min · ${e(t.requires)}</div><progress aria-label="Pathway progress" max="57"></progress><div class="actions">${link("sql/path", "← Learning Path", "btn")}${link(path + "/assessment", "Attempt Assessment", "btn primary")}</div></div><article class="unit stack">` +
    panel(
      "A · Mission briefing",
      `<p>${e(d.mission)}</p><p>Allsafe Application Support · ${t.ticket} · Synthetic data only. Times use UTC and money uses PHP.</p>`,
    ) +
    panel(
      "B · Learning objectives",
      "<ul>" +
        t.objectives.map((x) => "<li>" + e(x) + "</li>").join("") +
        "</ul>",
    ) +
    panel(
      "C · Theory",
      `<p>${e(d.theory)}</p><p class="callout">Common mistake · ${e(d.mistake)}</p>`,
    ) +
    panel("D · Interactive visualization", '<div class="visual"></div>') +
    panel(
      "E · Syntax and command reference",
      `<pre>${highlight(d.command)}</pre><p>${e(d.interpretation)}</p>${t.id === 50 ? "<pre>" + e(script) + "</pre>" : ""}<p>Examples use PostgreSQL. Oracle and MySQL commands use the labeled simulator.</p>${link("sql/reference", "Compare dialects and errors")}`,
    ) +
    panel(
      "F · Worked example",
      `<details><summary>Source sample · ${d.table}</summary>${table(
        e,
        source.columns.map((f) => f.name),
        source.rows,
      )}</details><pre>${highlight(d.command)}</pre><p>Clean seed · ${d.example.rows.length} result rows</p>${output}<p>${e(d.verify)}</p>`,
    ) +
    panel(
      "G · Guided exercise",
      `<p>Use the example in Free Practice. Run it before changing the query. Compare your result with section F. Reset only if you want to discard saved edits.</p><ol class="net-steps">${d.steps.map((x) => "<li>" + e(x) + "</li>").join("")}</ol><div class="lab"></div><details><summary>Self-check and cleanup</summary>${d.checklist.map((x, i) => `<label><input type="checkbox" data-check="${i + 1}" ${d.checks.includes(i + 1) ? "checked" : ""}>${e(x)}</label>`).join("")}<p>${e(d.rollback)}</p></details>`,
    ) +
    panel(
      "H · Independent exercise",
      `<p>${e(d.independent)}</p>${t.id === 24 ? link("placements/reconciliation", "Open practical placement", "btn") : ""}<div id="hints"></div><button id="hint">Show next hint</button>`,
    ) +
    panel(
      "I · Application support scenario",
      `<h3>${e(ticket.title)}</h3><pre>${e(ticket.log)}</pre><p>${e(ticket.goal)} Record your decision and next owner. Use the case as a separate practice snapshot.</p>${link("sql/tickets/" + d.case_id, ticket.id + " · Open incident")}${recordPanel(c, t, d)}<button id="ready" ${d.ready || d.attempted ? "hidden" : ""}>Ready for assessment</button>`,
    ) +
    panel(
      "J · Assessment",
      `<div id="assessment-start" tabindex="-1">${link(path, "Return to lesson")}<p>Check every question. Pass with at least 80% (${Math.ceil(0.8 * d.total)} of ${d.total}). Retry missed answers. Correct answers stay saved.</p><p>Use the supplied evidence. SQL checks run on two clean seeds. Match the requested column names and order.</p><details><summary>Review evidence</summary><p>${e(d.theory)}</p><pre>${highlight(d.command)}</pre>${output}</details></div>${d.questions.map((q, i) => question(q, i + 1, e)).join("")}<div class="quiz-score" role="status"></div><div id="review"></div>`,
    ) +
    panel(
      "K · Knowledge consolidation",
      `<p>${e(d.interpretation)}</p><pre>${highlight(d.command)}</pre><p>${e(d.mistake)}</p><p>Interview practice · ${e(d.questions[0].prompt)} Explain your evidence and when you would escalate.</p><a href="${e(d.reference)}" target="_blank" rel="noopener">Official documentation · ${e(new URL(d.reference).hostname)}</a>${related(c, d)}<div id="notes"></div><div id="next"></div>`,
    ) +
    "</article>";
  const map = root.querySelector(".visual");
  map.controller = new AbortController();
  if (d.tool === "query") {
    const sample = Object.keys(c.schema).filter((name) =>
      new RegExp("\\b" + name + "\\b", "i").test(d.command),
    );
    map.innerHTML =
      '<h3>Trace this example</h3><p>Inspect the first four rows of each source. The result uses the entire clean dataset.</p><div class="actions"></div><div class="trace"></div><details><summary>Explore logical SQL order on a campaign sample</summary><div class="logical"></div></details>';
    const steps = [
      ...sample.map((name) => [
        name,
        table(
          e,
          c.schema[name].columns.map((col) => col.name),
          c.schema[name].rows,
        ),
      ]),
      ["Query", "<pre>" + highlight(d.command) + "</pre>"],
      ["Result", output + "<p>" + e(d.interpretation) + "</p>"],
    ];
    const buttons = map.querySelector(".actions");
    for (const [label, content] of steps) {
      const button = document.createElement("button");
      button.textContent = label;
      button.onclick = () => {
        for (const other of buttons.children)
          other.setAttribute("aria-pressed", other === button);
        map.querySelector(".trace").innerHTML = content;
      };
      buttons.append(button);
    }
    buttons.firstChild.click();
    visual(map.querySelector(".logical"), c, d, join);
  } else if (d.tool === "er") explorer(map, c, null, d.table);
  else visual(map, c, d, join);
  lab(root.querySelector(".lab"), c, { sql: d.command });
  bindReferences(c);
  connectRecords(c, t, d);
  c.checkSQL = async (q, sql) => {
    if (c.pending) throw Error("Wait for the current query.");
    try {
      return await query(c, { sql, task: q.task });
    } catch (err) {
      return { problem: err.message };
    }
  };
  c.displaySQL = (response, result, q, correct) => {
    if (result.problem)
      response.insertAdjacentHTML(
        "beforeend",
        "<p>" + e(result.problem) + "</p>",
      );
    if (result.fields)
      response.insertAdjacentHTML(
        "beforeend",
        table(
          e,
          result.fields.map((f) => f.name),
          result.rows.slice(0, 8),
        ),
      );
    if (!correct) {
      const drill = tasks[q.task - 1];
      response.insertAdjacentHTML(
        "beforeend",
        "<details><summary>More help</summary><p>" +
          e(drill.hints[0]) +
          "</p><details><summary>SQL clause</summary><p>" +
          e(drill.hints[1]) +
          "</p><details><summary>Partial query</summary><pre>" +
          highlight(drill.hints[2]) +
          "</pre></details></details>" +
          link(
            "sql/challenges/" + q.task,
            "Practice this drill or review the solution",
            "btn",
          ) +
          "<p>Opening an unsolved drill solution records assisted practice.</p></details>",
      );
    } else
      response.insertAdjacentHTML(
        "beforeend",
        "<details><summary>Reference solution</summary><pre>" +
          highlight(tasks[q.task - 1].sql) +
          "</pre></details>",
      );
  };
  c.clean.push(bindLesson(c, t, d, map, direct));
  if (direct)
    root.querySelector('a[href$="/assessment"]').onclick = (ev) => {
      ev.preventDefault();
      root.querySelector("#assessment-start").focus();
      root.querySelector("#assessment-start").scrollIntoView();
    };
}
