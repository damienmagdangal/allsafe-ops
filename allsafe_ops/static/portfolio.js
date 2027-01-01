import { planner, bindPlanner } from "./proposal.js";
const title = s => s[0].toUpperCase() + s.slice(1);
const route = "portfolio/projects";
const state = p => p.completed ? "Completed" : p.revision ? "Draft" : "New";

async function catalog({app, api, esc, link, heading, active}) {
  const projects = await api(route);
  if (!active()) return;
  const done = projects.filter(p => p.state === "Completed").length;
  app.innerHTML = heading("Portfolio projects", done + " of " + projects.length + " completed · Fictional client assignments",
    link("readiness", "Career readiness", "btn")) +
    `<div class="portfolio stack">
      <div class="actions">
        <input type="search" placeholder="Search projects or skills" aria-label="Search projects">
        <select aria-label="Project status"><option>All projects</option><option>Draft</option><option>Completed</option><option>New</option></select>
      </div>
      <p class="muted">Use synthetic data in an isolated training environment. These self-reviews do not award competency levels.</p>
      <p class="empty-state" hidden>No projects match. Try another skill or status.</p>
      <div class="project-list">${projects.map((p,i) => `<article class="card stack">
        <div class="inline"><span class="muted">${String(i+1).padStart(2,"0")} · ${esc(p.client)}</span>
        <span class="badge ${p.state==="Completed"?"good":p.state==="Draft"?"info":""}">${p.state}</span></div>
        <h2>${link("projects/"+p.key, p.title)}</h2>
        <p>${esc(p.goal)}</p><small>${p.hours.join("–")} hours · ${esc(p.skills.join(" · "))}</small>
        ${p.state==="Completed" ? link("projects/preview/"+p.key,"Preview Markdown") : ""}
      </article>`).join("")}</div>
    </div>`;
  const search = app.querySelector(".portfolio input"), filter = app.querySelector(".portfolio select");
  const cards = [...app.querySelectorAll(".project-list article")];
  search.oninput = filter.onchange = () => {
    cards.forEach((card,i) => {
      card.hidden = !card.textContent.toLowerCase().includes(search.value.trim().toLowerCase()) ||
        (filter.selectedIndex > 0 && projects[i].state !== filter.value);
    });
    app.querySelector(".portfolio .empty-state").hidden = cards.some(c=> !c.hidden);
  };
}

async function preview({app, api, esc, link, heading, active}, incident, id) {
  const url = incident ? "portfolio/incidents/" : route + "/";
  const p = await api(url + encodeURIComponent(id) + "/preview");
  if (!active()) return;
  app.innerHTML = heading("Markdown preview", "Private download · Nothing is published",
    link((incident?"incidents/":"projects/")+id, incident?"Back to incident":"Back to project","btn")) +
    `<section class="portfolio card stack">
      <p>This summary uses approved descriptions and recorded results. Private notes, raw logs and identifiers are omitted.</p>
      <pre>${esc(p.markdown)}</pre>
      <label><input type="checkbox" id="review-export"> I reviewed this file for private data and accurate claims.</label>
      <div class="actions"><button type="button" class="btn primary" disabled>Download Markdown</button></div>
    </section>`;
  const check = app.querySelector("#review-export"), button = app.querySelector(".portfolio button");
  check.onchange = () => { button.disabled = !check.checked; };
  button.onclick = () => {
    if (!check.checked) return;
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([p.markdown], {type:"text/markdown;charset=utf-8"}));
    a.download = p.filename;
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href), 1000);
  };
}

export async function portfolio(ui, key, id) {
  if (!key) return catalog(ui);
  if (key==="case" || key==="preview") return preview(ui,key==="case",id);
  const {app, api, esc, heading, panel, link, active, notice} = ui;
  const url = route + "/" + encodeURIComponent(key);
  let project = await api(url);
  if (!active()) return;
  const b = project.brief, w = project.workbook;
  const box = (key, checked, text) => `<label><input type="checkbox" name="${key}" ${checked?"checked":""}> ${esc(text)}</label>`;
  const notes = (name,text) => `<label>${esc(text)}<textarea maxlength="1600" name="${name}">${esc(w[name])}</textarea></label>`;
  app.innerHTML = heading(b.title, b.client + " · " + b.hours.join("–") + " hours · " + project.skills.join(" · "),
    link("projects", "All projects", "btn")) + `<div class="portfolio stack">
    ${panel("Client brief", `<p>${esc(b.goal)}</p><p class="project-design">${esc(b.design)}</p>
      <p><strong>Constraint</strong> · ${esc(b.constraint)}</p>
      <p>Use only a paper model, isolated fixture or disposable training guest. Exclude family systems and personal data.</p>
      <h3>Independent assignment</h3><ol><li>${esc(b.build)}</li><li>${esc(b.challenge)}</li><li>${esc(b.handover)}</li></ol>
      <details><summary>GitHub README template</summary>
        <pre># ${esc(b.title)}
## Client need and exclusions
${esc(b.goal)}
## Design and trade-offs
${esc(b.design)}
## Reproduction
${esc(b.build)}
## Verification
${b.checks.map(c=>"- [ ] "+esc(c)).join("\n")}
## Recovery
${esc(b.challenge)}
## Handover and limitations
${esc(b.handover)}</pre></details>
      <details><summary>Zchown Labs episode outline</summary><ol><li>Open with this problem. ${esc(b.goal)}</li>
      <li>Draw the request or data path. Predict one failure.</li><li>${esc(b.challenge)}</li>
      <li>Show the before and after evidence. ${esc(b.checks[2])}</li>
      <li>Explain one lesson and a limit of the rehearsal.</li></ol></details>`)}
    ${panel("Scope and estimate",planner())}
    <form class="stack" id="workbook">
      ${panel("Private work log", `<p>Record synthetic evidence only. Save a draft before leaving. Notes stay out of exports.</p>
        <div class="project-pair"><label>Environment<select name="environment">${Object.entries(project.environments).map(([v,t])=>
          `<option value="${v}" ${v===w.environment?"selected":""}>${esc(t)}</option>`).join("")}</select></label>
          <label>Actual hours<input type="number" name="hours" min="0" max="500" value="${w.hours}"></label></div>
        ${notes("scope","Scope, exclusions, estimated cost, approval and change window")}
        <h3>Acceptance tests</h3>
        <p>Mark each check only after you observe the result in the selected environment.</p>
        ${b.checks.map((text,i)=>box("check"+i,w.checks[i],text)).join("")}`)}
      ${panel("Self-assessment", `<p>Score each area from 0 to 100. Use 0 for missing evidence, 50 for partial results and 100 for repeatable proof.</p>
        <p>All five areas need evidence. Meet ${project.threshold}/100 overall and 100 for safety. This exercise cannot verify a live deployment.</p>
        ${Object.entries(project.rubric).map(([k,text])=>`<div class="project-mark">
          <h3>${title(k)} · ${project.weights[k]}%</h3>
          ${notes(k,text)}
          <label>${title(k)} score<input name="mark-${k}" type="number" min="0" max="100" value="${w.marks[k]??""}"></label>
          </div>`).join("")}`)}
      ${panel("Handover review",`${box("safe",w.safe,"I checked isolation, recovery and cleanup. No safety issue remains.")}
        ${box("handover",w.handover,"I reviewed the README, test log and rollback instructions and rehearsed the client walkthrough.")}
        ${box("privacy",w.privacy,"I checked the project for credentials, private addresses, personal data and identifying details.")}
        <p class="muted">Saving a completed project as a draft reopens it and disables export.</p>
        <div class="actions"><button class="btn" value="draft">Save draft</button>
          <button class="btn primary" value="complete">Complete project</button></div>
        <p role="alert"></p>`)}
      <div class="card" role="status" id="work-state"></div>
    </form></div>`;
  const form = app.querySelector("#workbook"), status = app.querySelector("#work-state");
  bindPlanner(app.querySelector("#proposal"),form.elements.scope,b);
  const refresh = () => {
    const p = project;
    status.innerHTML = `<strong>${state(p)} · ${p.score===null?"Unscored":p.score+"/100"}</strong>
      ${p.completed?link("projects/preview/"+key,"Preview Markdown","btn primary") :
        p.missing.length ? "<ul>"+p.missing.map(m=>"<li>"+esc(m)+"</li>").join("")+"</ul>" : "<p>Ready for final review.</p>"}`;
  };
  refresh();
  form.oninput = () => { status.textContent="Unsaved changes"; };
  form.onsubmit = async event => {
    event.preventDefault();
    const data = new FormData(form);
    const complete = event.submitter?.value === "complete";
    const workbook = {environment:data.get("environment"), hours:Number(data.get("hours")), scope:data.get("scope"),
      checks:b.checks.map((_,i)=>data.has("check"+i)), marks:{}, safe:data.has("safe"),
      handover:data.has("handover"), privacy:data.has("privacy")};
    for (const k of Object.keys(project.rubric)) {
      workbook[k] = data.get(k);
      if (data.get("mark-"+k)!=="") workbook.marks[k] = Number(data.get("mark-"+k));
    }
    const error = form.querySelector("[role=alert]");
    error.textContent = "";
    for (const input of form.elements) input.disabled = true;
    try {
      project = await api(url, "PUT", {version:b.version, workbook, complete}, {"If-Match":'"'+project.revision+'"'});
      if (active()) {
        refresh();
        notice(complete?"Project completed":"Draft saved");
        status.scrollIntoView({block:"nearest"});
      }
    } catch(e) {
      if (active()) error.textContent=e.message;
    } finally {
      for (const input of form.elements) input.disabled=false;
    }
  };
}
