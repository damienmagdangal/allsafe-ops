import { icon } from "./icons.js";

const fields = {
  summary: ["Incident summary", "Service, window and current status"],
  impact: ["User impact", "Name the team, service and blocked operation"],
  timeline: ["Timeline", "Cite the failed request and successful retest in order, e.g. #12 then #20"],
  observations: ["Initial observations", "Expected and observed behavior"],
  hypotheses: ["Hypotheses investigated", "Which test separated possible causes"],
  evidence: ["Evidence collected", "Reference timeline entries by number and explain the results"],
  cause: ["Root cause", "Explain the mechanism and contributing factors"],
  resolution: ["Resolution steps", "Cite the change number and explain why"],
  verification: ["Verification performed", "Cite the successful client test. Explain access and persistence"],
  recovery: ["Recovery considerations", "Rollback trigger and method"],
  prevention: ["Preventive recommendations", "Cite a final monitoring or startup check. Name the action and owner"],
  lessons: ["Lessons learned", "What you will do differently"],
};
const fmt = new Intl.DateTimeFormat("en-PH", { timeZone: "Asia/Manila",
  month: "short", day: "numeric", year: "numeric", hour: "numeric", minute: "2-digit", second: "2-digit" });
const date = (stamp) => fmt.format(new Date(stamp));
const duration = (seconds) => Math.floor(seconds/60) + "m " + String(seconds%60).padStart(2, "0") + "s";
const label = (word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase().replaceAll("_", " ");
const status = (item) => label(["RECOVERY_REQUIRED","PAUSED_OFFLINE"].includes(item.state)
  ? item.state : item.outcome || item.state);

function infrastructure(ui, lab) {
  if (!lab) return "";
  const operator = lab.operator;
  let controls = "";
  if (operator && lab.health !== "stopped") {
    const action = operator.online ? "disconnect" : "reconnect";
    controls = `<div class="actions">
        <button type="button" data-lab="${action}">${operator.online ? "Simulate outage" : "Reconnect model"}</button>
        ${operator.online && operator.state === "RECOVERY_REQUIRED" ?
          '<button type="button" data-lab="recover">Verify and recover</button>' : ""}
        <span class="muted">Administrator · Guest ${ui.esc(operator.power)} · ${label(operator.state)}</span>
      </div>`;
  }
  return ui.panel("Proxmox rehearsal", `<div class="incident-row">
    <strong>${label(lab.health)} · ${lab.reserved ? "Reserved" : "No active lease"}</strong>
    <span class="muted">1 simulated guest · 2 vCPU · 2 GiB RAM · 16 GiB disk</span>
    </div><p>All operations run on synthetic data. The ${lab.minutes}-minute lease includes pauses and outages.</p>
    ${controls}`);
}

function leasePanel(ui, item) {
  const lease = item.lab;
  if (!lease) return "";
  const note = {
    ACTIVE: "The lease continues while you pause the ticket.",
    OFFLINE: "Access suspended. The active clock is paused. Refresh after the model reconnects.",
    RECOVERY_REQUIRED: "Access revoked. The slot stays reserved until an administrator verifies recovery.",
    RELEASED: "Clean baseline verified. The simulated guest is off and its lease has ended.",
  }[lease.state];
  return ui.panel("Proxmox rehearsal", `<p>${note}</p>
    <small>${label(lease.state)} · Lease deadline ${date(lease.expires)} Manila · No live connection</small>
    <details><summary>Recent lab operations</summary>${lease.actions.map(a =>
      `<div class="incident-entry">${ui.esc(label(a.operation))} · ${ui.esc(label(a.result))}<small>${date(a.at)}</small></div>`
    ).join("")}</details>`);
}
const button = (action, text, primary = false) =>
  `<button type="button" class="btn ${primary ? "primary" : ""}" data-operation="${action}">${text}</button>`;
const options = (items) => items.map((v) => `<option>${v}</option>`).join("");

const sourceName = {ollama:"Local Ollama", mock:"Test adapter", offline:"Offline rules"};
function preference(ai) {
  if (!ai) return "";
  return `<div class="incident-assistant">
    <label>Scenario selection<select name="selection" aria-describedby="selection-note">
      <option value="offline">Offline rules</option>
      <option value="local" ${ai.remaining ? "" : "disabled"}>${sourceName[ai.provider]} · One request</option>
    </select></label>
    <small id="selection-note">${ai.remaining} requests available today · The optional assistant uses recent difficulty, hint use and independent results.
      Full rotation also uses recent practice needs by area. It selects a reviewed variation and hint style. Offline rules take over if it fails.</small>
  </div>`;
}

function practice({panel,esc},item) {
  const c=item.coaching, ai=item.assistant;
  if (!c) return "";
  const question=`<div><h3>Reflection</h3><p>${esc(c.question)}</p></div>`;
  const exercise=`<div><h3>Next exercise</h3><p>${esc(c.exercise)}</p></div>`;
  return panel("Practice feedback",`<div class="incident-row incident-feedback" tabindex="-1">
      <strong>${esc(c.focus)}</strong>
      <span class="muted">${sourceName[c.source]}${c.recurring ? " · Recurring gap" : ""}</span>
    </div>
    <div class="incident-grid">${c.practice_first ? exercise+question : question+exercise}</div>
    <details><summary>Report checks</summary>
      <ul>${c.findings.map(line=>`<li>${esc(line)}</li>`).join("")}</ul>
      <small>Checks cover the structured diagnosis and documentation references. Review the technical explanation yourself.</small>
    </details>
    ${c.requested && c.source==="offline" ? '<p>Local analysis was unavailable. Offline guidance is shown.</p>' : ""}
    ${ai && !c.requested ? `<div class="incident-assistant">
      <button type="button" id="coach-review" ${ai.remaining ? "" : "disabled"}>Prioritize with ${sourceName[ai.provider]}</button>
      <small>One request · ${ai.remaining} available today. Only assessment indicators and gap counts go to the adapter.
        Your report text stays private. Your score is final.</small></div>` : ""}`);
}

async function queue(ui) {
  const {app, api, panel, esc, heading, active, notice} = ui;
  const [page, settings] = await Promise.all([api("incidents"), api("incidents/options")]);
  const lab = settings.rehearsal ? await api("lab/health") : null;
  if (!active()) return;
  const row = (item) => `<a class="incident-row" href="#incidents/${item.id}">
    <div><strong>${esc(item.number || "Preparation stopped")} · ${esc(item.ticket?.title || "No ticket issued")}</strong>
    <small>${date(item.created)} · ${label(item.difficulty)} · ${duration(item.elapsed)} · ${item.hints} hints</small></div>
    <span class="incident-status">${status(item)} ${icon("chevron",16)}</span></a>`;
  const current = page.items.find((item) => !item.closed);
  const create = settings.stopped ? "Emergency stop is active. Starts are disabled." :
    !settings.remaining ? "Daily mock limit reached. The allowance resets at midnight in Manila." :
    `<form id="new-incident">
      ${lab ? `<label>Environment<select name="mode"><option value="mock">Standard mock</option>
        <option value="pve_mock" ${lab.available ? "" : "disabled"}>Proxmox rehearsal</option></select></label>` : ""}
      <div class="incident-inputs">
      <label>Difficulty<select name="difficulty">
      <option value="random">Random</option>${Object.keys(settings.categories).map(k =>
        `<option value="${k}">${label(k)}</option>`).join("")}</select></label>
      <label>Category<select name="category"></select></label>
      <label>Active time limit<select name="minutes">
        <option value="">Untimed</option>${[15,30,45,60].map(n => `<option value="${n}">${n} minutes</option>`).join("")}
      </select></label></div>
      ${preference(settings.assistant)}
      <div class="actions"><button class="btn primary">Start incident</button>
      <span class="muted">The clock starts when you accept. Pause before leaving a timed ticket.</span></div>
    </form>`;
  const metrics = [
    [page.total, "Mock starts"], [page.resolved, "Resolved"], [page.unassisted, "Resolved without hints"],
    [page.independent, "Independent simulations"],
    [settings.remaining + " / " + settings.limit, "Starts left today"],
  ];
  app.innerHTML = heading("Incident Simulator", "Private mock queue · Synthetic data · No guest connection") +
    `<div class="incident stack">
    <section class="panel incident-kpis">${metrics.map(([n, title]) => `<div><strong>${n}</strong><small>${title}</small></div>`).join("")}</section>
    ${infrastructure(ui,lab)}
    ${current ? panel("Active incident", row(current)) : panel("New incident", create)}
    ${panel("Incident history", '<div id="closed-incidents"></div><button type="button" id="older-incidents" hidden>Older incidents</button>')}
    <p class="muted">Use diagnostic probes and bounded changes to investigate a mock service. Results measure the simulation only.
    They do not award a live competency level. Times use Manila time.</p></div>`;
  for (const b of app.querySelectorAll("[data-lab]")) b.onclick = async () => {
    const action = b.dataset.lab;
    if (!confirm(action === "recover" ? "Restore the simulated guest and close its held incident?" :
        "Change connectivity for the shared rehearsal, including any current learner?")) return;
    b.disabled = true;
    try {
      const {generation,revision} = lab.operator;
      const result = await api("admin/lab/actions","POST",{action,generation,revision});
      if (active()) {
        await queue(ui);
        if (action === "recover") notice(result.reserved ? "Verification failed. Reservation retained." : "Rehearsal recovered.");
      }
    } catch (error) { if (active()) notice(error.message); }
    finally { b.disabled = false; }
  };
  const form = app.querySelector("#new-incident");
  if (form) {
    const fill = () => {
      const d = form.elements.difficulty.value;
      const choices = d === "random" ? [...new Set(Object.values(settings.categories))] : [settings.categories[d]];
      form.elements.category.innerHTML = '<option value="">Original exercises</option>' +
        '<option value="rotation">Full rotation · 30 cases</option><option value="systems">System operations</option>' +
        '<option value="delivery">Service delivery</option><option value="data">Data operations</option>' +
        choices.map(k => `<option value="${k}">${label(k)}</option>`).join("");
    };
    form.elements.difficulty.onchange = fill;
    fill();
    let key, previous;
    form.onsubmit = async (event) => {
      event.preventDefault();
      const {difficulty,category,minutes,selection,mode="mock"} = Object.fromEntries(new FormData(form));
      const payload = { mode, difficulty, categories: category ? [category] : [], minutes: Number(minutes) || null };
      if (selection==="local") payload.use_ai=true;
      if (previous !== JSON.stringify(payload)) {
        key = Array.from(crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2,"0")).join("");
        previous = JSON.stringify(payload);
      }
      const start = form.querySelector("button");
      start.disabled = true;
      start.textContent = payload.use_ai ? "Preparing a local variation…" : "Checking baseline and symptoms…";
      try {
        const result = await api("incidents", "POST", payload, {"Idempotency-Key":key});
        if (active()) location.hash = "incidents/" + result.id;
      } catch (error) {
        if (active()) notice(error.message);
      } finally { start.disabled = false; start.textContent = "Start incident"; }
    };
  }
  const older = app.querySelector("#older-incidents");
  function append(data) {
    const list = app.querySelector("#closed-incidents");
    list.insertAdjacentHTML("beforeend",data.items.filter(x=>x.closed).map(row).join(""));
    if (!list.children.length) list.innerHTML = '<p class="muted">Closed tickets and private reviews will appear here.</p>';
    older.hidden = !data.cursor;
    older.onclick = async () => {
      older.disabled = true;
      try {
        const next = await api("incidents?before=" + data.cursor);
        if (active()) append(next);
      } catch (error) { if (active()) notice(error.message); }
      finally { older.disabled = false; }
    };
  }
  append(page);
}

function controls(item) {
  const actions = {
    PAUSED_OFFLINE: "",
    RECOVERY_REQUIRED: "",
    READY: button("accept","Accept ticket",true),
    IN_PROGRESS: button("pause","Pause") + button("surrender","Surrender"),
    PAUSED: button("resume","Resume investigation",true),
    INCONCLUSIVE: button("reassess","Reassess submission",true),
    ARCHIVED: "",
  };
  const done = (item.can_retry ? button("retry","Investigate again",true) : "") + button("finish","Finish and review");
  return (actions[item.state] ?? done) + (!item.closed && item.state!=="RECOVERY_REQUIRED" ? button("cancel","Cancel incident") : "");
}

function workbench({esc,panel}, item) {
  const hints = item.help.map((h,i)=> `<p><strong>Hint ${i+1}</strong> · ${esc(h)}</p>`).join("");
  return panel("Investigation", `<div class="stack">
    <p>Test the reported symptom. Compare the result with a healthy control. Attach observations to your report before changing a setting.</p>
    ${item.weights ? '<button type="button" id="plan-probe">Record hypothesis and planned test</button>' : ""}
    <div class="incident-probes">${Object.entries(item.probes).map(([k,v])=>
      `<button type="button" data-probe="${k}">${esc(v)}</button>`).join("")}</div>
    <h3>Mock configuration</h3>
    <p>Changes affect this ticket only. A runtime change disappears on restart.
    Public access is a critical safety violation. Preserve monitoring.</p>
    <div class="incident-inputs">
      <label>Setting<select id="mock-setting"><option value="">Choose setting</option>${options(Object.keys(item.controls))}</select></label>
      <label>New value<select id="mock-value"></select></label>
      <label>Scope<select id="mock-scope"><option value="saved">Persistent</option><option value="once">Runtime only</option></select></label>
    </div>
    <div class="actions">${button("change","Apply change")}${button("restart","Restart model")}</div>
    <div>${hints}${item.hints<5 ? button("hint","Request hint " + (item.hints+1) + " of 5") : ""}</div>
    </div>`);
}

function report(ui, report, edit) {
  return `<div class="incident-grid">${Object.entries(fields).map(([key,[title,example]])=>
    edit ? `<label>${title}<small>${example}</small><textarea name="${key}" maxlength="1400" rows="3">${ui.esc(report[key])}</textarea></label>` :
      `<div><strong>${title}</strong><p class="incident-report">${ui.esc(report[key] || "—")}</p></div>`).join("")}</div>`;
}

const mechanisms = {
  startup:"Startup activation", profile:"Application profile", owner:"Directory ownership",
  environment:"Environment source", backend:"Backend selection", app_port:"Worker port",
  library:"Runtime library", schedule:"Scheduled refresh", logging:"Audit destination",
  container:"Container lifecycle", volume:"Persistent volume", database:"Database endpoint",
  network:"Network attachment", dns:"Private DNS", tls:"Upstream TLS", capacity:"Storage headroom",
  dependency:"Unit dependency", archive:"Archive integrity", quota:"Resource budget",
  generation:"Data generation", image:"Release compatibility", pool:"Connection budget",
  references:"Record references", queue:"Message delivery",
  service: "Application unavailable", ports: "Listener and upstream disagree",
  paths: "Application and forwarded paths disagree", access: "Access policy",
  monitor: "Monitoring policy",
};
const tests = {runtime:"Runtime diagnostics",storage:"Storage checks",delivery:"Internal delivery",jobs:"Background jobs",request:"Client transaction",status:"Service and listener",proxy:"Proxy trace",
  local:"Local application",health:"Monitoring and control",visitor:"Guest access",boot:"Startup profile"};
const findings = [
  ["test","Planned diagnostic test",tests,"No test selected"],
  ["primary","Primary mechanism",mechanisms,"Unconfirmed"],
  ["effect","Initial client POST status",{"201":"201","403":"403","404":"404","502":"502","409":"409","500":"500","503":"503","504":"504","507":"507"},"Unknown"],
  ["contributor","Contributing fault",mechanisms,"None identified"],
];

function diagnosis(data, edit) {
  return `<div class="incident-grid">${findings.map(([key,title,choices,empty]) =>
    edit ? `<label>${title}<select name="${key}"><option value="">${empty}</option>
       ${Object.entries(choices).map(([k,v])=>`<option value="${k}" ${data?.[key]===k ? "selected" : ""}>${v}</option>`).join("")}
       </select></label>` : `<div><strong>${title}</strong><p>${choices[data?.[key]] || empty}</p></div>`).join("")}</div>`;
}

function scorecard({esc}, a) {
  const c = a.assessment;
  const lines = (items, title) => items.length ? `<strong>${title}</strong><ul>${items.map(x =>
    `<li>${esc(x)}</li>`).join("")}</ul>` : "";
  return `<section class="incident-grade" aria-label="Simulation assessment">
    <h3>${c.independent ? "Independent simulation" : "Independent credit withheld"}</h3>
    ${lines(c.gates,"Requirements to revisit")}
    <div class="incident-row"><strong>${c.score} / 100 · ${esc(c.band)}</strong>
    <span>${c.non_time}% excluding time</span></div>
    <p>${c.cause_supported ? "Diagnosis supported by observations" : "Diagnosis unverified"} ·
      ${a.hints ? "Assisted · Highest hint " + a.hints + " · First help at " + duration(c.first_hint_seconds) : "No in-app hints"} ·
      ${c.unassisted_submissions} unassisted submission${c.unassisted_submissions===1 ? "" : "s"}</p>
    <small>Open each row for evidence. Numbers refer to the activity timeline.</small>
    ${c.dimensions.map(d=>`<details><summary>
        <span>${esc(d.title)}</span><strong>${d.earned} / ${d.possible}</strong></summary>
        ${lines(d.evidence,"Recorded")}${lines(d.missing,"Missing or incomplete")}</details>`).join("")}
    <small>${esc(c.version)} · Simulation only. Scores use unrounded values.
      The checks cover structured findings and references. Review the written explanation separately.</small>
  </section>`;
}

function rubric({esc}, weights) {
  return `<details class="incident-policy"><summary>How the 100-point assessment works</summary>
    <p>${Object.entries(weights).map(([k,v])=>esc(k)+" "+v).join(" · ")}</p>
    <p>Reproduce the symptom. Compare a control. Write your hypothesis and select a planned test before running it.
    Cite the probes that distinguish each fault before you change its settings.</p>
    <p>Keep the change small. Preserve monitoring and access. Test the client and a negative or control case.
    Inspect startup settings or repeat the transaction. Reference activity numbers such as #12 in your report.</p>
    <p>Untimed practice earns all time points for safe restoration. Timed work earns full time points within the target
    and 60% up to 125% of the target. The active time limit still closes the ticket.</p>
    <p>Independent simulation requires a safe, durable repair without hints, a supported diagnosis,
    investigation and verification evidence, a change and client test cited in resolution and verification,
    and at least 80% excluding time. The full score stays private until final review.</p>
  </details>`;
}

function results(ui,item) {
  const {panel,esc,link} = ui;
  const attempts = item.attempts.map((a,i) => {
    const result = a.result;
    return panel("Submission " + (i+1), `<small>${date(a.submitted)} · ${duration(a.elapsed)} · ${a.hints} hints</small>
    ${result ? `<p><strong>${esc(result.reason)} · ${result.restoration} / 25 restoration points</strong></p>
      ${Object.entries(result.checks).map(([key,ok])=>`<p><span class="${ok ? "good-text" : "warn-text"}">${ok ? "Pass" : "Fail"}</span> · ${esc(key)}</p>`).join("")}
      ${a.assessment ? scorecard(ui,a) : `<p class="muted">${item.weights ?
        (item.closed ? "This incident closed without a final review. No scorecard was released." :
          "The full assessment is available only after final review and cleanup.") :
        "This earlier ticket has restoration checks only."}</p>`}` :
      "<p>Validation inconclusive. No points awarded. Wait for a stable model before reassessing.</p>"}
    <details><summary>Submitted report</summary>${a.diagnosis ? diagnosis(a.diagnosis,false) : ""}${report(ui,a.report,false)}</details>`);
  }).reverse().join("");
  const r=item.review;
  return (r ? panel("Incident debrief", `<h3>${esc(r.cause)}</h3><p>${esc(r.resolution)}</p>
    <p>Reference repair · ${r.reference.map(esc).join(" · ")}</p>
    <p>Compare this with your original hypothesis. ${link(r.followup,"Review related material")}</p>
    ${item.closed && item.attempts.at(-1)?.result ? link("projects/case/"+item.id,"Preview case study","btn") : ""}`) : "") + practice(ui,item) + attempts;
}

export async function incidents(ui,id) {
  if (!id) return queue(ui);
  if (!/^[a-f0-9]{32}$/.test(id)) throw Error("Unknown incident.");
  const {app,api,esc,panel,link,heading,notice,active} = ui;
  const url = "incidents/" + id;
  let item = await api(url), clock, busy=false, dirty=false;
  if (!active()) return;
  function render(message="") {
    clearInterval(clock);
    const t=item.ticket, live=item.state==="IN_PROGRESS";
    const intro=t ? panel(t.client + " · " + t.service, `<div class="incident-grid">
      <div><h3>Reported symptoms</h3><p>${esc(t.symptoms)} ${esc(t.observation)}</p><p>${esc(t.impact)}</p></div>
      <div><h3>Expected behavior</h3><p>${esc(t.expected)}</p><p>At intake · ${esc(t.monitoring)}</p></div>
      </div><small>${esc(t.environment)} · ${esc(t.priority)} · ${esc(t.severity)} · Assigned to ${esc(t.engineer)} · ${date(item.created)} Manila</small>`)
      : panel("No ticket issued", item.closed ? "Preparation stopped. Return to the queue for a fresh start." : "Preparation stopped before a ticket could be issued.");
    const timeline=panel("Activity and evidence", `${live && item.weights ? `<label>Attach to
      <select id="attach-field">${["evidence","timeline","resolution","verification","prevention"].map(k=>
        `<option value="${k}">${fields[k][0]}</option>`).join("")}</select></label>` : ""}<div class="incident-log" tabindex="0">
      ${[...item.history].reverse().map(event=>`<div class="incident-entry">${esc(event.event)}
      <small>#${event.revision} · ${date(event.at)} · ${duration(event.elapsed)} active</small>
      ${live && event.state==="IN_PROGRESS" ? `<button type="button" class="incident-attach" data-attach="${event.revision}">Attach #${event.revision} to report</button>` : ""}
      </div>`).join("")}</div>`);
    const draft=(live || item.offline_draft) ? panel("Resolution report", `<form id="mock-report">
      <p class="muted">Use synthetic information only. Enter a concise or detailed answer in each field.
      Save before leaving. Each action also saves your edits. Submission freezes this version.</p>
      <div class="actions">${button("save","Save draft")}<span id="draft-state" role="status">Saved on server</span></div>
      ${item.weights ? `<h3>Diagnostic findings</h3>
        <p>Record the planned test with your hypothesis before changing settings.
        Complete the diagnosis after investigation. Cite original probe numbers in Evidence collected.</p>
        ${diagnosis(item.diagnosis,true)}` : ""}
      ${report(ui,item.report,true)}<div class="actions">${live ? button("submit","Submit report",true) : ""}</div></form>`) :
      Object.values(item.report).some(Boolean) && JSON.stringify(item.report)!==JSON.stringify(item.attempts.at(-1)?.report) ?
        panel("Saved report", (item.diagnosis ? diagnosis(item.diagnosis,false) : "") + report(ui,item.report,false)) : "";
    app.innerHTML=heading(t?.title || "Incident preparation", "Mock training · " + (item.number || "Unassigned"),
      link("incidents","Incident queue","btn")) + `<div class="incident stack">
      <section class="panel incident-card">
        <div><h2 class="incident-status">${status(item)}${item.closed ? " · Archived" : ""}</h2>
        <small>${label(item.difficulty)} · ${item.hints} hints · <output id="mock-clock">${duration(item.elapsed)}</output>
        ${item.minutes ? " / " + item.minutes + " min" : " · Untimed"}
        ${item.target_minutes ? " · Resolution target " + item.target_minutes + " min" : ""}</small></div>
        ${item.scenario_source ? `<small>Scenario · ${sourceName[item.scenario_source]}${item.scenario_source==="offline" ? " · Local selection unavailable" : ""}</small>` : ""}
        <div class="actions">${controls(item)}</div>
      </section>${leasePanel(ui,item)}${intro}
      <div class="incident-message" role="status">${esc(message)}</div>
      ${item.weights && !item.closed ? rubric(ui,item.weights) : ""}
      ${results(ui,item)}
      ${live ? `<div class="incident-grid">${workbench(ui,item)}${timeline}</div>` : timeline}
      ${draft}</div>`;
    const coach=app.querySelector("#coach-review");
    if (coach) coach.onclick=async()=>{
      coach.disabled=true;
      coach.textContent="Checking the reviewed evidence…";
      try {
        await api(url+"/coach","POST",{},{"If-Match":'"'+item.revision+'"'});
        item=await api(url);
        if (active()) {
          render();
          const feedback=app.querySelector(".incident-feedback");
          feedback?.focus();
        }
      } catch (e) {
        if (active()) {
          notice(e.message);
          coach.disabled=false;
          coach.textContent="Retry local analysis";
        }
      }
    };
    if (live) {
      const plan=app.querySelector("#plan-probe");
      if (plan) plan.onclick=()=>app.querySelector('#mock-report select[name="test"]').focus();
      const setting=app.querySelector("#mock-setting");
      setting.onchange=()=>{
        const value=app.querySelector("#mock-value");
        value.innerHTML='<option value="">Choose value</option>'+options(item.controls[setting.value] || []);
        value.disabled=!setting.value;
      };
      setting.onchange();
    }
    if (live || item.offline_draft) {
      const form=app.querySelector("#mock-report");
      form.oninput=()=>{ dirty=true; app.querySelector("#draft-state").textContent="Unsaved changes"; };
      form.onsubmit=(e)=>e.preventDefault();
      for (const b of app.querySelectorAll("[data-attach]")) b.onclick=()=>{
        const event=item.history.find(e=>e.revision===Number(b.dataset.attach));
        const input=form.elements[app.querySelector("#attach-field")?.value || "evidence"];
        const next=[input.value,`#${event.revision} · ${date(event.at)} Manila · ${event.event}`].filter(Boolean).join("\n");
        if (next.length>input.maxLength) return notice("Shorten your evidence before attaching another entry.");
        input.value=next;
        input.dispatchEvent(new Event("input",{bubbles:true}));
        notice("Evidence added to your draft. Save before leaving.");
      };
    }
    if (live) {
      const started=Date.now();
      clock=setInterval(async ()=>{
        if (!active()) return clearInterval(clock);
        const seconds=item.elapsed+Math.floor((Date.now()-started)/1000);
        app.querySelector("#mock-clock").textContent=duration(seconds);
        if (!busy && item.minutes && seconds>=item.minutes*60) {
          clearInterval(clock);
          try { item=await api(url); if (active()) render("Time limit reached. Your last saved report is available."); }
          catch(e) { if (active()) notice(e.message); }
        }
      },1000);
    }
    for (const b of app.querySelectorAll("[data-operation],[data-probe]")) b.onclick=()=>send(b);
  }
  async function send(b) {
    if (busy) return;
    const op=b.dataset.operation || "probe";
    const prompt={
      surrender:"End the exercise and reveal the solution without resolution credit?",
      finish:"Close this submission and release the solution? You cannot retry this ticket.",
      cancel:"Cancel this incident and discard its model without revealing the solution?",
      hint:"Record assistance and reveal the next hint?",
      restart:"Reload saved settings and discard runtime changes?",
    }[op];
    if (prompt && !confirm(prompt)) return;
    const payload={action:op};
    if (op==="probe") payload.target=b.dataset.probe;
    if (op==="change") {
      payload.target=app.querySelector("#mock-setting").value;
      payload.value=app.querySelector("#mock-value").value;
      if (!payload.target || !payload.value) return notice("Choose the setting and new value first.");
      payload.persist=app.querySelector("#mock-scope").value==="saved";
    }
    if (dirty && item.revision>=400 && !["cancel","surrender"].includes(op))
      return notice("The edit limit has been reached. Keep a local copy of unsaved edits before closing this ticket.");
    const form=app.querySelector("#mock-report");
    const draft=form && Object.fromEntries(new FormData(form));
    if (draft && item.weights) {
      draft.diagnosis = {};
      for (const [k] of findings) {
        draft.diagnosis[k]=draft[k];
        delete draft[k];
      }
    }
    if (op==="submit") {
      const missing=Object.keys(fields).find(key=>!draft[key].trim());
      if (missing) {
        form.elements[missing].focus();
        return notice("Complete the field for " + fields[missing][0].toLowerCase() + ".");
      }
    }
    const inputs=app.querySelectorAll(".incident :is(button,textarea,select):enabled");
    busy=true;
    inputs.forEach(el=>el.disabled=true);
    const write=(path,method,data)=>api(url+path,method,data,{"If-Match":'"'+item.revision+'"'});
    try {
      if ((dirty && item.revision<400) || op==="save") {
        item=await write("/report","PUT",draft);
        if (item.closed || item.state==="RECOVERY_REQUIRED") {
          if (active()) render("Access ended before your edits could be saved.");
          return;
        }
        dirty=false;
        if (active()) app.querySelector("#draft-state").textContent="Saved on server";
      }
      if (!active()) return;
      if (op!=="save" && !item.closed) item=await write("/actions","POST",payload);
      if (!active()) return;
      const observation=item.state==="IN_PROGRESS" && ["probe","change","hint","restart"].includes(op);
      render(op==="save" ? "Draft saved" : observation && op==="hint" ? item.help.at(-1) :
        observation ? item.history.at(-1).event : "");
      if (op==="save") {
        notice("Draft saved");
        app.querySelector('[data-operation="save"]')?.focus({preventScroll:true});
      }
      else if (observation) {
        const evidence=item.history.at(-1).event;
        notice(op==="hint" ? item.help.at(-1) : evidence);
        app.querySelector(".incident-message").scrollIntoView({block:"nearest"});
      } else { app.focus(); window.scrollTo(0,0); }
    } catch(e) { if (active()) notice(e.message); }
    finally { busy=false; inputs.forEach(el=>el.disabled=false); }
  }
  render();
  return ()=>clearInterval(clock);
}
