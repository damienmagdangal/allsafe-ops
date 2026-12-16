import { tasks } from "./tasks.js";
import { lab, explorer, table } from "./lab.js";
import {
  title,
  sessions,
  minutes,
  lessons,
  quizzes,
  solution,
} from "./prep.js";
import { accept } from "./bank.js";
import { diagnostics, cases } from "./diagnostics.js";
import { timer, mock, readiness } from "./interview.js";
import { roadmap, stats, lesson } from "./course.js";
import { tickets, library, reference } from "./support.js";
const pages = {
  overview: "Overview",
  path: "Learning Path",
  prep: "Interview Preparation",
  play: "SQL Playground",
  explorer: "Database Explorer",
  challenges: "Query Challenges",
  diagnostics: "Database Diagnostics",
  tickets: "Troubleshooting Tickets",
  stages: "Practical Challenges",
  mock: "Mock Interview",
  reference: "SQL Reference",
  knowledge: "Knowledge Base",
  stats: "Progress and Statistics",
};
export const download =
  '<a class="btn" href="/assets/adops/allsafe-adops.zip" download>Download PostgreSQL lab</a>';
export function join(root, c) {
  const a = [
      [1, "Brand 1"],
      [2, "Brand 2"],
      [18, "Brand 18"],
    ],
    b = [
      [1, 1],
      [17, 1],
      [2, 2],
      [3, 3],
    ],
    { esc: e } = c;
  root.innerHTML = `<h3>JOIN visualizer · selected seed rows</h3><p>advertisers.id → campaigns.advertiser_id · one to many. Only the displayed rows participate.</p><div class="inline"><label>Method<select><option>INNER</option><option>LEFT</option><option>RIGHT</option><option>FULL</option></select></label><label>Match advertisers.id to<select><option>advertiser_id</option><option>id</option></select></label></div><div class="tables"></div>`;
  function show() {
    const [method, col] = [...root.querySelectorAll("select")].map(
        (v) => v.value,
      ),
      j = col === "id" ? 0 : 1;
    const m = a.map((x) => b.some((y) => x[0] === y[j])),
      n = b.map((y) => a.some((x) => x[0] === y[j]));
    const output = a.flatMap((x, i) =>
      m[i]
        ? b.filter((y) => x[0] === y[j]).map((y) => [...x, ...y])
        : ["LEFT", "FULL"].includes(method)
          ? [[...x, null, null]]
          : [],
    );
    if (["RIGHT", "FULL"].includes(method))
      b.forEach((y, i) => {
        if (!n[i]) output.push([null, null, ...y]);
      });
    root.querySelector(".tables").innerHTML =
      `<p>${j ? "Matched rows carry a tint. Brand 1 produces two rows." : "Caution · Matching unrelated IDs can produce false links."} Unmatched source rows · ${[...m, ...n].filter((x) => !x).length}</p><div class="split">${table(e, ["id", "name"], a, m)}${table(e, ["id", "advertiser_id"], b, n)}</div><pre>${method} JOIN campaigns c ON a.id=c.${col}</pre>${table(e, ["a.id", "name", "c.id", "advertiser_id"], output)}`;
  }
  root.onchange = show;
  show();
}
const range = (start, n) => Array.from({ length: n }, (_, i) => start + i);
function done(s, n) {
  if (n === 7)
    return s.reviews?.some((r) => r.mode === "Complete CSlash Mock Interview");
  const a = Object.values(s["quiz" + n] || {});
  return (
    a.length === 5 &&
    a.filter((r) => r.correct).length >= 4 &&
    (n !== 6 || s.notes?.submitted) &&
    (![2, 3].includes(n) ||
      range(n === 2 ? 1 : 11, 10).every((i) => s["task" + i]?.passed))
  );
}
function progress(c) {
  const { state: s, link } = c;
  const remain = minutes.reduce((v, m, i) => v + (done(s, i + 1) ? 0 : m), 0);
  return `<p>${sessions.filter((_, i) => done(s, i + 1)).length} of 7 sessions · ${remain} minutes of 360 remaining</p><progress max="360" value="${360 - remain}"></progress>
 <div class="actions">${link("sql/prep/" + (s.resume || 1), s.resume ? "Resume session" : "Start preparation", "btn primary")}${link("sql/stats", "Practice score", "btn")}${download}</div>`;
}
function prep(c) {
  const { link, state: s } = c;
  return `<p>Practice for a remote junior support role. Allsafe AdOps is fictional. All sessions are open. No production access is needed.</p>${progress(c)}
 <p>Check all five answers. Get at least four correct. Complete the ten queries in each SQL session. Submit the incident notes and finish a complete mock interview.</p>
 ${sessions.map((name, i) => `<div class="list-row"><span>${link("sql/prep/" + (i + 1), i + 1 + ". " + name)} ${s.bookmarks?.includes(i + 1) ? "★ Bookmarked" : ""}</span><b>${done(s, i + 1) ? "✓ Complete" : minutes[i] + " min"}</b></div>`).join("")}`;
}
function quiz(root, c, n) {
  const { state: s, save, esc: e } = c,
    key = "quiz" + n,
    a = s[key] || {};
  root.innerHTML =
    `<p>Attempt all five questions. Four correct answers pass. Use a short term or the requested format.</p>` +
    quizzes[n - 1]
      .map(
        ([q], i) =>
          `<form class="quiz"><label>${i + 1}. ${e(q)}<input required maxlength="120" value="${e(a[i]?.value)}"></label><button>Check Answer</button><output></output></form>`,
      )
      .join("") +
    '<p class="result"></p>';
  root.querySelectorAll("form").forEach((f, i) => {
    const [, keyset, why, hint] = quizzes[n - 1][i],
      input = f.querySelector("input");
    function show() {
      const r = a[i];
      if (r) {
        input.disabled = f.querySelector("button").disabled = r.correct;
        f.querySelector("output").innerHTML = r.correct
          ? "✓ Correct. " + e(why)
          : "<details><summary>Incorrect · Show hint</summary>" +
            e(hint) +
            "</details>";
      }
      root.querySelector(".result").textContent =
        Object.values(a).filter((v) => v.correct).length +
        "/5 correct · " +
        (done(s, n) ? "Session complete" : "Finish remaining work");
    }
    f.onsubmit = (ev) => {
      ev.preventDefault();
      const value = input.value.trim(),
        correct = accept(keyset, value);
      if (value && !a[i]?.correct) {
        a[i] = { first: a[i]?.first ?? correct, correct, value };
        save(key, a);
        show();
      }
    };
    show();
  });
}
function incident(root, c) {
  const { state: s, esc: e, save } = c;
  root.innerHTML = `<p>Customer → HTTPS dashboard → Java API → PostgreSQL reports ← scheduled worker</p><pre>09:00 last complete snapshot
09:05 worker 3.2 deployed
09:15 first failed refresh
11:30 dashboard 7.1 deployed
12:00 customer reports stale spend</pre><details><summary>Hint 1 · Check the watermark</summary>Compare MAX(finished_at) for successful job 1 with failed runs.<details><summary>Hint 2 · Check the writer</summary>Compare PostgreSQL and worker logs around 09:15.<details><summary>Hint 3 · Check SQLSTATE</summary>Which role needs the DBA’s review?</details></details></details>
 <form>${["Customer update · impact and next update", "Engineering escalation · evidence, probable cause and decision", "Shift handover · owner, pending checks and time"].map((v, i) => `<label>${v}<textarea required maxlength="1800">${e(s.notes?.text[i])}</textarea></label>`).join("")}<button>Submit incident notes</button></form><output></output>`;
  const f = root.querySelector("form");
  function show() {
    root.querySelector("output").textContent = s.notes?.submitted
      ? "Self-review · " + solution
      : "";
  }
  f.onsubmit = (ev) => {
    ev.preventDefault();
    const text = [...f.querySelectorAll("textarea")].map((x) => x.value.trim());
    if (text.every(Boolean)) {
      save("notes", { submitted: true, text });
      show();
    }
  };
  show();
}
function session(root, c, n) {
  const { state: s, save, link, panel, esc: e } = c;
  save("resume", n);
  root.innerHTML =
    `<div class="inline">${link("sql/prep", "← All sessions")}<span class="badge">Session ${n} · ${minutes[n - 1]} min</span><button class="mark"></button><div class="timer"></div></div>` +
    panel(
      sessions[n - 1],
      (lessons[n - 1] || "Complete all six interview phases.")
        .split("\n")
        .map((v) => "<p>" + e(v) + "</p>")
        .join("") + '<div class="tools"></div>',
    ) +
    ([2, 3, 6].includes(n)
      ? panel("AdOps query lab", '<div class="lab"></div>')
      : "") +
    (n === 6
      ? panel("Record the response", '<div class="incident"></div>')
      : "") +
    (n < 7
      ? panel("Session assessment", '<div class="reviewquiz"></div>') +
        link("sql/prep/" + (n + 1), "Next session →", "btn primary")
      : "");
  const $ = (x) => root.querySelector(x),
    tools = $(".tools"),
    mark = $(".mark");
  const paint = () =>
    (mark.textContent = s.bookmarks?.includes(n)
      ? "Remove bookmark"
      : "Bookmark session");
  mark.onclick = () => {
    let a = new Set(s.bookmarks);
    if (a.has(n)) a.delete(n);
    else a.add(n);
    save("bookmarks", [...a]);
    paint();
  };
  paint();
  if (n !== 7) timer($(".timer"), c, "clock" + n, minutes[n - 1]);
  if (n === 1) explorer(tools, c);
  if (n === 3) join(tools, c);
  if ([4, 5, 6].includes(n)) diagnostics(tools, c, n === 4 ? 2 : 0);
  if (n === 6) incident($(".incident"), c);
  if (n === 7) return mock(tools, c);
  const assess = () => quiz($(".reviewquiz"), c, n);
  if ($(".lab")) {
    const ids = n === 6 ? [21] : range(n === 2 ? 1 : 11, 10);
    lab($(".lab"), c, {
      ids,
      id: ids.find((i) => !s["task" + i]?.passed) || ids[0],
      onCheck: () => {
        if (n !== 6) assess();
      },
    });
  }
  assess();
}
export async function sqlPage(ui, page = "overview", mode) {
  const { app, api, esc: e, heading, panel, link, notice } = ui;
  const [state, schema, targets] = await Promise.all([
    api("adops"),
    ...["schema", "targets"].map((k) =>
      fetch("/assets/adops/" + k + ".json").then((r) => r.json()),
    ),
  ]);
  if (!ui.active()) return;
  let write = Promise.resolve();
  const c = {
    ...ui,
    state,
    schema,
    targets,
    clean: [],
    save(k, v) {
      state[k] = v;
      const value = JSON.stringify(v);
      write = write
        .then(() => api("adops/" + k, "PUT", { value }))
        .catch((err) => notice("Save failed. " + err.message));
      return write;
    },
  };
  const t = c.model.sql.find((x) => String(x.id) === page);
  if (t) page = "path";
  if (!Object.hasOwn(pages, page)) page = "overview";
  let nav = `<nav aria-label="SQL learning" class="dbnav">${Object.entries(
    pages,
  )
    .map(([k, v]) =>
      link("sql/" + k, v, "btn " + (page === k ? "primary" : "ghost")),
    )
    .join("")}</nav>`;
  if (matchMedia("(max-width: 42rem)").matches)
    nav =
      "<details><summary>SQL menu · " +
      pages[page] +
      "</summary>" +
      nav +
      "</details>";
  app.innerHTML =
    heading(
      t?.unlocked
        ? t.title
        : page === "overview"
          ? "SQL and Database Support"
          : pages[page],
      "Allsafe AdOps · Application support",
      link("sql/path", "Learning Path", "btn primary"),
    ) +
    '<div class="db stack">' +
    nav +
    '<div class="stack content"></div></div>';
  const root = app.querySelector(".db .content");
  function tool(name, fn) {
    root.innerHTML = panel(name, '<div class="tool"></div>');
    fn(root.querySelector(".tool"), c);
  }
  if (page === "overview")
    root.innerHTML = `<div class="card hero"><span class="eyebrow">Accelerated pathway · 6 hours</span><h2>${title}</h2><p>Practice SQL, investigate a stale advertising dashboard and rehearse your handover.</p>${progress(c)}</div>
 <div class="subgrid">${panel("Query the platform", "<p>Work with 17 related tables and two validation datasets.</p>" + link("sql/challenges", "Start a query challenge", "btn"))}${panel("Investigate an incident", "<p>Compare signals from Ubuntu, PostgreSQL, MySQL and Oracle.</p>" + link("sql/diagnostics", "Open diagnostics", "btn"))}</div>`;
  if (page === "overview")
    root.insertAdjacentHTML("afterbegin", roadmap(c, "overview"));
  if (page === "path" || page === "stages") {
    if (t?.unlocked) await lesson(root, c, t, mode === "assessment", join);
    else root.innerHTML = roadmap(c, page === "stages", t);
  }
  if (page === "prep") {
    if (+mode >= 1 && +mode <= 7 && Number.isInteger(+mode))
      session(root, c, +mode);
    else root.innerHTML = panel(title, prep(c));
  }
  if (page === "play" || page === "challenges")
    tool("SQL Playground", (r) =>
      lab(r, c, {
        id: page === "challenges" ? tasks[+mode - 1]?.id || 1 : undefined,
        sql: Object.hasOwn(schema, mode)
          ? "SELECT * FROM " + mode + " ORDER BY id LIMIT 10"
          : null,
      }),
    );
  if (page === "explorer") tool("Relationships · Allsafe AdOps", explorer);
  if (page === "diagnostics")
    tool("Evidence console", (r) =>
      diagnostics(r, c, cases[+mode] ? +mode : 0),
    );
  if (page === "tickets") tickets(root, c, mode);
  if (page === "mock") tool("Mock technical interview", mock);
  if (page === "stats")
    root.innerHTML =
      stats(c) + panel("Interview readiness", progress(c) + readiness(c));
  if (page === "knowledge") library(root, c);
  if (page === "reference") reference(root, c, join);
  return async () => {
    c.stop?.();
    c.clean.forEach((fn) => fn());
    await write;
  };
}
