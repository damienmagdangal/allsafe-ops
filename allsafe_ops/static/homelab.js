import { drill } from "./homelab-drills.js";
import { bindLesson, question } from "./lesson.js";
import { remaining } from "./network.js";
import {
  pathways,
  duration,
  meter,
  report,
  serviceQueue,
  connectRecords,
  recordPanel,
} from "./network-records.js";
import { icon } from "./icons.js";

function simulation(root, unit, e) {
  const [parameter, ...values] = unit.simulation;
  const labels = unit.diagram.split(" → ");
  root.innerHTML = `<p class="meta">Simulation · Example addresses and devices</p>
 <div class="lab-flow">${labels.map((v, i) => `${i ? '<span aria-hidden="true">→</span>' : ""}<span>${icon(i === 0 ? "terminal" : i === labels.length - 1 ? "server" : "network")}${e(v)}</span>`).join("")}</div>
 <pre class="net-evidence">${e(unit.evidence.split("; ").join("\n"))}</pre>
 <label>${e(parameter)}<select><option value="">Select a test</option>${values
   .slice(0, 3)
   .map((s, i) => `<option value="${i}">${e(s)}</option>`)
   .join("")}</select></label>
 <output aria-live="polite"></output><button type="button">Reset simulation</button>`;
  const select = root.querySelector("select"),
    out = root.querySelector("output");
  const seen = new Set();
  select.onchange = () => {
    if (!select.value) return;
    seen.add(Number(select.value));
    out.innerHTML = [...seen]
      .map((i) => `<p><b>${e(values[i])}</b> → ${e(values[i + 3])}</p>`)
      .join("");
  };
  root.querySelector("button").onclick = () => {
    seen.clear();
    select.value = "";
    out.textContent = "";
  };
}

export function addProjects(ui, track, id) {
  const { app, model, esc: e, link } = ui;
  const projects = model.projects.filter(
    (p) => p.source === track && (id ? p.parent === Number(id) : true),
  );
  if (!projects.length || (id && !app.querySelector(".unit"))) return;
  const box = document.createElement("section");
  box.className = "projects";
  box.innerHTML = `<div class="panel-head"><h3>Homelab practice</h3>${link("homelab", "Open Homelab Engineering")}</div><div class="panel-body">${projects.map((p) => `<details><summary>${e(p.title)}</summary><p>${e(p.extra)}</p><div class="sim"></div><p>Compare the outcomes. Record the safest choice and its verification in your runbook.</p>${link(track + "/" + p.parent, "Related lesson " + p.parent)} · <a href="${e(p.reference)}" target="_blank" rel="noopener">Official guide</a></details>`).join("")}</div>`;
  box.querySelectorAll(".sim").forEach((r, i) => simulation(r, projects[i], e));
  if (id) app.querySelector(".unit .quiz").closest(".panel").before(box);
  else app.append(box);
}
export async function homelabPage(ui, page, mode, track = "homelab") {
  const pve = track === "proxmox";
  const config = pathways[track];
  const { app, model, esc: e, link, heading, panel, api } = ui,
    units = model[track];
  const current = units.find((t) => !t.passed),
    t = units.find((u) => String(u.id) === page);
  const nav =
    `<nav class="course-nav" aria-label="${config.category}">` +
    [
      ["", "Overview"],
      ["/path", "Learning Path"],
      ["/tickets", "Practice tickets"],
      ["/knowledge", "Runbooks"],
      ["/stats", "Progress and Statistics"],
    ]
      .map(([k, v]) =>
        link(
          track + k,
          v,
          "btn" + (k === (page ? "/" + page : "") ? " primary" : ""),
        ),
      )
      .join("") +
    "</nav>";
  const actions = (u) =>
    u.unlocked
      ? `<div class="actions">${link(track + "/" + u.id, u.passed ? "Review lesson" : "Start Lesson", "btn primary")}${link(track + "/" + u.id + "/assessment", u.passed ? "Review assessment" : "Attempt Assessment", "btn")}</div>`
      : "";
  const top =
    heading(
      config.title,
      pve
        ? "VE 9.3 · Starting from 9.2 · 54 topics and 3 practical challenges"
        : "Lenovo M70q · Proxmox VE · 18 topics and 3 practical challenges",
    ) + nav;
  if (!t?.unlocked) {
    let body = "";
    if (page === "stats") body = report(ui, track);
    else if (page === "tickets") body = serviceQueue(ui, track);
    else if (page === "knowledge") {
      const notes = model.articles.filter((a) =>
        a.category.startsWith(config.category + " /"),
      );
      app.innerHTML =
        top +
        panel(
          config.category + " runbooks",
          '<label>Filter by title or ticket<input type="search"></label><div id="runbooks"></div>',
        );
      const input = app.querySelector("input");
      input.oninput = () => {
        const results = notes.filter((a) =>
          a.title.toLowerCase().includes(input.value.toLowerCase().trim()),
        );
        app.querySelector("#runbooks").innerHTML =
          results
            .map(
              (a) =>
                '<div class="list-row">' +
                link("article/" + a.id, a.title) +
                '<span class="badge">' +
                e(a.status) +
                "</span></div>",
            )
            .join("") ||
          (notes.length
            ? "No matching articles."
            : "Pass a topic to create your first runbook.");
      };
      input.oninput();
      return;
    } else {
      body = panel(
        "Learning path",
        meter(units) +
          (t
            ? `<p role="alert">Locked · Pass ${e(t.requires)} first.</p>`
            : "") +
          (current
            ? `<h3>${e(current.title)}</h3><p>${e(current.objectives[0])}</p>${actions(current)}`
            : link(track + "/stats", "Pathway complete · Review progress")),
      );
      if (!page || page === "overview") {
        const total = remaining(units);
        if (pve)
          body += panel(
            "One M70q · No upgrade required",
            `<p>Read the installed version first. The lessons use Proxmox VE 9.3 examples and explain differences for 9.2. Practice cluster and upgrade decisions in the browser.</p><p>${link("proxmox/1", "Check the host baseline")} · <a href="https://pve.proxmox.com/wiki/Roadmap" target="_blank" rel="noopener">Official release history</a></p>`,
          );
        body += panel(
          "Practice safely",
          `<p>Start with the browser simulation. Use disposable copies for optional hands-on work. Keep the management connection and household services available.</p><p>${duration(total)} remaining · ${ui.me.weekly} hours per week · No deadline</p><p>${link(track + "/path", "View Roadmap", "btn")}</p>`,
        );
        body +=
          '<div class="card-grid">' +
          [1, 2, 3]
            .map((stage) => {
              const group = units.filter((u) => u.stage === stage);
              const challenge = group.at(-1);
              return `<section class="card"><span class="badge level-${stage}">${challenge.difficulty}</span><h3>${e(challenge.title)}</h3><p>${e(challenge.objectives[0])}</p><div>${meter(group)}</div></section>`;
            })
            .join("") +
          "</div>";
      } else
        body += [1, 2, 3]
          .map((stage) => {
            const group = units.filter((u) => u.stage === stage);
            return `<details class="stage" ${stage === (current?.stage || 3) ? "open" : ""}><summary><span class="badge level-${stage}">${group[0].difficulty}</span> ${(pve ? ["Node and guest operations", "Storage, networking and recovery", "Reliability and automation"] : ["Foundation", "Service operations", "Infrastructure engineering"])[stage - 1]} · ${group.filter((u) => u.passed).length}/${group.length}</summary><ol class="rail">${group.map((u, i) => `<li class="${u.unlocked ? "open" : ""}">${u.module !== group[i - 1]?.module ? "<h3>" + e(u.module) + "</h3>" : ""}<div class="card"><span class="badge">${u.status}</span> · ${u.minutes} min · ${u.score}%<h3>${u.challenge ? u.ticket : u.id} · ${e(u.title)}</h3><p>${e(u.objectives[0])}</p><small>${u.id === 1 ? "" : "Requires "}${e(u.requires)} · ${e(u.equipment)}</small>${actions(u)}</div></li>`).join("")}</ol></details>`;
          })
          .join("");
    }
    app.innerHTML = top + '<div class="stack home-path">' + body + "</div>";
    return;
  }
  const d = await api(track + "/" + t.id);
  if (!ui.active()) return;
  d.track = track;
  d.compose = (kind, notes) =>
    Object.entries(d.sections)
      .map(([k, v]) => "## " + k + "\n\n" + v)
      .join("\n\n") +
    "\n\n## " +
    kind +
    "\n\n" +
    notes;
  const parent = model[d.source]?.find((u) => u.id === d.parent);
  const base = track + "/" + t.id;
  app.innerHTML =
    link(track + "/path", "← " + config.title) +
    heading(
      t.title,
      t.module + " · " + t.difficulty + " · " + t.minutes + " min",
      link(base + "/assessment", "Attempt Assessment", "btn primary"),
    ) +
    `<article class="unit stack"><div class="inline"><span id="${track}-status"></span><progress aria-label="Pathway progress" max="${units.length}"></progress></div>` +
    panel(
      "Mission briefing",
      `<p>${e(d.mission)}</p>${recordPanel(ui, t, d)}`,
    ) +
    panel(
      "How it works",
      `<p>${e(d.theory)}</p>${parent ? `<p>Related topic · ${parent.unlocked ? link(d.source + "/" + parent.id, parent.title) : e(parent.title) + " (locked)"}</p>` : ""}`,
    ) +
    panel(
      pve ? "Diagnostic console" : "Test the incident",
      pve
        ? '<div class="sim pve-console"></div>'
        : '<p>Compare the three options. Identify the result that meets the ticket requirements.</p><div class="sim"></div>',
    ) +
    (pve
      ? panel(
          "Worked example",
          `<pre class="net-evidence">${e(d.evidence)}</pre><p>${e(d.verify)}</p>`,
        )
      : "") +
    panel(
      "Guided exercise",
      `<p class="callout">${pve ? "<strong>" + e(d.scope) + ".</strong> " : ""}${d.scope === "Simulation only" ? "Use the supplied records. Leave the real host and its guests unchanged." : "Start with the simulation. For hands-on practice, use disposable guests or copies. Verify IDs, interfaces and free storage. Save a backup before changes. Keep VM 100, home Wi-Fi and management outside the test."}</p><ol class="net-steps">${d.steps.map((x) => "<li>" + e(x) + "</li>").join("")}</ol><h3>Verification</h3><p>${e(d.verify)}</p><h3>Rollback</h3><p>${e(d.rollback)}</p><details><summary>Hands-on self-check</summary>${d.checklist.map((x, i) => `<label class="answer-option"><input type="checkbox" data-check="${i + 1}" ${d.checks.includes(i + 1) ? "checked" : ""}>${e(x)}</label>`).join("")}</details>`,
    ) +
    panel(
      "Independent task",
      `<p>${e(d.extra)}</p><div id="hints"></div><button id="hint">Show next hint</button><button id="ready" ${d.ready || d.attempted ? "hidden" : ""}>Ready for assessment</button>`,
    ) +
    panel(
      "Assessment",
      `<div tabindex="-1" id="assessment-start">${link(base, "Return to lesson")}<p>Attempt every question. Pass with ${Math.ceil(d.total * 0.8)} of ${d.total} correct (at least 80%). Retry missed answers.</p><pre class="net-evidence">${e(d.evidence)}</pre></div>${d.questions.map((q, i) => question(q, i + 1, e)).join("")}<div class="quiz-score" role="status"></div><div id="review"></div>`,
    ) +
    panel(
      "Handover",
      `<p>${e(d.verify)}</p><a target="_blank" rel="noopener" href="${e(d.reference)}">Official documentation · ${new URL(d.reference).hostname}</a><div id="notes"></div><div id="next"></div>`,
    ) +
    "</article>";
  const map = app.querySelector(".sim");
  map.controller = new AbortController();
  const tools = pve ? await import("./proxmox.js") : null;
  if (!ui.active()) return;
  if (pve) tools.consoleLab(map, d, e);
  else simulation(map, d, e);
  if (t.challenge) {
    const root = document.createElement("div");
    map.after(root);
    drill(root, t.id, e, tools?.drills);
  }
  connectRecords(ui, t, d);
  return bindLesson(ui, t, d, map, mode === "assessment");
}
