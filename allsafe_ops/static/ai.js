import { retrieval } from "./ai-retrieval.js";
import { remaining } from "./network.js";
import { training } from "./ai-training.js";
import { question, bindLesson } from "./lesson.js";
import {
  currentUnit,
  recordPanel,
  connectRecords,
  meter,
  report,
  serviceQueue,
  pathways,
  duration,
} from "./network-records.js";
import { icon } from "./icons.js";

const pages = {
  overview: "Overview",
  path: "Learning Path",
  labs: "Lab setup",
  train: "Model training",
  projects: "Projects",
  tickets: "Practice tickets",
  knowledge: "Knowledge Base",
  stats: "Progress and Statistics",
};
const tracks = ["chart", "layers", "book", "cpu"];
const skills = [
  "Compare models, test hypotheses and publish a reproducible experiment.",
  "Train a network, trace its gradients and select a checkpoint.",
  "Retrieve evidence, evaluate citations and restrict agent actions.",
  "Size a private service, benchmark it and rehearse rollback.",
];

function actions(t, link) {
  if (!t.unlocked) return `<small>Locked · Requires ${t.requires}</small>`;
  const base = "ai/" + t.id;
  return `<div class="actions">${link(base, t.passed ? "Review lesson" : t.challenge ? "Start project" : "Start Lesson", "btn primary")}${link(base + "/assessment", t.passed ? "Review assessment" : "Attempt Assessment", "btn")}</div>`;
}
function labOptions(link) {
  return `<div class="ai-grid">
 <div class="card stack"><h2>Local CPU</h2><p>Download a lesson as Python. Inspect the code first. On Ubuntu or WSL2, open its directory and run the file.</p>
 <pre class="net-evidence">python3 --version
python3 allsafe-ai-1.py</pre><p>Use Python 3.10 or later. The examples use only the standard library. Edit the final call to change x.</p></div>
 <div class="card stack"><h2>Free cloud notebook</h2><p>Download the lesson notebook. Open <a href="https://colab.research.google.com/" target="_blank" rel="noopener">Google Colab</a> and select File → Upload notebook. Choose the CPU runtime. Run the first code cell, then edit the exercise cell.</p><p>Use synthetic examples only. Free quotas vary. Download your work before you disconnect.</p></div>
 <div class="card stack"><h2>G14 and Proxmox</h2><p>Check Task Manager → Performance for your GPU and dedicated memory. Compare free memory with the estimate in Topic 51. CPU practice works on every pathway.</p><p>Use an isolated Ubuntu guest. Verify host reservations first. Keep management and VM 100 unchanged.</p>${link("inventory", "Map your lab")}</div>
 <div class="card stack"><h2>Optional hosted comparison</h2><p>Estimate input, output and storage charges with current provider rates. Set a spending limit before a billable test. Use a synthetic prompt. Remove idle resources and verify billing afterward.</p><p>Assessments need no model provider. Never paste credentials into this app.</p></div></div>`;
}
function overview(groups, units, current, link, e) {
  const first = groups[0],
    last = groups.at(-1)[0];
  return `<section class="ai-hero stack">
 <div class="eyebrow">Allsafe · Applied AI lab</div>
 <h2>${current ? e(current.title) : "Pathway complete"}</h2>
 <p>${current ? e(current.objectives[0]) : "Review your project handovers and revisit experiments."}</p>
 <div class="ai-meter">${meter(units)}<span>${duration(remaining(units))} left</span></div>
 ${current ? actions(current, link) : link("ai/stats", "Review results", "btn")}
 </section>
 <div class="ai-flow">
 <section class="card stack"><div class="eyebrow">01 · Shared foundation</div><h2>From rules to trained models</h2>
 <p>Study 20 topics. Pass the queue triage project to unlock all four specializations.</p>
 ${meter(first)}${link("ai/path", "View all topics →")}</section>
 <div class="ai-junction">02 · Complete the branches in any order</div>
 <div class="ai-grid">${groups
   .slice(1, -1)
   .map((group, i) => {
     const next = group.find((t) => !t.passed) || group[0];
     return `<section class="card stack"><h3>${icon(tracks[i])} ${e(group[0].domains[0])}</h3><p>${skills[i]}</p>${meter(group)}
 ${next.unlocked ? link("ai/" + next.id, next.passed ? "Review branch" : "Continue branch →") : "<small>Locked · Pass INC-AI-001</small>"}</section>`;
   })
   .join("")}</div>
 <div class="ai-junction">03 · Enterprise capstone</div>
 <section class="card stack"><h2>${e(last.title)}</h2><p>Combine evaluation, deployment and incident response. Submit your findings as a private KMS draft.</p>${actions(last, link)}</section></div>`;
}

function learningPath(groups, link, e) {
  return groups
    .map(
      (
        group,
      ) => `<details class="stage" ${group.some((t) => t.unlocked && !t.passed) ? "open" : ""}><summary>${e(group[0].domains[0])} · ${group.filter((t) => t.passed).length}/${group.length}</summary>
 <ol class="rail">${group
   .map(
     (u, i) => `<li class="${u.unlocked ? "open" : ""}">
 ${!u.challenge && u.module !== group[i - 1]?.module ? `<h3>${e(u.module)}</h3>` : ""}
 <section class="card stack"><div class="inline"><span class="badge level-${u.stage}">${u.difficulty}</span>${u.status} · ${u.minutes} min · ${u.score}%</div><h3>${(u.challenge ? u.ticket : u.id) + " · "}${e(u.title)}</h3><p>${e(u.objectives[0])}</p>
 <small>${u.type} · CPU · ${u.requires}</small>${actions(u, link)}</section></li>`,
   )
   .join("")}</ol></details>`,
    )
    .join("");
}

function exportLab(d, notebook) {
  const name = "allsafe-ai-" + d.id;
  const body = notebook
    ? JSON.stringify(
        {
          nbformat: 4,
          nbformat_minor: 4,
          metadata: {
            kernelspec: {
              display_name: "Python 3",
              language: "python",
              name: "python3",
            },
          },
          cells: [
            {
              cell_type: "markdown",
              metadata: {},
              source: [
                `# ${d.title}\n\n${d.mission}\n\n${d.theory}\n\n${d.evidence}`,
              ],
            },
            {
              cell_type: "code",
              metadata: {},
              execution_count: null,
              outputs: [],
              source: [d.code],
            },
            {
              cell_type: "markdown",
              metadata: {},
              source: [d.extra + "\n\n" + d.reference],
            },
            {
              cell_type: "code",
              metadata: {},
              execution_count: null,
              outputs: [],
              source: [`for x in range(1, 6):\n    print(x, ${d.fn}(x))`],
            },
          ],
        },
        null,
        2,
      )
    : d.code + "\n";
  const a = document.createElement("a");
  a.download = name + (notebook ? ".ipynb" : ".py");
  a.href = URL.createObjectURL(
    new Blob([body], { type: notebook ? "application/json" : "text/plain" }),
  );
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

function experiment(root, d, e) {
  root.controller = new AbortController();
  const $ = (s) => root.querySelector(s);
  root.innerHTML = `<div class="ai-console stack"><div class="inline"><span class="badge">Synthetic data</span><small>Precomputed with Python · x = 1 through 5</small></div>
 <div class="ai-chain"><div>${e(d.control)}<b id="ai-x"></b></div><span>→</span><code>${e(d.fn)}(x)</code><span>→</span><div>${e(d.metric)}<b id="ai-y">?</b></div></div>
 <label>${e(d.control)} (x)<input type="range" min="1" max="5" step="1" value="2"></label>
 <form class="stack"><label>Predict the output<input type="text" inputmode="decimal" maxlength="32" required autocomplete="off"></label><div class="actions"><button class="primary">Check prediction</button><button type="button" id="reveal">Show output</button><button type="button" id="reset">Reset experiment</button></div></form>
 <output aria-live="polite"></output><div class="ai-plot"></div></div>`;
  const slider = $("input[type=range]"),
    input = $("input[type=text]"),
    seen = new Set();
  const max = Math.max(1, ...d.results.map((v) => Math.abs(Number(v))));
  function draw() {
    const x = +slider.value;
    $("#ai-x").textContent = x;
    $("#ai-y").textContent = seen.has(x) ? d.results[x - 1] : "?";
    $(".ai-plot").innerHTML = d.results
      .map(
        (v, i) =>
          `<button aria-label="Input ${i + 1}, output ${seen.has(i + 1) ? v : "hidden"}" aria-pressed="${x === i + 1}"><b>${seen.has(i + 1) ? v : "?"}</b><span style="height:${seen.has(i + 1) ? (Math.abs(Number(v)) / max) * 65 : 0}px"></span>x = ${i + 1}</button>`,
      )
      .join("");
    $(".ai-plot")
      .querySelectorAll("button")
      .forEach(
        (b, i) =>
          (b.onclick = () => {
            slider.value = i + 1;
            change();
            $(".ai-plot").children[i].focus({ preventScroll: true });
          }),
      );
  }
  function change() {
    input.value = "";
    $("output").textContent =
      "Select an input. Predict the result or reveal it to compare.";
    draw();
  }
  function show() {
    seen.add(+slider.value);
    draw();
    $("output").textContent =
      "Output · " + d.results[slider.value - 1] + ". " + d.verify;
  }
  $("form").onsubmit = (ev) => {
    ev.preventDefault();
    if (
      !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(input.value.trim()) ||
      Number(input.value) !== Number(d.results[slider.value - 1])
    ) {
      $("output").textContent = "Try again. " + d.verify;
      return;
    }
    show();
    $("output").textContent = "Correct. " + $("output").textContent;
  };
  slider.oninput = change;
  $("#reveal").onclick = show;
  $("#reset").onclick = () => {
    slider.value = 2;
    seen.clear();
    change();
  };
  change();
}

export async function aiPage(ui, id = "overview", mode) {
  const { app, model, api, heading, link, esc: e, panel } = ui;
  const units = model.ai,
    t = units.find((u) => String(u.id) === id);
  const groups = [...new Set(units.map((u) => u.domains[0]))].map((name) =>
    units.filter((u) => u.domains[0] === name),
  );
  const current = currentUnit(units);
  const page = Object.hasOwn(pages, id) ? id : t ? "path" : "overview";
  const nav = `<nav class="course-nav" aria-label="AI pathway">${Object.entries(
    pages,
  )
    .map(([k, v]) => link("ai/" + k, v, k === page ? "btn primary" : "btn"))
    .join("")}</nav>`;
  if (!t?.unlocked) {
    let body;
    if (page === "path")
      body =
        (t ? `<p role="alert">Locked · Pass ${e(t.requires)} first.</p>` : "") +
        learningPath(groups, link, e);
    else if (page === "tickets") body = serviceQueue(ui, "ai");
    else if (page === "stats") body = report(ui, "ai");
    else if (page === "labs")
      body = labOptions(link) + '<div class="ai-retrieval"></div>';
    else if (page === "train") body = '<div class="ai-training"></div>';
    else if (page === "projects")
      body = units
        .filter((u) => u.challenge)
        .map((u) =>
          panel(
            u.ticket + " · " + u.title,
            `<p>${e(u.objectives[1])}</p>${actions(u, link)}`,
          ),
        )
        .join("");
    else if (page === "knowledge")
      body =
        '<label>Search my AI articles<input id="ai-search" type="search" placeholder="Title or ticket ID"></label>' +
        panel(
          "AI articles",
          model.articles
            .filter((a) => a.mine && a.category.startsWith("AI / "))
            .map(
              (a) =>
                `<div class="list-row">${link("article/" + a.id, a.title)}<span>${e(a.status)}</span></div>`,
            )
            .join("") ||
            "<p>Pass a lesson or save a note to create your first draft.</p>",
        );
    else body = overview(groups, units, current, link, e);
    app.innerHTML =
      heading(
        pathways.ai.title,
        "60 topics · 4 specializations · 6 projects · No paid account required",
      ) +
      nav +
      `<div class="stack ai-course">${body}</div>`;
    if (page === "labs") retrieval(app.querySelector(".ai-retrieval"), e);
    if (page === "train") training(app.querySelector(".ai-training"));
    if (page === "knowledge") {
      const rows = [...app.querySelectorAll(".ai-course .list-row")];
      const input = app.querySelector("#ai-search");
      input.oninput = () => {
        const query = input.value.trim().toLowerCase();
        for (const row of rows)
          row.hidden = !row.textContent.toLowerCase().includes(query);
      };
    }
    return;
  }
  const base = "ai/" + t.id,
    d = await api(base);
  if (!ui.active()) return;
  d.track = "ai";
  d.compose = (kind, notes) =>
    Object.entries(d.sections)
      .map(([k, v]) => "## " + k + "\n" + v)
      .join("\n\n") +
    "\n\n## " +
    kind +
    "\n" +
    notes;
  const list = (xs) =>
    `<ol class="net-steps">${xs.map((s) => `<li>${e(s)}</li>`).join("")}</ol>`;
  app.innerHTML =
    link("ai/path", "← " + t.domains[0], "course-back") +
    heading(
      t.title,
      `${t.module} · ${t.minutes} min · ${t.difficulty}`,
      link(base + "/assessment", "Attempt Assessment", "btn primary"),
    ) +
    nav +
    `<article class="stack unit ai-course"><div class="inline"><span id="ai-status"></span><progress aria-label="Pathway progress" max="${units.length}"></progress></div>` +
    panel(
      "Mission briefing",
      `<p>${e(d.mission)}</p>${recordPanel(ui, t, d)}`,
    ) +
    panel(
      "Objectives and prerequisites",
      list(t.objectives) +
        `<p>${e(t.requires)} · ${e(t.equipment)}</p>${link("ai/labs", "Lab setup")}`,
    ) +
    panel("Theory", `<p>${e(d.theory)}</p>`) +
    panel(
      "Worked example",
      `<p>${e(d.evidence)}</p><pre class="net-evidence">${e(d.code)}</pre><div class="actions"><button id="save-python">Download Python</button><button id="save-notebook">Download notebook</button></div>`,
    ) +
    panel(
      "Guided experiment",
      list(d.steps) +
        `<div class="experiment"></div><p>${e(d.rollback)}</p>` +
        ([41, 45, 46, 47, 49, 50, 64, 66].includes(t.id)
          ? '<div class="ai-retrieval"></div>'
          : "") +
        ([
          8, 9, 10, 12, 13, 19, 21, 30, 33, 34, 57, 58, 59, 60, 61, 62, 63, 65,
          66,
        ].includes(t.id)
          ? link("ai/train", "Train a ticket classifier in your browser →")
          : ""),
    ) +
    panel(
      t.challenge ? "Project deliverables" : "Independent exercise",
      `<p>${e(d.extra)}</p><div id="hints"></div><button id="hint">Show next hint</button><h3>Lab self-check</h3>${d.checklist.map((v, i) => `<label class="answer-option"><input type="checkbox" data-check="${i + 1}" ${d.checks.includes(i + 1) ? "checked" : ""}>${e(v)}</label>`).join("")}
 <button id="ready" ${d.ready || d.attempted ? "hidden" : ""}>Ready for assessment</button>`,
    ) +
    panel(
      "Assessment",
      `<div tabindex="-1" id="assessment-start">${link(base, "Return to lesson")}<p>Check every answer. Pass with ${Math.ceil(d.total * 0.8)} of ${d.total} correct (at least 80%). Retry missed questions. You review your own project work.</p><details><summary>Review evidence and Python</summary><p>${e(d.mission)}</p><p>${e(d.theory)}</p><pre class="net-evidence">${e(d.code)}</pre></details></div>${d.questions.map((q, i) => question(q, i + 1, e)).join("")}<div class="quiz-score" role="status"></div><div id="review"></div>`,
    ) +
    panel(
      "Knowledge consolidation",
      `<p>${e(d.verify)}</p><a href="${e(d.reference)}" target="_blank" rel="noopener">Official reference · ${e(new URL(d.reference).pathname.split("/").slice(1, 3).join("/"))}</a><div id="notes"></div><div id="next"></div>`,
    ) +
    "</article>";
  const root = app.querySelector(".experiment");
  experiment(root, d, e);
  const evidence = app.querySelector(".ai-retrieval");
  if (evidence) retrieval(evidence, e);
  app.querySelector("#save-python").onclick = () => exportLab(d, false);
  app.querySelector("#save-notebook").onclick = () => exportLab(d, true);
  connectRecords(ui, t, d);
  return bindLesson(ui, t, d, root, mode === "assessment");
}
