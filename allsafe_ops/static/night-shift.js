import { icon } from "./icons.js";
import { currentUnit, pathways } from "./network-records.js";
import { skyline } from "./skyline.js";

const tracks = ["linux", "network", "sql", "proxmox", "homelab"];
const names = ["Linux", "Network", "SQL", "Proxmox", "Homelab"];
const symbols = ["terminal", "network", "database", "cpu", "server"];

function current(c) {
  const i = c.history.length % c.cases.length;
  return { i, story: c.cases[i], track: tracks[i], a: c.active };
}
function strip(c) {
  const { i } = current(c);
  return `<ol class="shift-strip" aria-label="Case sequence">${c.cases.map((item, n) => `<li class="${i === n ? "now" : i > n ? "done" : ""}" ${i === n ? 'aria-current="step"' : ""}>${icon(i > n ? "check" : symbols[n], 17)}<span>${names[n]}</span></li>`).join("")}</ol>`;
}

export function banner({ campaign: c }, link) {
  if (!c.enabled) return "";
  const { i, story, a } = current(c);
  return `<section class="night-cover">${skyline()}<div class="night-copy">
  <div class="signal">Night Shift <span>/</span> Manila · Case 0${i + 1} of 05</div>
  <h2>${story.title}</h2>
  <p>${a?.resolved ? "Investigation complete. Check your assignment and prepare the handover." : a?.log.length ? a.log.at(-1).feedback : story.brief}</p>
  <div class="actions">${link("shift", a ? "Resume shift →" : c.history.length && !i ? "Replay campaign →" : "Open briefing →", "btn launch")}${link("skills", "Skill map", "btn glass")}</div>
  </div><span class="night-tag">ALLSAFE &nbsp; / &nbsp; SIMULATION</span></section>`;
}

export function shiftDesk(model, link) {
  const c = model.campaign,
    { story, a, i } = current(c);
  return c.enabled
    ? `<section class="dispatch"><div><div class="eyebrow">Night Shift · Simulation · 0${i + 1} / 05</div><h2>${story.title}</h2><p>${a?.resolved ? "Prepare handover" : a ? "Investigation in progress" : "Ready for briefing"} · ${story.lead} from Operations</p></div>${link("shift", a ? "Resume case" : "View case", "btn primary")}</section>`
    : "";
}

function review(entry, c, e, link, articles) {
  const status = articles.get(entry.draft);
  return `<div class="after-action stack">
  <div class="inline"><span class="badge info">${icon("shield", 15)} ${c.cases[entry.index].badge} · Simulation</span><small>${entry.minutes} simulated minutes</small></div>
  <h3>${c.cases[entry.index].title}</h3><p>${e(entry.takeaway)}</p>
  <ol class="shift-log">${entry.log.map((item) => `<li><strong>${e(item.decision)}</strong> · +${item.cost} min<p>${e(item.feedback)}</p></li>`).join("")}</ol>
  <p><strong>Your handover</strong> · ${e(entry.note)}</p>
  <div class="actions">${status ? link("article/" + entry.draft, status === "Draft" ? "Open KMS draft" : "Open KMS article", "btn") : "KMS draft removed"}${link(entry.track + "/" + entry.unit, "Review assignment", "btn")}</div></div>`;
}

export function nightShift({
  app,
  api,
  esc: e,
  heading,
  link,
  panel,
  model,
  active,
  notice,
}) {
  let c = model.campaign,
    busy = false;
  const articles = new Map(model.articles.map((a) => [a.id, a.status]));
  const $ = (s) => app.querySelector(s);
  async function act(action, fields = {}) {
    if (busy) return;
    busy = true;
    try {
      const result = await api("night-shift", "POST", {
        action,
        revision: c.revision,
        ...fields,
      });
      if (!active()) return;
      c = model.campaign = result;
      if (action === "handover") articles.set(c.history.at(-1).draft, "Draft");
      if (action === "disable" || action === "enable") {
        location.hash = "dashboard";
        return;
      }
      draw();
      const target =
        action === "handover" ? $(".after-action") : $("#shift-task");
      if (target) {
        target.tabIndex = -1;
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: "start" });
      }
    } catch (err) {
      notice(err.message);
    } finally {
      busy = false;
    }
  }
  function draw() {
    const { i, story, track, a } = current(c);
    const last = c.history.at(-1);
    const unit = a
      ? model[track].find((t) => t.id === a.unit)
      : model[track].find((t) => !t.passed) || model[track].at(-1);
    const passed = unit.passed;
    const person =
      story.lead === "Mara"
        ? "Mara Santos · Shift lead"
        : "Isaac Reyes · Infrastructure";
    const top = heading(
      "Night Shift",
      "Manila Operations · Fictional cases · No live changes",
      `<div class="actions">${link("skills", "Skill map", "btn")}<button id="pause-game">${c.enabled ? "Hide Night Shift" : "Enable Night Shift"}</button></div>`,
    );
    const archive = c.history.length
      ? panel(
          "Shift history",
          c.history
            .slice()
            .reverse()
            .map(
              (item) =>
                `<details><summary>${new Date(item.completed).toLocaleDateString("en-PH", { timeZone: "Asia/Manila" })} · ${c.cases[item.index].title} · ${item.minutes} min</summary>${review(item, c, e, link, articles)}</details>`,
            )
            .join(""),
        )
      : "";
    const brief = `<div class="operator"><span class="portrait">${story.lead === "Mara" ? "MS" : "IR"}</span><div><b>${person}</b><p>${story.brief}</p></div></div>`;
    let task;
    if (!a)
      task = `<p>Choose a lead and inspect the evidence. Each decision changes the next step or costs simulated time.</p><p>Pass the linked assessment and write a handover to earn the <strong>${story.badge}</strong> badge. There is no deadline.</p><button class="primary" id="start-case">Take case</button>`;
    else if (!a.resolved)
      task = `<div class="inline"><span class="badge info">${icon("clock", 15)} ${a.minutes} simulated min</span><span class="meta">${a.route === undefined ? "Initial evidence" : "Follow-up evidence"}</span></div>
      ${a.log.length ? `<p role="status" class="decision-result">${e(a.log.at(-1).feedback)} · +${a.log.at(-1).cost} min</p>` : ""}
      <pre class="net-evidence">${e(c.evidence)}</pre><h3>${a.route === undefined ? "What will you investigate first?" : "What will you recommend?"}</h3>
      ${c.choices.map((label, j) => `<button data-choice="${j}" class="shift-option"><span>${j ? "B" : "A"}</span>${e(label)}${icon("chevron")}</button>`).join("")}
      ${a.log.length ? `<details><summary>Decision log</summary>${a.log.map((r) => `<p>${e(r.decision)} · ${e(r.feedback)}</p>`).join("")}</details>` : ""}`;
    else
      task = `<p role="status" class="decision-result">${e(a.log.at(-1).feedback)} · ${a.minutes} simulated min</p>
      <details><summary>Review evidence and decisions</summary><pre class="net-evidence">${e(c.evidence)}</pre>
      ${a.log.map((r) => `<p>${e(r.decision)} · ${e(r.feedback)}</p>`).join("")}</details>
      ${
        passed
          ? `<form id="shift-note" class="stack"><label>Handover · What changed, how did you verify it and who owns the next step?<textarea rows="4" maxlength="1500" required></textarea></label><small>Use synthetic details. Your note becomes a private KMS draft. You review this part yourself.</small><button class="primary">Submit handover</button></form>`
          : `<p>Pass the linked assignment before you hand over. Return here from the lesson when you finish.</p>${link(track + "/" + unit.id, "Continue assignment →", "btn primary")}`
      }`;
    const assignment = panel(
      "Shift assignment",
      `<div class="eyebrow">${names[i]} · ${unit.minutes} min</div><h3>${e(unit.title)}</h3><p>${e(unit.objectives[0])}</p>
      <p class="badge ${passed ? "info" : ""}">${passed ? "Assessment passed" : e(unit.status)}</p>
      <div>${link(track + "/" + unit.id, passed ? "Review assignment" : "Open lesson", "btn")}</div>
      <p class="meta">Each case pairs with your next available unit. The case and lesson use separate evidence.</p>`,
    );
    app.innerHTML =
      top +
      (!c.enabled
        ? panel(
            "Night Shift is hidden",
            "<p>You can still open every unlocked lesson. Enabling Night Shift restores your saved case.</p>",
          )
        : `<div class="stack night-content">${last && !a ? panel(last.index === 4 ? "Campaign complete · Shift debrief" : "Shift debrief", review(last, c, e, link, articles)) : ""}
      ${strip(c)}
      <div class="case-grid"><section class="panel" id="shift-task"><div class="case-heading">${skyline()}<div><div class="signal">Case 0${i + 1} / 05 · ${names[i]}</div><h2>${story.title}</h2></div></div>
      <div class="panel-body stack">${brief}${task}</div></section><aside class="stack">${assignment}${panel("Field tools", `<p>${link("inventory", "Trace a dependency")}</p><p>${link("desk", "Service Desk")}</p><p>${link("knowledge", "Knowledge Base")}</p>`)}</aside></div>${archive}</div>`);
    $("#pause-game").onclick = () => act(c.enabled ? "disable" : "enable");
    if ($("#start-case")) $("#start-case").onclick = () => act("start");
    app
      .querySelectorAll("[data-choice]")
      .forEach(
        (b) =>
          (b.onclick = () =>
            act("choose", { choice: Number(b.dataset.choice) })),
      );
    if ($("#shift-note"))
      $("#shift-note").onsubmit = (ev) => {
        ev.preventDefault();
        act("handover", {
          note: ev.currentTarget.querySelector("textarea").value,
        });
      };
  }
  draw();
}

export function skillMap({ app, model, link, heading, panel, esc: e }) {
  const c = model.campaign;
  const sections = [...tracks, "ai"]
    .map((k, i) => {
      const units = model[k],
        passed = units.filter((t) => t.passed),
        current = currentUnit(units);
      const modules = [
        ...new Set(units.filter((t) => !t.challenge).map((t) => t.module)),
      ];
      const groupsByTrack =
        k === "ai" ? [...new Set(units.map((t) => t.domains[0]))] : [1, 2, 3];
      const stages = groupsByTrack
        .map((groupName) => {
          const list = units.filter((t) =>
            k === "ai" ? t.domains[0] === groupName : t.stage === groupName,
          );
          const stage = list[0].stage;
          const groups = modules
            .map((name) =>
              list.filter((t) => !t.challenge && t.module === name),
            )
            .filter((g) => g.length);
          const challenge = list.find((t) => t.challenge);
          const nodes = [...groups, [challenge]]
            .map((group) => {
              const u = group.find((t) => !t.passed) || group[0];
              const count = group.filter((t) => t.passed).length;
              const status = !u.unlocked
                ? "Locked"
                : count === group.length
                  ? "Passed"
                  : count
                    ? "Developing"
                    : "Available";
              const label = u.challenge ? u.ticket : u.module;
              const body = `<span class="skill-icon">${icon(u.unlocked ? (status === "Passed" ? "check" : u.challenge ? "shield" : "layers") : "lock", 16)}</span><span>${e(label)}<small>${status} · ${count}/${group.length}</small></span>`;
              return u.unlocked
                ? `<a href="#${k}/${u.id}">${body}</a>`
                : `<div>${body}</div>`;
            })
            .join("");
          return `<div class="skill-line"><b class="level-${stage}">${list[0].difficulty}</b>${nodes}</div>`;
        })
        .join("");
      const missed = units
        .filter((t) => t.retries || t.first < t.attempted)
        .sort((a, b) => b.retries - a.retries)
        .slice(0, 3);
      return `<details class="panel skill-track" ${i === 0 ? "open" : ""}><summary>${icon(symbols[i] || "cpu")}${pathways[k].title}<span>${passed.length} / ${units.length}</span></summary>
    <div class="panel-body">${stages}<div class="actions">${link(k + "/" + (current?.id || "stats"), current ? "Continue pathway" : "Review progress", "btn primary")}${link(k + "/stats", "Statistics", "btn")}</div>
    ${missed.length ? `<p>Suggested review · ${missed.map((u) => link(k + "/" + u.id, u.title)).join(" · ")}</p>` : ""}</div></details>`;
    })
    .join("");
  const awards = c.enabled
    ? panel(
        "Night Shift badges",
        `<div class="shift-awards">${c.cases
          .map((item, i) => {
            const earned = c.history.some((h) => h.index === i);
            return `<div class="${earned ? "earned" : ""}">${icon(earned ? "shield" : "lock", 23)}<span>${item.badge}<small>${earned ? "Earned in simulation" : "Complete case 0" + (i + 1)}</small></span></div>`;
          })
          .join("")}</div>`,
      )
    : "";
  app.innerHTML =
    heading(
      "Skill map",
      "Each node shows passed assessments. Select a module to open its next available lesson.",
      link("shift", c.enabled ? "Night Shift" : "Enable story mode", "btn"),
    ) + `<div class="stack">${awards}${sections}</div>`;
}

export function deskFilter(app) {
  const root = app.querySelector("#practice-queue");
  const input = root.querySelector("input"),
    select = root.querySelector("select");
  function filter() {
    let total = 0;
    for (const group of root.querySelectorAll("[data-team]")) {
      let visible = 0;
      for (const row of group.querySelectorAll(".list-row")) {
        row.hidden =
          !!(select.value && select.value !== group.dataset.team) ||
          !row.textContent
            .toLowerCase()
            .includes(input.value.toLowerCase().trim());
        if (!row.hidden) visible++;
      }
      group.hidden = !visible;
      total += visible;
    }
    root.querySelector("output").textContent =
      total + " matching practice tickets";
  }
  input.oninput = select.onchange = filter;
  filter();
}
