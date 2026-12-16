import { meter, report } from "./network-records.js";
export function related(ui, d) {
  const source = d.track || "network",
    refs = [];
  const pairs = (a, b, map) => {
    if (source === a) for (const n of map[d.id] || []) refs.push([b, n]);
    if (source === b)
      for (const [n, list] of Object.entries(map))
        if (list.includes(d.id)) refs.push([a, +n]);
  };
  pairs("linux", "network", ui.model.related);
  for (const [i, target] of ["linux", "network"].entries()) {
    pairs(
      "sql",
      target,
      Object.fromEntries(
        Object.entries(ui.model.sqlRelated).map(([n, v]) => [n, v[i]]),
      ),
    );
  }
  return refs.length
    ? "<h3>Related Topics</h3>" +
        refs
          .map(([target, id]) => {
            const t = ui.model[target].find((x) => x.id === id);
            return (
              '<details data-reference="' +
              target +
              "/" +
              id +
              '"><summary>' +
              { linux: "Linux", network: "Network", sql: "SQL" }[target] +
              " · " +
              ui.esc(t.title) +
              "</summary><div></div>" +
              (t.unlocked
                ? ui.link(target + "/" + id, "Open lesson")
                : "<p>Reference only · Assessment locked</p>") +
              "</details>"
            );
          })
          .join("")
    : "";
}
export function bindReferences(ui) {
  ui.app.querySelectorAll("[data-reference]").forEach(
    (el) =>
      (el.ontoggle = async () => {
        if (!el.open) return;
        const { esc: e } = ui;
        try {
          const r = await ui.api("reference/" + el.dataset.reference);
          const node = (i) => r.diagram[i].split("~")[0];
          el.querySelector("div").innerHTML =
            "<p>" +
            e(r.theory) +
            "</p><p>" +
            (r.edges
              ? r.edges
                  .map(([a, b, name]) =>
                    e(node(a) + " → " + node(b) + " · " + name),
                  )
                  .join("<br>")
              : e(r.command)) +
            '</p><a target="_blank" rel="noopener" href="' +
            e(r.reference) +
            '">Official reference</a>';
        } catch (err) {
          ui.notice(err.message);
        }
      }),
  );
}
export function capstone({ model, link, panel }) {
  const ready = [...model.linux, ...model.network].every((x) => x.passed);
  return panel(
    "Combined infrastructure capstone",
    ready
      ? link("linux/capstone", "Open dual-site service recovery", "btn primary")
      : "Complete both pathways to unlock this optional project.",
  );
}
export async function combined(ui) {
  const { panel, app, api, link, esc: e } = ui;
  if (![...ui.model.linux, ...ui.model.network].every((x) => x.passed))
    return capstone(ui);
  const r = await api("linux/project/combined");
  if (!ui.active()) return "";
  return panel(
    r.title,
    "<ol>" +
      r.steps.map((s) => "<li>" + e(s) + "</li>").join("") +
      "</ol><div class='actions'>" +
      link("linux/57", "Open Linux lab", "btn") +
      link("network/56", "Test segmentation", "btn") +
      link("network/57", "Test return route", "btn") +
      link("knowledge", "Document recovery", "btn") +
      "</div>",
  );
}
export function stats(ui) {
  const { model, panel, link, esc: e } = ui,
    all = model.linux;
  const domains = [...new Set(all.flatMap((t) => t.domains))];
  const count = (p) => all.filter(p).length;
  const articles = model.articles.filter(
    (a) => a.mine && a.category.startsWith("Linux pathway /"),
  );
  const total = all.reduce((a, t) => a + t.total, 0);
  const correct = all.reduce(
      (a, t) => a + Math.round((t.score * t.total) / 100),
      0,
    ),
    attempted = all.reduce((a, t) => a + t.attempted, 0);
  return (
    report(ui, "linux") +
    panel(
      "Recorded achievements",
      `<p>Knowledge assessment passed · ${count((t) => !t.challenge && t.passed)}/54</p>
 <p>Simulated practical challenge passed · ${count((t) => t.challenge && t.passed)}/3</p>
 <p>Hands-on laboratory self-verified · ${count((t) => t.hands_on)}/57</p>
 <p>Accuracy · ${correct}/${attempted} checked · ${total} total questions</p>
 <p>Units with hints · ${count((t) => t.hints)} · Resolved incidents · ${count((t) => t.record === "Resolved" && t.ticket.startsWith("INC"))} · Completed changes · ${count((t) => t.record === "Resolved" && t.ticket.startsWith("CHG"))} · KMS articles · ${articles.length}</p>
 ${all
   .filter((t) => t.challenge)
   .map((t) => `<p>${t.ticket} · ${t.score}% · ${t.status}</p>`)
   .join("")}`,
    ) +
    panel(
      "Competency evidence",
      `<p>Levels reflect saved assessments, challenge results and your own lab checklist. They do not certify professional readiness.</p>` +
        domains
          .map((name) => {
            const group = all.filter((t) => t.domains.includes(name)),
              pass = group.filter((t) => t.passed);
            const level = pass.some((t) => t.hands_on)
              ? "Independently practiced · self-reported"
              : pass.some((t) => t.challenge)
                ? "Demonstrated in simulation"
                : pass.length > 1
                  ? "Developing"
                  : pass.length
                    ? "Foundational"
                    : "Unassessed";
            return `<details><summary>${e(name)} · ${level}</summary>${meter(group)}${group
              .filter((t) => t.unlocked)
              .map(
                (t) =>
                  "<p>" +
                  link("linux/" + t.id, t.title) +
                  " · " +
                  t.score +
                  "%</p>",
              )
              .join("")}</details>`;
          })
          .join(""),
    ) +
    panel(
      "Missed concepts",
      all
        .filter((t) => t.missed.length)
        .sort((a, b) => b.retries - a.retries)
        .map(
          (t) =>
            `<p>${link("linux/" + t.id, t.title)} · ${t.retries} retries · ${e(t.missed.join(" "))}</p>`,
        )
        .join("") || "No missed questions.",
    )
  );
}
export function compose(ui, d) {
  const { app, esc: e, api, notice } = ui,
    $ = (s) => app.querySelector(s);
  bindReferences(ui);
  $("#sections").innerHTML =
    "<details><summary>Choose sections for Save to KMS</summary>" +
    Object.keys(d.sections)
      .map(
        (k) =>
          `<label class="answer-option"><input type="checkbox" value="${e(k)}" checked>${e(k)}</label>`,
      )
      .join("") +
    '<label class="answer-option"><input type="checkbox" value="Terminal output">Include simulated terminal output</label></details>';
  d.compose = (kind, notes) =>
    [
      "# " + kind + " · " + d.title,
      notes,
      ...[...app.querySelectorAll("#sections input:checked")].map(
        (x) =>
          "## " +
          x.value +
          "\n\n" +
          (d.sections[x.value] ||
            app.querySelector(".sandbox pre").textContent),
      ),
    ].join("\n\n");
  $("#copy-command").onclick = async () => {
    try {
      await navigator.clipboard.writeText(d.command);
      notice("Commands copied.");
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(
        $("#copy-command").parentNode.previousElementSibling,
      );
      notice("Commands selected. Use Copy.");
    }
  };
  $("#bookmark").onclick = async () => {
    try {
      const result = await api("knowledge", "POST", {
        title: "Command reference · " + d.title,
        kind: "Command reference",
        category: "Linux pathway / " + d.id,
        tags: "linux bookmark " + d.ticket,
        body:
          d.sections["Commands and flag explanations"] +
          "\n\n" +
          d.sections.References,
      });
      notice("Saved command reference " + result.id);
    } catch (err) {
      notice(err.message);
    }
  };
}
export async function commandLibrary(ui, page) {
  const { app, api, link, esc: e } = ui,
    root = app.querySelector(".library"),
    commands = page === "commands";
  root.innerHTML =
    '<label>Search by command, service or error<input type="search"></label><div></div>';
  const input = root.querySelector("input"),
    out = root.querySelector("div");
  const index = commands ? await api("linux/library/commands") : [];
  input.oninput = async () => {
    const q = input.value;
    try {
      const rows = commands
        ? index
            .filter((t) =>
              [t.title, t.command, t.description, t.files]
                .join(" ")
                .toLowerCase()
                .includes(q.toLowerCase()),
            )
            .map(
              (t) =>
                `<details><summary>${e(t.title)} · ${e(t.risk)}</summary><pre class="net-evidence">${e(t.command)}</pre><p>${e(t.description)}</p>${link("linux/" + t.id, "Open lesson")}</details>`,
            )
        : (await api("knowledge?q=" + encodeURIComponent(q))).articles
            .filter((a) => a.category.startsWith("Linux"))
            .map(
              (a) =>
                "<p>" +
                link("article/" + a.id, a.title) +
                " · " +
                e(a.status) +
                "</p>",
            );
      if (q === input.value)
        out.innerHTML = rows.join("") || "No matching records.";
    } catch (err) {
      ui.notice(err.message);
    }
  };
  await input.oninput();
}
