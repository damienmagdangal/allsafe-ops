import { plan, bindInterview } from "./career.js";
import { icon } from "./icons.js";

const passes = (n, kind) => n + " " + kind + (n === 1 ? " pass" : " passes");
const date = (stamp) =>
  new Date(stamp).toLocaleDateString("en-PH", {
    month: "short", day: "numeric", year: "numeric", timeZone: "Asia/Manila",
  });

function watchHistory({ api, active, esc, link }, row, key) {
  const list = row.querySelector("ol");
  const status = row.querySelector("[role=status]");
  const more = row.querySelector("button");
  let cursor = null;
  async function load() {
    more.disabled = true;
    status.textContent = "Loading evidence…";
    try {
      const page = await api(
        "competencies/" + encodeURIComponent(key) + "/history" +
        (cursor === null ? "" : "?cursor=" + cursor),
      );
      if (!active()) return;
      const assessors = {
        course: "Course", worker: "Guest checks", historical: "Earlier guest",
        simulation: "Simulation", browser: "Browser exercise",
      };
      for (const event of page.items) {
        const li = document.createElement("li");
        const result = event.outcome === "unverified" ? "Unverified" :
          event.outcome === "passed" ? "Passed · L" + event.level : "Retry needed";
        li.innerHTML = `<div><strong>${esc(event.title)}</strong>
          <small>${date(event.at)} · ${assessors[event.assessor]} · ${esc(event.environment)} ·
          ${event.policy ? "Policy " + esc(event.policy) : "Unversioned"}</small></div>
          <div>${result}<small>${event.checks_passed}/${event.checks_total} skill checks ·
          ${event.score}% overall · ${event.hints} hint${event.hints === 1 ? "" : "s"}</small></div>`;
        list.append(li);
      }
      if (page.placements.length) {
        row.querySelector(".placement-recent").innerHTML = "<h3>Recent work samples</h3>" +
          page.placements.map((p) => `<p>${link("placements/review/" + p.id,
            date(p.finished) + " · " + p.state + " · L" + p.level + " · " + p.score + "/100")} · ${p.hints} hints</p>`).join("");
      }
      if (page.incidents.length) {
        row.querySelector(".mock-recent").innerHTML = "<h3>Recent incident practice</h3>" +
          page.incidents.map((p) => `<p>${link("incidents/" + p.id, p.number)} · ${date(p.closed)} · ${p.score}/100 ·
          ${p.independent ? "Independent simulation" : "Practice only"} · ${p.hints} hints</p>`).join("");
      }
      if (page.previous.length) {
        row.querySelector(".prior-passes").innerHTML = "<h3>Earlier course passes</h3>" +
          page.previous.map((p) => `<p>${date(p.at)} · ${esc(p.title)} · ${esc(p.track)}</p>`).join("");
      }
      cursor = page.cursor;
      status.textContent = list.children.length || page.previous.length || row.querySelector(".placement-recent").textContent || row.querySelector(".mock-recent").textContent
        ? "" : "No recorded evidence yet. Earlier course passes remain in your learning track.";
      more.hidden = cursor === null;
      more.textContent = "Show older results";
    } catch {
      status.textContent = "Could not load evidence.";
      more.hidden = false;
      more.textContent = "Try again";
    } finally {
      more.disabled = false;
    }
  }
  more.onclick = load;
  row.ontoggle = () => {
    if (row.open) {
      row.ontoggle = null;
      load();
    }
  };
}

export async function readiness(ui, role = "linux-admin") {
  const { app, api, esc, heading, link, model, active } = ui;
  const [profile, data] = await Promise.all([
    api(role === "all" ? "competencies" : "readiness/" + encodeURIComponent(role)),
    api("career").catch(() => null),
  ]);
  if (!active()) return;
  const { levels, roles, met, covered } = profile;
  // Use the existing overview snapshot. The server still checks each lab start.
  const readyLabs = new Set();
  if (model.worker_online && !model.paused && !model.killed && !model.reserved && model.quota < 4) {
    for (const lab of model.catalog) {
      if (lab.eligible && lab.providers.some((p) => model.providers[p] === "Ready"))
        readyLabs.add("scenario/" + lab.id);
    }
  }
  const skills = profile.skills.map((skill) =>
    skill.activity?.kind === "Guest lab" && !readyLabs.has(skill.activity.route) && skill.alternative
      ? { ...skill, activity: skill.alternative, alternative: skill.activity }
      : skill,
  );
  const total = skills.length;
  const due = (s) => ["Retry needed", "Review due", "Reassessment needed",
    "Assessment changed", "Evidence expired"].includes(s.status);
  const next = skills.find((s) => due(s) && s.activity) ||
    skills.find((s) => !s.current && !s.missing.length && s.activity?.kind === "Lesson") ||
    skills.find((s) => s.current === 1 && s.activity?.kind === "Guest lab") ||
    skills.find((s) => s.activity?.kind === "Lesson") ||
    skills.find((s) => !s.met && s.activity);
  const profiles = Object.entries({ ...roles, all: "All skills" });
  const tabs = profiles.map(([key, title]) =>
    `<a href="#readiness/${esc(key)}" ${role === key ? 'aria-current="page"' : ""}>${esc(title)}</a>`,
  ).join("");
  const options = profiles.map(([key, title]) =>
    `<option value="${esc(key)}" ${role === key ? "selected" : ""}>${esc(title)}</option>`,
  ).join("");
  const metric = (name, count, percent, unit) =>
    `<div><h2>${name}</h2><strong>${percent === null ? "—" : percent + "%"}</strong>
    <small>${count} of ${total} ${unit}</small></div>`;
  const action = (a) => a ? link(a.route, a.title, "evidence-link") : "No activity available";
  const limits = [
    "Browser practice only. No verified assessment is available yet.",
    "Course checks reach level 1. No graded guest lab covers this skill yet.",
    "Guest checks reach level 2 after the lab prerequisites are met.",
  ];
  const card = (s) => {
    const actionText = s.activity?.kind || "Next step";
    const level = s.current ? levels[s.current] : s.covered ? "No pass yet" : "No current pass";
    const marks = Array.from({ length: 5 }, (_, i) =>
      `<i class="${i < s.current ? "earned" : ""} ${i + 1 === s.target ? "target" : ""}"></i>`,
    ).join("");
    return `<details class="evidence-row">
      <summary>
        <span><strong>${esc(s.title)}</strong>
          <small>${s.completed}/${s.lessons} units complete · ${passes(s.practical, "guest")}</small></span>
        <span><span class="evidence-scale" aria-hidden="true">${marks}</span>
          <small>Level ${s.current}${s.target ? " · Target " + s.target : ""}</small></span>
        <span class="${due(s) ? "warn-text" : s.current ? "good-text" : "muted"}">
          ${esc(s.status)}<small>${esc(level)}</small></span>${icon("chevron", 17)}
      </summary>
      <div class="evidence-body">
        <div class="evidence-info">
          <div><h3>Current evidence</h3>
            <p>${passes(s.knowledge, "knowledge")} · Peak level ${s.level}</p>
            ${s.last_assessed ? "<p>Last assessment · " + date(s.last_assessed) + "</p>" : ""}
            ${s.due ? "<p>Review date · " + date(s.due) + "</p>" : ""}</div>
          <div><h3>Requirements</h3>
            ${s.target ? `<p>L${s.target} · ${esc(levels[s.target])}</p>` : ""}
            <p>${s.missing.length ? "Study first · " + esc(s.missing.join(", ")) :
              s.prerequisites.length ? "Prerequisites met" : "No prerequisites"}</p>
            <small>${s.placement ? "An independent work sample can reach L3. A delayed variant can reach L4." : limits[s.available_level]}</small></div>
          <div><h3>${esc(actionText)}</h3>${action(s.activity)}
            ${s.alternative ? `<small>${s.alternative.kind === "Guest lab" ? "Guest brief" : esc(s.alternative.kind)} ·
            ${link(s.alternative.route, s.alternative.title)}</small>` : ""}</div>
        </div>
        ${s.placement ? `<div class="actions">${link("placements/" + s.placement, "Open placement", "btn")}
          <span>${passes(s.placements, "work sample")}</span></div>` : ""}
        ${s.mock_attempts ? `<p>Simulation practice · ${s.mock_independent} of ${s.mock_attempts} reviews met the independent standard.
          These results do not raise your skill level.</p>` : ""}
        <h3>Evidence history</h3><div class="placement-recent"></div><div class="mock-recent"></div>
        <ol></ol><p class="muted" role="status"></p><button type="button" hidden>Show older results</button>
        <div class="prior-passes"></div>
      </div></details>`;
  };
  app.innerHTML = heading("Career readiness",
    "Track your progress toward independent work.",
    '<div class="actions">' + link("skills", "Skill map", "btn") +
    link("curriculum", "Explore pathways", "btn") +
    link("projects", "Portfolio projects", "btn") +
    link("placements", "Practical placements", "btn primary") + "</div>") +
    `<div class="readiness">
      <nav aria-label="Readiness profile">${tabs}</nav>
      <select class="evidence-profile" aria-label="Readiness profile">${options}</select>
      <section class="panel evidence-overview" aria-label="Evidence summary">
        ${profile.role ? metric("Role readiness", met, profile.readiness_percent, "targets met") : ""}
        ${metric("Coverage", covered, profile.coverage_percent, "skills assessed")}
        <div class="evidence-next">
          <h2>${icon("roadmap", 17)} ${next ? "Suggested " + next.activity.kind.toLowerCase() : "Next step"}</h2>
          ${next ? action(next.activity) + "<small>" + esc(next.title) + "</small>" : "No open requirements."}
        </div>
      </section>
      ${data ? plan(ui,data,skills,role,due,roles[role]) : '<p role="alert">Practice history is unavailable. Reload to try again.</p>'}
      <details class="evidence-guide">
        <summary>Roles require levels 3–4. How does placement evidence count?</summary>
        <p>Coverage counts current assessments, including failed attempts. Each target has equal weight. Server-graded courses reach level 1. A verified guest pass reaches level 2.
        Independent work samples reach level 3. A different variant after seven days can reach level 4. These results cover isolated tasks. Live guest operations need separate verification.
        These percentages measure evidence and do not predict employment.</p>
        <p>Past course completions stay in the unit counts. Historical guest results, browser SQL exercises and simulations earn no level.
        A guest pass requires all checks. The outlined segment marks your target.
        Review dates use Manila time.</p>
        <ol start="0">${levels.map((l) => "<li>" + esc(l) + "</li>").join("")}</ol>
      </details>
      <section class="panel evidence-matrix">
        <div class="panel-head"><h2>Competency matrix</h2>
          <div class="inline">
            <input type="search" placeholder="Find a skill" aria-label="Find a skill">
            <select aria-label="Filter evidence">
              <option value="all">All evidence</option>
              ${profile.role ? '<option value="gap">Unmet targets</option><option value="limit">Beyond catalog</option>' : ""}
              <option value="due">Needs review</option>
              <option value="missing">Unassessed</option>
              <option value="covered">Assessed</option>
            </select>
          </div>
        </div>
        <p class="empty-state" hidden>No skills match. Try another name or filter.</p>
        ${skills.map(card).join("")}
      </section>
    </div>`;
  app.querySelector(".evidence-profile").onchange = (event) => {
    location.hash = "readiness/" + event.target.value;
  };
  bindInterview(app);
  const rows = Array.from(app.querySelectorAll(".evidence-row"));
  rows.forEach((row, i) => watchHistory(ui, row, skills[i].key));
  const input = app.querySelector(".evidence-matrix input");
  const select = app.querySelector(".evidence-matrix select");
  function filter() {
    const value = input.value.trim().toLowerCase();
    rows.forEach((row, i) => {
      const s = skills[i];
      const matches = { all: true, gap: !s.met, limit: !s.met && s.available_level<s.target, due: due(s), missing: !s.covered, covered: s.covered };
      row.hidden = !matches[select.value] || !s.title.toLowerCase().includes(value);
    });
    app.querySelector(".evidence-matrix .empty-state").hidden = rows.some((r) => !r.hidden);
  }
  input.oninput = select.onchange = filter;
}
