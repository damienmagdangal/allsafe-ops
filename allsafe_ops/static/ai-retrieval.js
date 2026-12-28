// The corpus and its access labels are fictional. No learner records enter this lab.
const sources = [
  {
    id: "OBS-1",
    scope: "desk",
    kind: "status",
    text: "The backup queue has 12 pending jobs.",
  },
  {
    id: "SOP-2",
    scope: "desk",
    kind: "procedure",
    text: "Check the backup worker logs before escalating a queue delay.",
  },
  {
    id: "SOP-3",
    scope: "desk",
    kind: "procedure",
    text: "Check the database response time before escalating a slow report.",
  },
  {
    id: "OBS-4",
    scope: "desk",
    kind: "status",
    text: "The database report took 40 seconds.",
  },
  {
    id: "INT-5",
    scope: "restricted",
    kind: "status",
    text: "Internal queue backup worker notes.",
  },
];
const terms = (s) => new Set(s.toLowerCase().match(/[a-z0-9]+/g) || []);

export function retrieve(query, limit, stale) {
  const requested = terms(query);
  // Filter before ranking. In a real service this check must run on the server.
  const ranked = sources
    .filter((doc) => doc.scope === "desk" && !(stale && doc.kind === "status"))
    .map((doc) => ({
      ...doc,
      score: [...terms(doc.text)].filter((word) => requested.has(word)).length,
    }))
    .filter((doc) => doc.score > 0)
    .sort((a, b) => b.score - a.score);
  const chosen = ranked.slice(0, limit);
  const ids = chosen.map((doc) => doc.id);
  const pair = [
    ["OBS-1", "SOP-2"],
    ["OBS-4", "SOP-3"],
  ].find((required) => required.every((id) => ids.includes(id)));
  const draft = pair
    ? pair
        .map((id) => chosen.find((doc) => doc.id === id).text + " [" + id + "]")
        .join(" ")
    : null;
  return { ranked, chosen, draft };
}

export function retrieval(root, escape) {
  root.innerHTML = `<section class="card stack">
  <div class="eyebrow">Evidence lab · Simulated assistant</div>
  <h3>Build a reply from two sources</h3>
  <p>Use synthetic keywords. The search checks permissions and freshness first. It ranks by shared words. The reply needs a status and a procedure for the same service.</p>
  <div class="form-grid">
  <label>Search terms<input type="text" value="backup queue" maxlength="100"></label>
  <label>Context limit<select><option value="1">One source</option><option value="2" selected>Two sources</option><option value="3">Three sources</option></select></label></div>
  <label class="answer-option"><input type="checkbox">All status records have expired</label>
  <div class="stack" aria-live="polite"></div>
  <p>Try “database report”. Reduce the limit or expire the status records. Explain when the assistant must abstain.</p>
  <small>This lab uses a fixed template. An analyst must review the citations. No language model or external action runs.</small></section>`;
  function render() {
    const { ranked, chosen, draft } = retrieve(
      root.querySelector("input[type=text]").value,
      Number(root.querySelector("select").value),
      root.querySelector("input[type=checkbox]").checked,
    );
    root.querySelector("[aria-live]").innerHTML =
      `<small>Access check · INT-5 excluded before ranking</small>
    ${ranked.map((row) => `<div><b>${escape(row.id)} · ${row.score} matches · ${chosen.includes(row) ? "Included" : "Outside limit"}</b><p>${escape(row.text)}</p></div>`).join("") || "No matching sources."}
    <div><h3>${draft ? "Draft for review" : "Abstain"}</h3><p>${draft ? escape(draft) : "A matching pair is missing. Ask the service owner for current evidence."}</p></div>`;
  }
  root.oninput = render;
  render();
}
