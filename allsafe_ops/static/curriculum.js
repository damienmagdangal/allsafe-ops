const duration = (minutes) => [Math.floor(minutes / 60) + "h", minutes % 60 + "m"].join(" ");
const summary = (p) =>
  p.completed + "/" + p.total + " passed · " + p.available + " available · " + duration(p.minutes) + " total";

function catalog({ app, heading, esc, link }, paths) {
  app.innerHTML = heading("Learning pathways",
    "Choose a work goal. Shared units use the same course pass. Study times overlap across pathways.",
    link("readiness", "Career readiness", "btn")) +
    '<div class="curriculum path-grid">' + paths.map((p) =>
      `<section class="panel">
        <strong>${p.key === "AI" ? "Optional" : "Pathway " + esc(p.key)}</strong>
        <h2>${link("curriculum/" + p.key, p.title)}</h2>
        <p>${esc(p.outcome)}</p>
        <progress value="${p.completed}" max="${p.total}" aria-label="${esc(p.title)} passes"></progress>
        <small>${summary(p)}</small>
      </section>`
    ).join("") + "</div>";
}

function unitRow({ esc, link }, u) {
  const state = u.prerequisite ? "Requires " + u.prerequisite : u.completed ? "Passed" : "Available";
  const label = u.prerequisite ? "Start with " + u.prerequisite : "Open " + u.code;
  return `<details class="panel">
    <summary><b>${esc(u.code)} · ${esc(u.title)}</b>
      <small>${u.shared ? "Shared · " : ""}${u.minutes} min · ${esc(state)}</small>
    </summary>
    <small>${esc(u.skill)} · ${u.practice_only ? "Browser practice only" : "Course evidence up to level 1"}</small>
    <p>${u.task ? "<b>Extra practice</b> · " + esc(u.task) : "Pass the earlier course units to see the practice task."}</p>
    ${link(u.destination, label, "btn")}
  </details>`;
}

export async function curriculum(ui, id) {
  const { app, api, esc, link, heading, active } = ui;
  const data = await api(id ? "curriculum/" + encodeURIComponent(id) : "curriculum");
  if (!active()) return;
  if (!id) return catalog(ui, data);
  const { path, units, activities } = data;
  app.innerHTML = heading(path.title, path.entry, link("curriculum", "All pathways", "btn")) +
    `<div class="curriculum stack">
      <section class="panel">
        <h2>Work goal</h2>
        <p>${esc(path.outcome)}</p>
        <small>${summary(path)}</small>
        <p>Use synthetic data in an isolated lab. Create a sample if the lesson has no matching fixture.
        Extra practice is ungraded. Course passes alone cannot prove independence.</p>
        <div class="actions">${Object.entries(activities).map(([route, label]) =>
          link(route, label, "btn")).join("")}</div>
      </section>
      <div class="actions">
        <label>Find a unit <input type="search" placeholder="Code, title or skill"></label>
        <label>Progress <select>
          <option value="all">All units</option><option value="available">Available</option>
          <option value="locked">Locked</option><option value="passed">Passed</option>
        </select></label>
        <span role="status"></span>
      </div>
      <div class="stack" id="path-units"></div>
    </div>`;
  const search = app.querySelector(".curriculum input");
  const filter = app.querySelector(".curriculum select");
  function refresh() {
    const query = search.value.trim().toLowerCase();
    const rows = units.filter((u) => {
      const state = u.prerequisite ? "locked" : u.completed ? "passed" : "available";
      return (filter.value === "all" || filter.value === state) &&
        [u.code, u.title, u.skill].some((s) => s.toLowerCase().includes(query));
    });
    app.querySelector(".curriculum [role=status]").textContent = rows.length ?
      rows.length + " of " + units.length + " units" : "No matches. Change the search or progress filter.";
    app.querySelector("#path-units").innerHTML = rows.map((u) => unitRow(ui, u)).join("");
  }
  search.addEventListener("input", refresh);
  filter.addEventListener("change", refresh);
  refresh();
}
