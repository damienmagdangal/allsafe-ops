import { icon } from "./icons.js";
import { lessonPage } from "./lesson.js";
import {
  duration,
  meter,
  report,
  archive,
  serviceQueue,
} from "./network-records.js";

const sections = {
  overview: "Overview",
  path: "Learning Path",
  labs: "Practice Labs",
  assessments: "Assessments",
  challenges: "Practical Challenges",
  maps: "Network Topologies",
  knowledge: "Knowledge Base",
  stats: "Progress and Statistics",
};
const number = (t) => (t.challenge ? "Challenge " + t.stage : "Topic " + t.id);
export const remaining = (units) =>
  units.reduce(
    (sum, t) =>
      sum +
      (t.passed
        ? 0
        : Math.max(5, t.minutes - Math.floor((t.seconds || 0) / 60))),
    0,
  );
export function learningCards(model, ui) {
  const { esc, link } = ui;
  function card(route, symbol, title, summary, units, current, href, roadmap) {
    return `<section class="card learning-card"><div class="inline">
      <span class="icon-tile">${icon(symbol, 23)}</span><h2>${link(route, title)}</h2></div>
      <p>${summary}</p>${meter(units)}
      <small>${units.filter((t) => t.passed && !t.challenge).length} of 54 topics · ${units.filter((t) => t.passed && t.challenge).length} of 3 challenges</small>
      <small>Difficulty · ${current?.difficulty || "Completed"}</small>
      <p class="small">Estimated remaining time · ${duration(remaining(units))}</p>
      <p>Current · <strong>${esc(current?.title || "Complete")}</strong></p>
      <div class="actions">${link(href, "Continue Learning", "btn primary")}${link(roadmap, "View Roadmap", "btn")}</div></section>`;
  }
  const linux = model.linux,
    first = linux.find((t) => !t.passed);
  const net = model.network,
    next = net.find((t) => !t.passed);
  const sql = model.sql,
    unit = sql.find((x) => !x.passed);
  return `<div class="split learning">
    ${card("linux", "terminal", "Linux System Administration", "Administer Ubuntu servers. Recover services, manage storage and automate operations.", linux, first, first ? "linux/" + first.id : "linux/stats", "linux/path")}
    ${card("network", "network", "Network Administration", "Connect a homelab to enterprise operations. Complete 54 topics and three practical challenges.", net, next, next ? "network/" + next.id : "network/stats", "network/path")}
    <section class="card learning-card"><div class="inline"><span class="icon-tile">${icon("server", 23)}</span><h2>${link("sql", "SQL and Database Support")}</h2></div>
      <p>Investigate advertising reports, troubleshoot databases and practice application support.</p>
      ${meter(sql)}
      <small>${sql.filter((x) => x.passed && !x.challenge).length} of 54 topics · ${sql.filter((x) => x.passed && x.challenge).length} of 3 challenges</small>
      <small>${unit?.difficulty || "Completed"} · ${duration(remaining(sql))} remaining</small>
      <p>Current · <strong>${esc(unit?.title || "Complete")}</strong></p>
      <div class="actions">${link(unit ? "sql/" + unit.id : "sql/stats", "Continue Learning", "btn primary")}${link("sql/path", "View Roadmap", "btn")}</div>
      ${link("sql/prep", "CSlash Interview Preparation · 6 hours", "btn")}</section>
    </div>`;
}

const buyingNote = `<p>Use ₱2,000 as your switch budget. Check the current local price and hardware revision before buying.</p>
  <p>One example is the <strong>TP-Link TL-SG105E</strong>. It supports 802.1Q VLANs, tagged and untagged ports, and per-port PVIDs.</p>
  <p>TP-Link’s <a href="https://github.com/Code-Hauptwache/PCNA_SoSe_25_Lehmann/blob/5a6e67f27b22560cb2705210b7662a3277d80458/Exercise03/TL-SG108E_V2_UG.pdf" target="_blank" rel="noopener noreferrer">Gigabit Easy Smart Switch User Guide</a> covers the TL-SG105E in sections 7.3–7.4 (REV1.0.3, mirrored PDF). This revision keeps VLAN 1 fixed. Check the <a href="https://www.tp-link.com/ph/support/download/tl-sg105e/" target="_blank" rel="noopener noreferrer">manual for your hardware revision</a>.</p>
  <p>Budget separately for a compatible access point if needed.</p>`;

function stagePath(ui, current) {
  const { model, esc, link } = ui;
  return [1, 2, 3]
    .map((stage) => {
      const units = model.network.filter((t) => t.stage === stage);
      return `<details class="stage" ${stage === (current?.stage || 3) ? "open" : ""}>
      <summary>Stage ${stage} · ${units[0].difficulty} · ${units.filter((t) => t.passed).length}/19</summary>
      <ol class="rail">${units
        .map(
          (t, i) => `
      <li class="${t.unlocked ? "open" : ""}">
      ${units[i - 1]?.module !== t.module ? `<h3>${esc(t.module)}</h3>` : ""}
      <div class="card">
        <div class="inline"><span class="eyebrow">${number(t)} · ${t.difficulty}</span>
        <span class="badge ${t.passed ? "good" : t.unlocked ? "info" : ""}">${icon(t.passed ? "check" : t.unlocked ? "play" : "lock", 15)}${t.status}</span>
        ${t.score}% · ${t.minutes} min</div>
        <h3>${t.unlocked ? link("network/" + t.id, t.title) : esc(t.title)}</h3>
        <p>${esc(t.objectives.join(" · "))}</p>
        <p class="small">Requires ${esc(t.requires)} · ${esc(t.type)} · ${esc(t.equipment)}</p>
      </div></li>`,
        )
        .join("")}</ol></details>`;
    })
    .join("");
}

export function listUnits(ui, units) {
  return units
    .map(
      (
        t,
      ) => `<div class="list-row"><div><small>${number(t)} · ${ui.esc(t.type)}</small><br>
    ${t.unlocked ? ui.link("network/" + t.id, t.title) : ui.esc(t.title)}</div>
    <span class="badge">${t.status} · ${t.score}%</span></div>`,
    )
    .join("");
}

export async function networkPage(ui, id = "overview") {
  const { model, me, app, heading, panel, link, api, esc } = ui;
  const units = model.network,
    current = units.find((t) => !t.passed);
  const selected = units.find((t) => String(t.id) === id);
  const screen = Object.hasOwn(sections, id) ? id : "path";
  const nav = `<nav class="course-nav" aria-label="Network Administration">${Object.entries(
    sections,
  )
    .map(([key, title]) =>
      link(
        "network/" + key,
        title,
        "btn " + (key === screen ? "primary" : "ghost"),
      ),
    )
    .join("")}</nav>`;
  if (selected?.unlocked) {
    const data = await api("network/" + selected.id);
    if (ui.active()) return lessonPage(ui, selected, data, nav);
    return;
  }
  const minutes = remaining(units);
  const estimate = new Date(
    Date.now() + Math.ceil((7 * minutes) / (me.weekly * 60)) * 86400000,
  );
  const intro = heading(
    "Network Administration",
    "Infrastructure Operations · " + sections[screen],
    current
      ? link("network/" + current.id, "Continue Learning", "btn primary")
      : "",
  );
  const forecast = `<p>${duration(minutes)} remaining at ${me.weekly} hours per week.
    ${minutes ? "Estimated finish · " + estimate.toLocaleDateString() : "Pathway complete."}</p>
    <p class="small">Estimates use your remaining lessons and active study time. ${link("settings", "Change weekly hours")}</p>`;
  let body = "";
  if (screen === "path")
    body =
      (selected
        ? `<p class="callout warn" role="alert">${number(selected)} is locked. Pass ${esc(selected.requires)} first.</p>`
        : "") +
      forecast +
      stagePath(ui, current);
  else if (screen === "overview") {
    body = `<div class="course-grid"><div class="stack">${panel(
      "Pathway progress",
      meter(units) +
        forecast +
        `<p>${units.filter((t) => !t.challenge && t.passed).length}/54 topics · ${units.filter((t) => t.challenge && t.passed).length}/3 challenges</p>
      <p>${current ? "Up next · " + link("network/" + current.id, current.title) : "Final assessment passed."}</p>
      <p class="small">Scores measure answers to supplied evidence. Hands-on work uses separate self-checks.</p>`,
    )}
      ${panel(
        "Stages",
        [1, 2, 3]
          .map((n) => {
            const stage = units.filter((t) => t.stage === n);
            return `<h3>${n} · ${stage[0].difficulty}</h3>${meter(stage)}`;
          })
          .join("") +
          "<p>" +
          link("network/path", "View Roadmap") +
          "</p>",
      )}
      ${serviceQueue(ui)}
      </div><aside class="stack">${panel(
        "Lab boundary",
        `<p>Start with the browser simulation. No switch or cloud subscription is required.</p>
        <p>Verify the Lenovo ThinkCentre M70q Gen 4 NICs, bridges and pfSense VM 100 before any change.</p>
        <p>Keep the Huawei EG8041X6-10, home Wi-Fi and Proxmox management unchanged. Verify the spare Nokia G-1426G-A before assuming VLAN support.</p>`,
      )}
      ${panel("Switch buying note", buyingNote)}</aside></div>`;
  } else if (screen === "challenges")
    body = panel(
      "Practical challenges",
      listUnits(
        ui,
        units.filter((t) => t.challenge),
      ),
    );
  else if (screen === "labs")
    body = panel(
      "Guided labs",
      listUnits(
        ui,
        units.filter((t) => !t.challenge),
      ),
    );
  else if (screen === "assessments")
    body = panel("Fixed-answer assessments", listUnits(ui, units));
  else if (screen === "stats") body = report(ui) + (await archive(ui));
  else if (screen === "knowledge")
    body = panel(
      "Networking knowledge",
      '<label>Search networking articles<input id="net-search" type="search"></label><div id="net-results"></div>' +
        link("knowledge", "Open Allsafe Knowledge Base", "btn"),
    );
  else if (screen === "maps")
    body = panel(
      "Network Topologies",
      '<label>Example topology<select id="maps">' +
        units
          .filter((t) => t.unlocked)
          .map((t) => `<option value="${t.id}">${esc(t.title)}</option>`)
          .join("") +
        '</select></label><div id="map"></div>',
    );
  if (!ui.active()) return;
  app.innerHTML =
    link("dashboard", "← Operations Center", "course-back") +
    intro +
    nav +
    '<div class="stack">' +
    body +
    "</div>";
  if (screen === "maps") {
    const { diagram } = await import("./diagram.js");
    if (!ui.active()) return;
    const select = app.querySelector("#maps"),
      target = app.querySelector("#map");
    select.onchange = async () => {
      const id = select.value,
        data = await api("network/" + id);
      if (select.value === id) diagram(target, data, esc);
    };
    await select.onchange();
    return () => target.stopDiagram?.();
  }
  if (screen === "knowledge") {
    const search = app.querySelector("#net-search"),
      output = app.querySelector("#net-results");
    search.oninput = async () => {
      const term = search.value,
        data = await api("knowledge?q=" + encodeURIComponent(term));
      if (term === search.value)
        output.innerHTML =
          data.articles
            .filter((a) => a.category.startsWith("Network"))
            .map(
              (a) =>
                "<p>" +
                link("article/" + a.id, a.title) +
                " · " +
                esc(a.status) +
                "</p>",
            )
            .join("") || "No networking articles found.";
    };
    await search.oninput();
  }
}
