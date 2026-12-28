export const pathways = {
  ai: { title: "Artificial Intelligence", label: "AI", category: "AI" },
  proxmox: {
    title: "Proxmox VE Administration",
    label: "Proxmox VE",
    category: "Proxmox",
  },
  linux: {
    title: "Linux System Administration",
    label: "Linux",
    category: "Linux pathway",
  },
  network: {
    title: "Network Administration",
    label: "Network",
    category: "Network",
  },
  sql: {
    title: "SQL and Database Support",
    label: "SQL",
    category: "SQL pathway",
  },
  homelab: {
    title: "Homelab Engineering",
    label: "Homelab",
    category: "Homelab",
  },
};

// More than one branch can be open. Resume started work before a new topic.
export function currentUnit(units) {
  const open = units.filter((t) => t.unlocked && !t.passed);
  return open.find((t) => t.status !== "Available") || open[0];
}

export const duration = (minutes) =>
  Math.floor(minutes / 60) + "h " + (minutes % 60) + "m";
export function meter(units) {
  const done = units.filter((t) => t.passed).length;
  return `<div class="course-progress"><div class="inline"><strong>${Math.floor((100 * done) / units.length)}%</strong>
    ${done} of ${units.length} completed</div>
    <progress aria-label="Completed" max="${units.length}" value="${done}"></progress></div>`;
}

export function serviceQueue({ model, panel, link }, track = "network") {
  const rows = model[track]
    .filter((t) => t.unlocked && t.ticket)
    .map(
      (t) =>
        `<div class="list-row">${link(track + "/" + t.id, t.ticket + " · " + t.title)}<span class="badge">${t.record || "Open"}</span></div>`,
    );
  return panel(
    pathways[track].label + " practice tickets",
    rows.join("") +
      "<p class='small'>Simulated work uses no provider guest or daily ticket quota.</p>",
  );
}

export function report({ model, panel, link, esc }, track = "network") {
  const units = model[track];
  const sum = (k) => units.reduce((a, t) => a + t[k], 0);
  const next = units.find((t) => t.challenge && !t.passed);
  const revision = units.filter(
    (t) => t.retries || t.hints || t.attempted > t.first,
  );
  const groups = (k) =>
    [...new Set(units.map((t) => t[k]))]
      .map((name) => {
        const set = units.filter((t) => t[k] === name);
        return "<h3>" + esc(name) + "</h3>" + meter(set);
      })
      .join("");
  return (
    '<div class="course-grid"><div class="stack">' +
    panel(
      "Progress and Statistics",
      meter(units) +
        `<p>Visible lesson time · ${duration(Math.floor(sum("seconds") / 60))} ${sum("seconds") % 60}s</p>
    <p>First-attempt accuracy · ${sum("first")} / ${sum("attempted")} checked questions
      ${sum("attempted") ? "(" + Math.round((sum("first") * 100) / sum("attempted")) + "%)" : ""}</p>
    <p>${sum("retries")} retries · ${sum("hints")} distinct lesson and answer hints</p>
    <p>${next ? "Upcoming · " + esc(next.ticket + " · " + next.title) : pathways[track].title + " pathway complete"}</p>
    <p class="small">Assessment results do not certify live infrastructure skills.</p>`,
    ) +
    panel(
      "Recommended revision",
      revision
        .map(
          (t) =>
            `<p>${link(track + "/" + t.id, t.title)} · ${t.retries} retries · ${t.hints} hints</p>`,
        )
        .join("") || "No missed answers or hints yet.",
    ) +
    panel(
      "Assessment history",
      units
        .filter((t) => t.attempted)
        .map(
          (t) =>
            `<p>${link(track + "/" + t.id, t.title)} · first ${t.first_score === null ? "pending" : t.first_score + "%"} · current ${t.score}% · ${t.retries} retries · ${t.method ? esc(t.method) + " · " + t.assessment_seconds + " s · " : ""}${t.completed ? esc(t.completed.slice(0, 10)) : "In progress"}</p>`,
        )
        .join("") || "No answers checked.",
    ) +
    '</div><div class="stack">' +
    panel("By difficulty", groups("difficulty")) +
    panel("By module", groups("module")) +
    "</div></div>"
  );
}

export async function archive({ api, panel, esc: e }) {
  const rows = await api("network/archive");
  if (!rows.length) return "";
  return panel(
    "Previous nine-topic track",
    `<p>Earlier questions used a different sequence. These scores remain separate from the new assessments.</p>` +
      rows
        .map(
          (
            r,
          ) => `<details><summary>${e(r.title)} · ${r.score}% · ${r.passed ? "Passed" : "Open"}</summary>
    <pre>${e(r.evidence)}</pre>${r.steps.map((s) => "<p>" + e(s) + "</p>").join("")}
    ${r.answers.map((a) => `<p>${e(a.prompt)} · ${e(a.answer)} · ${a.correct ? "Correct" : "Missed"}</p>`).join("")}
    ${r.checks.map((s) => "<p>✓ " + e(s) + "</p>").join("")}</details>`,
        )
        .join(""),
  );
}

export function recordPanel({ esc: e }, t, d) {
  if (!t.ticket) return "";
  return `<details><summary>${e(t.ticket)} · ${d.case.priority} · Practice ticket</summary>
    ${
      d.case.details
        ? `<h3>${e(d.case.symptom)}</h3><p>${e(d.case.details)}</p><p>${e(d.case.timeline)}</p>
     <p>Close after recording the outcome, verification and handoff owner. Include the KMS record ID.</p>`
        : ""
    }
    <p>Impact · ${e(d.case.impact)}</p><p>Objectives · ${e(t.objectives.join(" · "))}</p>
    <p>Use the lesson diagram and worked evidence.</p><p>Acceptance · ${e(d.verify)}</p>
    <p>Escalation · ${e(d.case.escalate)}</p><p>Rollback · ${e(d.rollback)}</p>
    <label>Resolution notes and record IDs<textarea maxlength="8000" id="resolution">${e(d.record.notes)}</textarea></label>
    <label>Practice status<select id="case-state">${[
      "Investigating",
      "Escalated",
      "Resolved",
    ]
      .map(
        (v) =>
          `<option ${d.record.status === v ? "selected" : ""}>${v}</option>`,
      )
      .join("")}</select></label>
    <div class="actions"><button id="case-save">Save ticket</button><button id="to-board">Add to Workboard</button></div></details>`;
}

function markdown(t, d, kind, notes) {
  const fence = String.fromCharCode(96).repeat(3);
  const nodes = d.diagram.map((x) => x.split("~"));
  const lines = nodes.map(([name, role], i) => `  D${i}["${name} · ${role}"]`);
  d.edges.forEach(([a, b, edge]) => lines.push(`  D${a} ---|"${edge}"| D${b}`));
  const body = [
    "# " + t.title,
    `[Network lesson](#network/${t.id}) · ${t.ticket || t.module}`,
    "## " + kind,
    notes,
    "## Commands and configuration",
    fence + "text\n" + d.command + "\n" + fence,
    "## Simulated topology",
    fence + "mermaid\nflowchart TD\n" + lines.join("\n") + "\n" + fence,
    "## Example evidence",
    fence + "text\n" + d.evidence + "\n" + fence,
    "## Verification",
    d.verify,
    "## Rollback",
    d.rollback,
  ];
  if (kind === "Runbook")
    body.push(
      "## Procedure",
      d.steps.map((s, i) => i + 1 + ". " + s).join("\n"),
    );
  if (kind === "Root cause analysis")
    body.push("## Impact and timeline", "## Cause and prevention");
  if (kind === "Change record")
    body.push("## Scope and prechecks", "## Approval and results");
  return body.join("\n\n");
}
export function connectRecords(ui, t, d) {
  const { app, api, notice, link, esc: e, model } = ui;
  const $ = (s) => app.querySelector(s);
  function bind(selector, fn) {
    const button = $(selector);
    if (button)
      button.onclick = async () => {
        button.disabled = true;
        try {
          await fn();
        } catch (err) {
          notice(err.message);
        } finally {
          button.disabled = false;
        }
      };
  }
  const track = d.track || "network";
  const title = (t.ticket ? t.ticket + " · " : "") + t.title;
  const kinds = [
    "Personal note",
    "Command reference",
    "Runbook",
    "Lessons learned",
    "Knowledge base article",
    "Incident report",
    "Root cause analysis",
    "Change record",
    "Glossary",
  ];
  if (track !== "network")
    kinds.push(
      "Standard operating procedure",
      "Troubleshooting note",
      "Architecture documentation",
      "Recovery procedure",
      "Technical note",
    );
  const category = pathways[track].category + " / " + t.id;
  const related = model.articles.filter(
    (a) => a.category === category && a.mine,
  );
  $("#notes").innerHTML =
    `<label>Lesson notes and lessons learned<textarea id="takeaway"></textarea></label>
    <label>Draft type<select id="kind">${kinds.map((k) => "<option>" + k + "</option>").join("")}</select></label>
    <div class="actions"><button id="kms">Save to KMS</button>${link(track + "/knowledge", "Search " + track + " articles")}</div>
    ${related.map((a) => `<p>${link("article/" + a.id, a.id + " · " + a.title)} · ${e(a.status)}</p>`).join("")}
    <details><summary>Answer history at page load</summary>${d.history.map((r) => `<p>${e(r.at)} · Q${r.question} · ${e(JSON.parse(r.answer))} · ${r.correct ? "Correct" : "Missed"}</p>`).join("") || "No earlier attempts."}</details>`;
  bind("#kms", async () => {
    const kind = $("#kind").value,
      notes = [$("#takeaway").value, $("#resolution")?.value]
        .filter(Boolean)
        .join("\n");
    const result = await api("knowledge", "POST", {
      kind: [
        "Glossary",
        "Architecture documentation",
        "Technical note",
      ].includes(kind)
        ? "Knowledge base article"
        : kind === "Recovery procedure"
          ? "Runbook"
          : kind,
      title: kind + " · " + title,
      category,
      tags: track + " " + (t.ticket || "") + " " + kind,
      body: d.compose ? d.compose(kind, notes) : markdown(t, d, kind, notes),
    });
    if (ui.active()) location.hash = "article/" + result.id;
  });
  bind("#case-save", async () => {
    await api(track + "/" + t.id + "/ticket", "PUT", {
      notes: $("#resolution").value,
      status: $("#case-state").value,
    });
    notice("Practice ticket saved.");
  });
  bind("#to-board", async () => {
    const result = await api("tasks/0", "PUT", {
      title,
      platform: pathways[track].title,
      minutes: t.minutes,
      notes: ("#" + track + "/" + t.id + "\n" + $("#resolution").value).slice(
        0,
        8000,
      ),
      tags: t.ticket,
    });
    notice("Added work item " + result.id + ".");
  });
}
