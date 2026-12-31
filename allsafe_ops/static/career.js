// Each interview is a private rehearsal. No typed answer leaves this page.
const interviews = {
  "linux-admin": [
    "A service works until reboot. How would you isolate the failure without interrupting another service?",
    "Compare enabled and active state. Inspect boot logs and dependency order. Verify startup with a new client request.",
    "What would make you roll back the change before the next shift?",
  ],
  "application-support": [
    "Orders time out after a release. Both the proxy and database appear healthy. Where do you start?",
    "Trace one request across the proxy, app and database. Compare a healthy path and check pool waits before rollback.",
    "How would you check for duplicate orders after a retry?",
  ],
  "infrastructure-support": [
    "One restored guest cannot reach its storage service. A peer still works. How do you locate the boundary?",
    "Confirm guest identity, subnet and routes. Compare resolver and port tests with the peer. Check export permissions before writing.",
    "How would you prove that the guest mounted the intended volume?",
  ],
  "hosting-support": [
    "A migrated site presents the right page over HTTP and a different certificate over HTTPS. What do you compare?",
    "Check DNS answers, SNI, certificate chain and virtual host selection. Test both sites before a graceful reload.",
    "When would you reverse the cutover and how would you handle cached DNS?",
  ],
  "cloud-operations": [
    "A workload times out on one storage request and gets access denied on another. How do you separate the causes?",
    "Compare routing and endpoint policy with identity permissions. Use request IDs and service logs. Test the smallest scoped change.",
    "How will you cap cost and verify deletion after a restore drill?",
  ],
  "junior-devops": [
    "A release passed CI but staging serves an older version. How would you verify the release chain?",
    "Compare commit, artifact digest and running image. Check rollout health and cache behavior. Test one transaction before promotion.",
    "How does an incompatible database migration change your rollback plan?",
  ],
  "freelance-linux": [
    "A client requests email migration during a two-hour website move. What do you agree before proceeding?",
    "Confirm written scope, access, estimate and sign-off. Price the addition separately. Agree on a backup and a rollback deadline.",
    "How would you document exclusions and the end of maintenance support?",
  ],
  "infrastructure-security": [
    "You need to restrict administrator access remotely. How will you avoid locking out the support team?",
    "Arrange console recovery. Validate policy before applying it. Test permitted and denied paths in fresh sessions and retain audit evidence.",
    "What independent evidence confirms access policy survives a restart?",
  ],
};

const elapsed = seconds => seconds === null ? "—" : Math.floor(seconds/60) + "m " + Math.floor(seconds%60) + "s";
const ratio = (a,b) => b ? Math.round(100*a/b) + "% · " + a + "/" + b : "—";
const date = stamp => new Date(stamp).toLocaleDateString("en-PH",{timeZone:"Asia/Manila",dateStyle:"medium"});

function performance({link,esc},p) {
  const rows = [
    ["Independent resolution",ratio(p.independent,p.concluded)],
    ["First submission restored",ratio(p.first,p.concluded)],
    ["Supported diagnosis",ratio(p.diagnosed,p.assessed)],
    ["Used hints",ratio(p.assisted,p.attempted)],
  ];
  const time = (label,t) => `<p><strong>${label} · ${t.resolved} resolved</strong> · Median ${elapsed(t.median)}
    <small>Mean active time · ${Object.entries(t.averages).map(([k,v])=>k+" "+elapsed(v)).join(" · ")}</small></p>`;
  return `<details class="career-section"><summary>Incident performance · ${p.attempted} attempted · ${p.independent} independent</summary>
    <div class="stack">
    <p>All time · Simulations only · ${p.concluded} concluded · ${p.pending} pending · ${p.interrupted} excluded</p>
    <div class="career-numbers">${rows.map(([k,v])=>`<div><small>${k}</small><strong>${v}</strong></div>`).join("")}</div>
    <p>Concluded cases include ${p.surrendered} surrenders and ${p.expired} learner expirations.
    Cancellations, ungraded legacy reviews and rehearsal lease interruptions are excluded.
    Diagnosis uses the latest released assessment for each case. ${p.concluded-p.assessed} concluded cases lack one.</p>
    ${time("All",p.times.all)}${time("With hints",p.times.assisted)}${time("Without hints",p.times.unassisted)}
    <p>Median time to first hint · ${elapsed(p.first_hint)}
      <small>Highest hint used · ${p.hints.map((n,i)=>(i?"L"+i:"None")+" ("+n+")").join(" · ")}</small></p>
    <h3>Recurring gaps</h3>
    ${p.gaps.length ? p.gaps.map(g=>"<p>"+esc(g)+"</p>").join("") : "<p>No repeated gaps in released scores yet.</p>"}
    <p>Suggested incident · ${esc(p.recommended)} · ${link("incidents","Open incident queue")}</p>
    </div></details>`;
}

function interview({link,esc},role,name) {
  const drill = interviews[role];
  if (!drill) return "";
  return `<details class="career-section"><summary>Interview practice · ${esc(name)}</summary>
    <div class="stack"><p>${esc(drill[0])}</p>
    <label>Explain your first test, expected evidence and recovery plan in 90 seconds.
      <textarea id="rehearsal" maxlength="1800" placeholder="Practice notes disappear when you leave this page."></textarea></label>
    <div class="actions"><button class="btn" id="compare-interview" aria-controls="interview-review" aria-expanded="false" disabled>Compare reasoning</button>
      ${link("sql/prep","SQL interview course")}</div>
    <div hidden id="interview-review"><h3>Review your answer</h3><p>${esc(drill[1])}</p>
      <p><strong>Follow-up</strong> · ${esc(drill[2])}</p>
      <small>Repeat without notes. Name a result that would disprove your diagnosis. Practice earns no competency credit.</small></div>
    </div></details>`;
}

export function plan(ui,data,skills,role,due,roleTitle) {
  const {esc,link} = ui;
  const gaps = skills.filter(s=>s.target ? !s.met : !s.current);
  const safety = new Set(["linux.access.effective","linux.hardening","net.firewall","storage.restore"]);
  const priority = gaps.filter(s=>safety.has(s.key));
  const sample = [...priority,...gaps,...skills.filter(due)].find(s=>s.placement && !s.missing.length);
  const ready = data.projects.filter(p=>p.state==="Completed");
  const score = p => p.skills.reduce((n,k)=>n+(priority.some(s=>s.key===k)?3:gaps.some(s=>s.key===k)?2:skills.some(s=>s.key===k)?1:0),0);
  const picks = data.projects.filter(p=>p.state!=="Completed" && score(p)>0).sort((a,b)=>
    Number(b.state==="Draft")-Number(a.state==="Draft") || score(b)-score(a) || a.hours-b.hours);
  const p = picks[0];
  const weeks = p ? Math.ceil(p.hours/data.weekly) : 0;
  const last = skills.filter(s=>s.current && s.last_assessed).sort((a,b)=>b.last_assessed.localeCompare(a.last_assessed)).slice(0,3);
  const blocked = gaps.filter(s=>s.available_level<s.target);
  return `<div class="career-plan">
    <div><h3>Next client assignment</h3>
      ${p ? link("projects/"+p.key,p.title) +
        `<small>${p.state==="Draft"?"Continue draft":"Suggested practice"} · Allow ${weeks} ${weeks===1?"week":"weeks"} at ${data.weekly} h/week</small>`
        : link("projects","Review completed projects")}</div>
    <div><h3>Evidence gaps</h3>
      ${gaps.length} ${role==="all"?"without a current pass":"unmet targets"} · ${skills.filter(due).length} to review
      <small>${blocked.length ? blocked.length+" targets need assessment beyond the current catalog." : "Expand a skill to see its evidence."}</small>
      ${sample?link("placements/"+sample.placement,"Practice "+sample.title):""}
    </div></div>
    <div class="career-sections">
      ${performance(ui,data.practice)}
      <details class="career-section"><summary>Recent evidence and portfolio · ${ready.length} completed projects</summary>
      <div class="stack"><h3>Current skills by last assessment</h3>
      ${last.map(s=>`<p>${esc(s.title)} · L${s.current} · Peak L${s.level} · ${date(s.last_assessed)}</p>`).join("") || "No current passes yet."}
      <h3>Latest practical assessments</h3>
      ${data.recent.map(r=>link("placements/review/"+r.id,r.title+" · "+r.state+" · L"+r.level+" · "+date(r.finished))).join("") || "No closed work samples yet."}
      <h3>Self-reviewed projects</h3>
      ${ready.map(p=>link("projects/preview/"+p.key,p.title)).join("") || "Complete a project and its privacy review to prepare a download."}
      </div></details>
      ${interview(ui,role,roleTitle)}
    </div>`;
}

export function bindInterview(app) {
  const answer = app.querySelector("#rehearsal");
  if (!answer) return;
  const compare = app.querySelector("#compare-interview");
  const review = app.querySelector("#interview-review");
  answer.oninput = () => { compare.disabled = !answer.value.trim(); };
  compare.onclick = () => {
    review.hidden = !review.hidden;
    compare.textContent = review.hidden ? "Compare reasoning" : "Hide review";
    compare.setAttribute("aria-expanded",String(!review.hidden));
  };
}
