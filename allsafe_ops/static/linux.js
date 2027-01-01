import { remaining } from "./network.js";
import {
  meter,
  duration,
  serviceQueue,
  recordPanel,
  connectRecords,
} from "./network-records.js";
import { question, bindLesson } from "./lesson.js";
import { diagram } from "./diagram.js";
import { tools, terminal } from "./linux-tools.js";
import {
  stats,
  related,
  commandLibrary,
  compose,
  capstone,
  combined,
} from "./linux-records.js";

const tabs = {
  overview: "Overview",
  path: "Learning Path",
  labs: "Practice Labs",
  terminal: "Terminal Playground",
  assessments: "Assessments",
  challenges: "Practical Challenges",
  tickets: "Troubleshooting Tickets",
  maps: "System Architecture",
  commands: "Command Reference",
  knowledge: "Knowledge Base",
  stats: "Progress and Statistics",
};
const badge = (t) =>
  `<span class="badge level-${t.stage}">${["", "●", "◆", "▲"][t.stage]} ${t.difficulty}</span>`;
const label = (t) => (t.challenge ? t.ticket : "Topic " + t.id);
const list = (items, e) =>
  "<ul>" + items.map((x) => "<li>" + e(x) + "</li>").join("") + "</ul>";
const code = (x, e) => '<pre class="net-evidence">' + e(x) + "</pre>";
function actions(t, link) {
  const path = "linux/" + t.id;
  return t.unlocked
    ? `<div class="actions">${link(path, t.passed ? "Review lesson" : "Start Lesson", "btn")}${link(path + "/assessment", t.passed ? "Review assessment" : "Attempt Assessment", "btn primary")}</div>`
    : "";
}
export async function linuxPage(ui, id = "overview", mode) {
  const { app, api, model, esc: e, link, panel, heading, me } = ui;
  const units = model.linux,
    current = units.find((t) => !t.passed),
    unit = units.find((t) => String(t.id) === id);
  const page = Object.hasOwn(tabs, id) || id === "capstone" ? id : "path";
  const links =
    '<nav aria-label="Linux learning" class="course-nav">' +
    Object.entries(tabs)
      .map(([k, v]) =>
        link("linux/" + k, v, "btn " + (k === page ? "primary" : "ghost")),
      )
      .join("") +
    "</nav>";
  const nav = matchMedia("(max-width: 38rem)").matches
    ? '<details class="mobile-learning"><summary>Linux menu · ' +
      (tabs[page] || "Combined project") +
      "</summary>" +
      links +
      "</details>"
    : links;
  if (unit?.unlocked) {
    const data = await api("linux/" + id);
    // The shared lesson toolbar handles the mobile menu on lesson pages.
    if (ui.active()) return lesson(ui, unit, data, links, mode === "assessment");
    return;
  }
  const mins = remaining(units),
    forecast = `<p>${duration(mins)} remaining · ${me.weekly} hours per week · ${mins ? "Estimated finish " + new Date(Date.now() + Math.ceil((mins * 7) / 60 / me.weekly) * 86400000).toLocaleDateString() : "Completed"}</p>`;
  const row = (
    t,
  ) => `<li class="${t.unlocked ? "open" : ""}"><div class="card">${badge(t)} <span class="badge">${t.status}</span> · ${t.score}% · ${t.minutes} min<h3>${label(t)} · ${e(t.title)}</h3>
 <p>${e(t.objectives.join(" · "))}</p><small>Requires ${e(t.requires)} · ${e(t.equipment)} · ${t.type}</small>${actions(t, link)}</div></li>`;
  const rail = (group) =>
    '<ol class="rail">' + group.map(row).join("") + "</ol>";
  let body = "";
  if (page === "capstone") body = await combined(ui);
  else if (page === "overview") {
    body = `<div class="course-grid"><div class="stack">${panel("Your next assignment", meter(units) + forecast + (current ? badge(current) + "<h3>" + label(current) + " · " + e(current.title) + "</h3>" + actions(current, link) : "<p>Pathway complete</p>") + link("linux/path", "View Roadmap"))}
  ${panel(
    "Stages",
    [1, 2, 3]
      .map((n) => {
        const group = units.filter((t) => t.stage === n);
        return (
          "<h3>" +
          badge(group[0]) +
          " · " +
          [
            "",
            "L1 operations",
            "Infrastructure support",
            "Enterprise engineering",
          ][n] +
          "</h3>" +
          meter(group)
        );
      })
      .join(""),
  )}</div>
  <aside class="stack">${panel("Existing Linux labs", `<p>${model.completed.length} verified scenarios. Your guest lab results stay separate.</p>` + link("roadmap", "Analyst Development Program", "btn") + link("labs", "Infrastructure Lab", "btn"))}
  ${panel("Choose your environment", "<p>Use the browser for every assessment. Ubuntu Server 24.04 LTS is the default lab. Compare RHEL 9 where instructions differ.</p><p>WSL2 uses a managed kernel. LXC shares its host kernel. Use a disposable full VM for boot, disks and modules.</p><p>Keep VM 100, management links and home services unchanged.</p>")}
  ${capstone(ui)}</aside></div>`;
  } else if (page === "path") {
    body =
      (unit
        ? `<p role="alert" class="callout">${label(unit)} is locked. Pass ${unit.requires} first.</p>`
        : "") +
      forecast +
      [1, 2, 3]
        .map((n) => {
          const stage = units.filter((t) => t.stage === n),
            focus = current || units.at(-1);
          return `<details class="stage" ${n === focus.stage ? "open" : ""}><summary>Stage ${n} · ${badge(stage[0])} · ${stage.filter((t) => t.passed).length}/19</summary>
   ${[...new Set(stage.map((t) => t.module))]
     .map((name) => {
       const group = stage.filter((t) => t.module === name);
       return `<details class="module" ${group.includes(focus) ? "open" : ""}><summary>${e(name)} · ${group.filter((t) => t.passed).length}/${group.length}</summary>${rail(group)}</details>`;
     })
     .join("")}</details>`;
        })
        .join("");
  } else if (page === "tickets") body = serviceQueue(ui, "linux");
  else if (page === "stats") body = stats(ui) + capstone(ui);
  else if (page === "terminal")
    body = panel("Terminal Playground", '<div class="sandbox"></div>');
  else if (page === "maps")
    body = panel(
      tabs.maps,
      '<label>Component flow<select id="maps">' +
        units
          .filter((t) => t.unlocked)
          .map((t) => `<option value="${t.id}">${e(t.title)}</option>`)
          .join("") +
        '</select></label><div id="map"></div>',
    );
  else if (["knowledge", "commands"].includes(page))
    body = panel(tabs[page], '<div class="library"></div>');
  else
    body = panel(
      tabs[page],
      rail(
        units.filter(
          (t) =>
            page === "assessments" || t.challenge === (page === "challenges"),
        ),
      ),
    );
  if (!ui.active()) return;
  app.innerHTML =
    link("dashboard", "← Operations Center") +
    heading(
      "Linux System Administration",
      "Infrastructure Operations · " + (tabs[page] || "Combined project"),
      current
        ? link("linux/" + current.id, "Continue Learning", "btn primary")
        : "",
    ) +
    nav +
    '<div class="stack unit linux">' +
    body +
    "</div>";
  if (page === "terminal")
    return terminal(ui, app.querySelector(".sandbox"), 0);
  if (page === "knowledge" || page === "commands")
    return commandLibrary(ui, page);
  if (page === "maps") {
    const select = app.querySelector("#maps"),
      root = app.querySelector("#map");
    select.onchange = async () => {
      const id = select.value,
        d = await api("linux/" + id);
      if (ui.active() && select.value === id) diagram(root, d, e);
    };
    await select.onchange();
    return () => root.stopDiagram?.();
  }
}

function lesson(ui, t, d, nav, direct) {
  const { app, esc: e, link, panel, heading } = ui,
    path = "linux/" + t.id;
  const placement = {
    6: "pipeline", 9: "accounts", 10: "permissions", 14: "services",
    16: "timers", 23: "capacity", 24: "restore", 37: "boot",
  }[t.id];
  const commands = code(d.command, e);
  const shortcuts = d.commands
    .map(
      (c, i) =>
        `<div class="list-row"><div><code>${e(c.line)}</code><br><small>${e(c.risk)} · ${e(c.access)}</small></div><button data-copy="${i}" aria-label="Copy ${e(c.line)}">Copy</button></div>`,
    )
    .join("");
  const evidence = code(d.evidence, e);
  const steps =
    '<ol class="net-steps">' +
    d.steps.map((s) => "<li>" + e(s) + "</li>").join("") +
    "</ol>";
  const id = `<span class="eyebrow">${label(t)} · ${e(t.module)}</span>`;
  d.track = "linux";
  app.innerHTML =
    link("linux/path", "← Linux System Administration · Stage " + t.stage) +
    heading(
      t.title,
      t.minutes + " min · " + t.type,
      link(path + "/assessment", "Attempt Assessment", "btn primary"),
    ) +
    nav +
    '<article class="stack unit linux">' +
    id +
    `<div class="inline">${badge(t)} · <span id="linux-status">${t.status}</span> <progress aria-label="Pathway progress" max="57" value="${ui.model.linux.filter((x) => x.passed).length}"></progress></div>` +
    panel(
      "A · Mission briefing",
      "<p>" +
        e(d.mission) +
        "</p><p>Assignment · " +
        e(d.case.role) +
        " · " +
        e(d.ci) +
        "</p>",
    ) +
    panel("B · Learning objectives", list(t.objectives, e)) +
    panel(
      "C · Prerequisites",
      `<p>${e(t.requires)} · ${e(t.equipment)} · ${t.minutes} min</p><p>Simulation requires only a browser. For optional practice, use Ubuntu Server 24.04 LTS. Start with two virtual CPUs and 2 GiB RAM. Allow more for multi-service labs.</p>
 <p>${d.change ? "Use a lab administrator for system changes. Use an ordinary account for application tests." : "Use an ordinary account. Some logs and hardware details require authorized read access."}</p>`,
    ) +
    panel(
      "D · Theory",
      `<p>${e(d.theory)}</p><details><summary>Distribution and configuration notes</summary><p>${e(d.rhel)}</p><p>${e(d.files)}</p></details><p>Common mistake · ${e(d.mistake)}</p>`,
    ) +
    panel("E · Visual explanation", '<div class="diagram"></div>') +
    panel(
      "F · Worked example",
      evidence + "<p>" + e(d.interpretation) + "</p>",
    ) +
    panel(
      "G · Commands and configuration",
      `<span class="badge warn">${d.risk} · exercise</span>
 ${d.change ? `<p class="callout">Only use a disposable lab. Save a snapshot and confirm console access first. ${d.risk === "Potentially destructive" ? "Match the disposable target by serial, size and attachment. Stop if uncertain." : ""} Recovery · ${e(d.rollback)}</p>` : ""}
 ${commands}<details><summary>Command risks and individual copy controls</summary>${shortcuts}</details><div class="actions"><button id="copy-command">Copy commands</button><button id="bookmark">Bookmark commands</button></div><p>${e(d.interpretation)}</p><p>Files · ${e(d.files)}</p><p>${e(d.rhel)}</p><p>Expected result · ${e(d.verify)}</p>`,
    ) +
    panel(
      "H · Guided practical exercise",
      `<p>${e(t.objectives.join(" · "))}</p><p>Start with the example in F. Use the simulator or an isolated copy.</p>${steps}
 <div class="practice"></div><details class="shell" ${d.tool === "shell" || t.challenge ? "open" : ""}><summary>Simulated terminal · ${e(d.ci)}</summary><div class="sandbox"></div></details>
 <h3>Verify</h3><p>${e(d.verify)}</p><p>Check · ${e(d.mistake)}</p><h3>Cleanup and rollback</h3><p>${e(d.rollback)}</p>
 <h3>Hands-on laboratory self-check</h3><p>Record only work you performed. These checks do not affect grading.</p>${d.checklist.map((s, i) => `<label class="answer-option"><input type="checkbox" data-check="${i + 1}" ${d.checks.includes(i + 1) ? "checked" : ""}>${e(s)}</label>`).join("")}`,
    ) +
    panel(
      "I · Independent exercise",
      `<p>${e(d.independent)}</p><div id="hints"></div><button id="hint">Show next hint</button>
 ${placement ? link("placements/" + placement, "Open practical placement", "btn") : ""}
 <button id="ready" ${d.attempted || d.ready ? "hidden" : ""}>Ready for assessment</button>`,
    ) +
    panel("J · Enterprise ticket", recordPanel(ui, t, d)) +
    panel(
      "K · Assessment",
      `<div id="assessment-start" tabindex="-1">${link(path, "Return to lesson")}<p>Check every answer. Pass with at least 80% (${Math.ceil(d.total * 0.8)} of ${d.total}). Retry missed questions. Your correct answers stay saved.</p>
 <p>Use this simulated evidence. A pass does not verify your own lab.</p>${evidence}</div>
 ${d.questions.map((q, i) => question(q, i + 1, e)).join("")}<div class="quiz-score" role="status"></div><div id="review"></div>`,
    ) +
    panel(
      "L · Knowledge consolidation",
      `<p>${e(d.verify)}</p>${commands}<p>${e(d.files)}</p><p>Watch for · ${e(d.mistake)}</p>
 <details><summary>Troubleshooting checklist</summary>${steps}</details>
 <p><a target="_blank" rel="noopener noreferrer" href="${e(d.reference)}">Official reference · ${e(new URL(d.reference).hostname)}</a></p>
 ${related(ui, d)}<div id="sections"></div><div id="notes"></div><div id="next"></div>`,
    ) +
    "</article>";
  app.querySelectorAll("[data-copy]").forEach(
    (b) =>
      (b.onclick = async () => {
        try {
          await navigator.clipboard.writeText(d.commands[+b.dataset.copy].line);
          ui.notice("Command copied.");
        } catch {
          window
            .getSelection()
            .selectAllChildren(b.parentNode.querySelector("code"));
          ui.notice("Command selected. Use Copy.");
        }
      }),
  );
  if (direct)
    app.querySelector(".page-head a").onclick = (event) => {
      event.preventDefault();
      app.querySelector("#assessment-start").focus();
      app.querySelector("#assessment-start").scrollIntoView();
    };
  const root = app.querySelector(".diagram");
  root.controller = new AbortController();
  diagram(root, d, e);
  tools(ui, app.querySelector(".practice"), d);
  terminal(ui, app.querySelector(".sandbox"), d.id, d);
  compose(ui, d);
  connectRecords(ui, t, d);
  return bindLesson(ui, t, d, root, direct);
}
