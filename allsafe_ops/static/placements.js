import { icon } from "./icons.js";

const dates = new Intl.DateTimeFormat("en-PH", {
  timeZone: "Asia/Manila", month: "short", day: "numeric", year: "numeric",
  hour: "numeric", minute: "2-digit",
});
const date = (stamp) => dates.format(new Date(stamp));
const symbols = {
  pipeline: "terminal", accounts: "users", timers: "clock", boot: "server",
  permissions: "shield", services: "activity", capacity: "server",
  restore: "refresh", reconciliation: "database",
};
const dimensions = {
  execution: "Execution", troubleshooting: "Diagnosis", knowledge: "Verification",
  documentation: "Handover", safety: "Safety",
};

function assessmentLabel(item) {
  if (!item) return "New";
  return { active: "In progress", passed: "Passed · L" + item.level,
    failed: "Retry needed", surrendered: "Surrendered" }[item.state];
}

function catalog(ui, modules) {
  const { app, link, esc, heading } = ui;
  const completed = modules.filter((m) => m.latest?.state === "passed").length;
  app.innerHTML = heading("Practical placements",
    "Demonstrate a skill on a fresh work sample. You can start before completing the course.",
    link("readiness", "Career readiness", "btn")) +
    `<div class="placement stack">
      <section class="panel placement-intro">
        <div><h2>Choose your assessment</h2>
        <p>Start independently or take a guided exercise. Save a draft and resume later.
        These checks use synthetic data and need no running guest.</p></div>
        <div><strong>${completed} / ${modules.length}</strong><small>Latest attempts passed</small></div>
      </section>
      <div class="actions placement-filters">
        <label>Find a work sample<input type="search" placeholder="Title, skill or lesson"></label>
        <label>Latest attempt<select>
          <option value="all">All attempts</option><option value="new">New</option>
          <option value="active">In progress</option><option value="passed">Passed</option>
          <option value="failed">Failed</option><option value="surrendered">Surrendered</option>
        </select></label>
        <span role="status"></span>
      </div>
      <section class="panel">
        ${modules.map((m) => `<a class="placement-option" href="#placements/${m.slug}">
          <span class="placement-symbol">${icon(symbols[m.slug] || "server", 22)}</span>
          <span><strong>${esc(m.title)}</strong><small>${esc(m.objective)}</small></span>
          <span>${esc(m.difficulty)}<small>${m.minutes} min</small></span>
          <span class="placement-label">${assessmentLabel(m.latest)}</span>${icon("chevron",18)}
        </a>`).join("")}
      </section>
      <p class="muted">A verified guided pass earns level 2. An independent pass earns level 3.
      A different fault after the retest delay can earn level 4. Course unlocks stay unchanged.</p>
    </div>`;
  const filters = app.querySelector(".placement-filters");
  const query = filters.querySelector("input"), state = filters.querySelector("select");
  const rows = app.querySelectorAll(".placement-option");
  function filter() {
    let count = 0;
    rows.forEach((row,i) => {
      const m = modules[i];
      const keywords = [m.title, m.objective, m.skill.replaceAll(".", " "), ...m.lessons].join(" ");
      row.hidden = !keywords.toLowerCase().includes(query.value.trim().toLowerCase()) ||
        (state.value !== "all" && state.value !== (m.latest?.state || "new"));
      if (!row.hidden) count++;
    });
    filters.querySelector("[role=status]").textContent = count ?
      count + " of " + modules.length + " samples" : "No matches. Change the search or status.";
  }
  query.oninput = state.onchange = filter;
  filter();
}

function guide(ui, module) {
  const { model, link, esc } = ui;
  const lessons = module.lessons.map((path) => {
    const [track, number] = path.split("/");
    const unit = model[track].find((t) => t.id === Number(number));
    return unit?.unlocked ? link(path, unit.title, "btn")
      : link(track + "/path", (unit?.title || path) + " · Roadmap", "btn");
  });
  return `<details class="placement-guide">
    <summary>Study the mechanism and worked example</summary>
    <p>${esc(module.mechanism)}</p>
    <p class="placement-flow">${esc(module.flow)}</p>
    <h3>Worked example</h3><pre>${esc(module.example)}</pre>
    <p>${esc(module.interpretation)}</p>
    <h3>Guided exercise</h3><p>${esc(module.guided)}</p>
    <h3>Risk and recovery</h3><p>${esc(module.mistake)}</p>
    <a target="_blank" rel="noopener noreferrer" href="${esc(module.reference)}">Official documentation ↗</a>
    <div class="actions">${lessons.join("")}</div>
  </details>`;
}

function rubric(policy) {
  return `<details class="placement-guide"><summary>How the checks work</summary>
    <p>${Object.entries(dimensions).map(([key,title]) => title + " " + policy[key] + "%").join(" · ")}</p>
    <p>Score at least ${policy.threshold}/100 and pass every mandatory check.
    Identify the fault, meet the work order, verify the measured result, keep the change safe and record rollback.
    Include the asset and measurement in the handover. Add the rollback reference for full documentation credit.</p>
    <p>Hints cap the attempt at level 2. For level 4, start a new independent variant at least ${policy.retrieval_days} days
    after your latest independent pass and before day ${policy.freshness_days}. If you fail, earn a new independent pass first.
    The checks measure the submitted work sample.
    They cannot verify a live server or judge the quality of your prose.</p>
  </details>`;
}

async function brief(ui, module, policy) {
  const { app, api, esc, heading, link, active, notice } = ui;
  const open = module.latest?.state === "active";
  const history = await api("placements/history?module=" + module.slug);
  if (!active()) return;
  app.innerHTML = heading(module.title, module.objective, link("placements", "All placements", "btn")) +
    `<div class="placement stack">
      <div class="placement-columns">
        <section class="panel">
          <div class="panel-head"><h2>${icon(symbols[module.slug] || "server")} Client brief</h2>
          <span class="muted">${esc(module.difficulty)} · ${module.minutes} min</span></div>
          <div class="panel-body stack"><p>${esc(module.use)}</p>
          <h3>Before you start</h3><p>${esc(module.prerequisite)}</p>
          <h3>Portfolio deliverable</h3><p>${esc(module.deliverable)} Download a verified Markdown handover after passing.</p>
          ${guide(ui, module)}</div>
        </section>
        <section class="panel">
          <div class="panel-head"><h2>${open ? "Continue your work" : "Start a fresh variant"}</h2></div>
          <div class="panel-body stack">
          ${open ? link("placements/review/" + module.latest.id, "Resume attempt", "btn primary") :
            `<button class="primary" data-mode="independent">Start independently</button>
            <p>Use the evidence and test your own solution. No hints are shown.</p>
            <button data-mode="guided">Start guided exercise</button>
            <p>Begin with a hint. This attempt can earn up to level 2.</p>`}
          ${module.retest ? `<p>New attempts qualify for retesting from ${date(module.retest)} Manila time.</p>` : ""}
          ${rubric(policy)}
          </div>
        </section>
      </div>
      <section class="panel">
        <div class="panel-head"><h2>Attempt history</h2></div>
        <div class="panel-body">
          <div class="placement-history"></div>
          <button type="button" id="older-attempts" hidden>Older attempts</button>
        </div>
      </section>
    </div>`;
  const buttons = app.querySelectorAll("[data-mode]");
  for (const button of buttons) button.onclick = async () => {
    buttons.forEach((b) => b.disabled = true);
    try {
      const item = await api("placements/" + module.slug + "/start", "POST", { mode: button.dataset.mode });
      if (active()) location.hash = "placements/review/" + item.id;
    } catch (err) {
      if (active()) notice(err.message);
    } finally { buttons.forEach((b) => b.disabled = false); }
  };
  const older = app.querySelector("#older-attempts");
  function add(page) {
    const list = app.querySelector(".placement-history");
    list.insertAdjacentHTML("beforeend", page.items.map((item) =>
      link("placements/review/" + item.id, date(item.started) + " · " + assessmentLabel(item) +
        (item.score === null ? "" : " · " + item.score + "/100") + " · " + item.hints + " hints", "placement-attempt")
    ).join("") || '<p class="muted">Your first saved attempt will appear here.</p>');
    older.hidden = !page.cursor;
    older.onclick = async () => {
      older.disabled = true;
      try {
        const next = await api("placements/history?module=" + module.slug + "&before=" + page.cursor);
        if (active()) add(next);
      } catch (e) { if (active()) notice(e.message); }
      finally { older.disabled = false; }
    };
  }
  add(history);
}

function review(ui, module, item) {
  const { app, esc, heading, link } = ui;
  const r = item.result;
  const status = assessmentLabel(item);
  const feedback = item.state === "surrendered" ? "Review the solution. This attempt earned no proficiency." :
    item.state === "failed" ? "Review the failed checks before starting a different variant." :
    item.hints ? "You passed with guidance. Start a fresh independent attempt when ready." :
    "Independent work sample verified. This result covers the isolated task.";
  app.innerHTML = heading(module.title, feedback, link("placements/" + module.slug, "Back to brief", "btn")) +
    `<div class="placement stack">
      <section class="panel placement-intro">
        <div><h2>${status}</h2><p>${date(item.finished)} · ${item.hints} hints · Policy ${esc(item.policy.version)}</p></div>
        <div><strong>${r.score} / 100</strong><small>Technical score</small></div>
      </section>
      <div class="placement-columns">
        <section class="panel"><div class="panel-head"><h2>Assessment checks</h2></div>
          <div class="panel-body stack">
          ${Object.entries(r.marks || {}).map(([k, v]) => `<div class="placement-mark"><span>${dimensions[k]}</span><progress aria-label="${dimensions[k]}" value="${v}" max="100"></progress><span>${v * item.policy[k] / 100} / ${item.policy[k]}</span></div>`).join("")}
          ${Object.entries(r.checks || {}).map(([key, pass]) => `<div class="placement-check"><span class="${pass ? "good-text" : "warn-text"}">${pass ? "Pass" : "Retry"}</span>${esc(key)}</div>`).join("")}
          ${r.observation ? `<h3>Your measured result</h3><pre>${esc(r.observation)}</pre>` : ""}
          ${rubric(item.policy)}</div>
        </section>
        <section class="panel"><div class="panel-head"><h2>Reference resolution</h2></div>
        <div class="panel-body stack">
          <p>${esc(r.task?.brief)}</p><p>${esc(r.explanation)}</p>
          ${r.reference ? `<p>Finding · ${esc(r.finding)}</p><pre>${esc(r.reference)}</pre>
          <h3>Verification</h3><pre>${esc(r.expected)}</pre>
          <p>Reference measurement · ${esc(r.measurement)}<br>Rollback · ${esc(r.fallback)}</p>
          <p class="muted">Other valid repairs can produce different measurements.</p>` : ""}
        </div></section>
      </div>
      <div class="actions">
        ${item.state === "passed" ? `<a class="btn primary" href="/api/placements/${item.id}/handover">Download handover</a>` : ""}
        ${link("readiness", "Career readiness", "btn")}${link("placements", "All placements", "btn")}
      </div>
    </div>`;
}

function attempt(ui, module, initial) {
  const { app, esc, heading, link, api, active } = ui;
  const task = initial.task;
  let item = initial;
  const input = (name, label) => `<label>${esc(label)}<input type="text" maxlength="100" name="${name}" value="${esc(item.draft[name])}" required></label>`;
  app.innerHTML = heading(module.title, "Isolated work sample · Use only synthetic data.", link("placements/" + module.slug, "Back to brief", "btn")) +
    `<form class="placement stack" autocomplete="off">
      <div class="placement-columns">
        <section class="panel">
          <div class="panel-head"><h2>${icon(symbols[module.slug] || "server")} ${esc(task.asset)}</h2><span class="placement-label" id="help-mode"></span></div>
          <div class="panel-body stack">
            <p>${esc(task.brief)}</p><h3>Evidence</h3><pre>${esc(task.evidence)}</pre>
            <div id="sample-help" aria-live="polite"></div>
            <div class="actions"><button type="button" data-task="hint">Request hint</button>
            <button type="button" data-task="surrender">Surrender</button></div>
            <p class="muted">A hint makes this a guided attempt. Surrender reveals the solution without awarding a level.</p>
          </div>
        </section>
        <section class="panel">
          <div class="panel-head"><h2>Change workspace</h2></div>
          <div class="panel-body stack">
            ${input("finding", task.diagnosis)}
            <label>Proposed change<textarea class="mono" name="work" rows="6" maxlength="1000" spellcheck="false" required>${esc(item.draft.work)}</textarea></label>
            <p>${esc(task.syntax)}</p>
            <div class="actions"><button type="button" data-task="preview">Test change</button>
            <button type="button" data-task="save">Save draft</button></div>
            <p class="muted">Tests start from the original sample and save your draft. No host commands run.</p>
            <pre id="sample-output" aria-live="polite" hidden></pre>
          </div>
        </section>
      </div>
      <section class="panel">
        <div class="panel-head"><h2>Client handover</h2></div>
        <div class="panel-body stack">
          <div class="placement-columns">${input("verification", task.verification)}${input("rollback",task.rollback)}</div>
          <label>Handover note<textarea name="handover" rows="3" maxlength="700" required>${esc(item.draft.handover)}</textarea></label>
          <p>Use at least five words. Include ${esc(task.asset)}, the measured number and the rollback reference.
          The checker verifies these facts. Your text stays in the draft until you finish. The export uses verified facts only.</p>
          ${rubric(item.policy)}
          <div class="actions"><button class="primary" type="submit">Submit for assessment</button>
          <span class="muted">Submission closes this variant. Save before leaving.</span></div>
        </div>
      </section>
      <div class="placement-status" role="status" aria-live="polite"></div>
    </form>`;
  const form = app.querySelector("form.placement");
  const status = form.querySelector(".placement-status");
  const output = form.querySelector("#sample-output");
  const controls = form.querySelectorAll("textarea, input, button");
  const update = () => {
    form.querySelector("#help-mode").textContent = item.hints ? "Guided · Level 2 maximum" : "Independent";
    form.querySelector("#sample-help").innerHTML = item.help.map((s, i) => `<p>Hint ${i+1} · ${esc(s)}</p>`).join("");
    form.querySelector('[data-task="hint"]').hidden = item.hints >= 2;
  };
  update();
  form.oninput = (e) => {
    if (e.target.name === "work") output.hidden = true;
    status.textContent = "Unsaved changes";
  };
  async function send(action) {
    if (action === "surrender" && !confirm("Close this variant and review the solution without earning a level?")) return;
    if (action === "hint" && !item.hints && !confirm("Requesting a hint limits this attempt to level 2. Continue?")) return;
    const draft = Object.fromEntries(new FormData(form));
    controls.forEach((c) => c.disabled = true);
    status.textContent = "Checking…";
    try {
      item = await api("placements/" + item.id + "/" + action, "POST", { revision: item.revision, draft });
      if (!active()) return;
      if (item.state !== "active") {
        review(ui, module, item);
        app.focus();
        window.scrollTo(0, 0);
        return;
      }
      if (action === "preview") {
        output.hidden = false;
        output.textContent = item.output;
      }
      update();
      status.textContent = "Draft saved";
    } catch (e) {
      if (active()) {
        status.textContent = e.message;
        ui.notice(e.message);
      }
    } finally {
      controls.forEach((c) => c.disabled = false);
    }
  }
  form.querySelectorAll("[data-task]").forEach((b) => b.onclick = () => send(b.dataset.task));
  form.onsubmit = (event) => { event.preventDefault(); send("submit"); };
}

export async function placements(ui, slug, id) {
  const { modules, policy } = await ui.api("placements");
  if (!ui.active()) return;
  if (!slug) return catalog(ui, modules);
  if (slug === "review" && /^[a-f0-9]{32}$/.test(id || "")) {
    const item = await ui.api("placements/" + id);
    if (!ui.active()) return;
    const module = modules.find((m) => m.slug === item.module);
    if (item.state === "active") return attempt(ui, module, item);
    return review(ui, module, item);
  }
  const module = modules.find((m) => m.slug === slug);
  if (!module) throw Error("Unknown work sample.");
  await brief(ui, module, policy);
}
