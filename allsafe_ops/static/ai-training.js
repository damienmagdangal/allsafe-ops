// A two-feature model small enough for a full training loop in the browser.
// Each record has normalized symptoms, a fixed label and a synthetic ticket ID.
export function sample(count, seed) {
  const random = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 2 ** 32;
  };
  return Array.from({ length: count }, (_, i) => {
    const delay = Math.round(random() * 100);
    const errors = Math.round(random() * 100);
    const urgent = Number(delay + errors * 1.5 + (random() - 0.5) * 45 > 155);
    return {
      id: i + 1,
      delay,
      errors,
      urgent,
      inputs: [1, (delay - 50) / 50, (errors - 50) / 50],
    };
  });
}

export function probability(weights, row) {
  const z = row.inputs.reduce((s, x, j) => s + weights[j] * x, 0);
  return 1 / (1 + Math.exp(-z));
}

export function train(rows, epochs, rate) {
  const weights = [0, 0, 0];
  const losses = [];
  for (let epoch = 0; epoch <= epochs; epoch++) {
    const gradient = [0, 0, 0];
    let loss = 0;
    for (const row of rows) {
      const p = probability(weights, row);
      loss -= Math.log(row.urgent ? p : 1 - p);
      row.inputs.forEach((x, j) => {
        gradient[j] += (p - row.urgent) * x;
      });
    }
    losses.push(loss / rows.length);
    if (epoch < epochs)
      weights.forEach((w, j) => {
        weights[j] = w - (rate * gradient[j]) / rows.length;
      });
  }
  return { weights, losses };
}

export function evaluate(rows, predict) {
  const table = rows.map((row) => ({ ...row, review: predict(row) }));
  const missed = table.filter((t) => t.urgent && !t.review).length;
  const falseAlarms = table.filter((t) => !t.urgent && t.review).length;
  const caught = table.filter((t) => t.urgent && t.review).length;
  const recall = caught + missed ? (100 * caught) / (caught + missed) : null;
  return {
    table,
    caught,
    missed,
    falseAlarms,
    recall,
    reviews: caught + falseAlarms,
    cost: missed * 4 + falseAlarms,
  };
}

export function release(run, timings) {
  const ordered = timings.slice().sort((a, b) => a - b);
  const p95 = ordered[Math.ceil(ordered.length * 0.95) - 1];
  const ready = run.recall !== null && run.recall >= 90 && p95 <= 100;
  return { p95, ready };
}

export function training(root) {
  const data = sample(240, 73),
    validation = sample(80, 81);
  const baseline = evaluate(validation, (t) => t.errors >= 60);
  const $ = (s) => root.querySelector(s);
  root.innerHTML = `<section class="card stack">
    <div class="eyebrow">Interactive lab · Incident triage</div>
    <h2>Train a ticket classifier</h2>
    <p>Estimate which tickets need urgent review. Use delay and error scores from 0 to 100. The current rule sends every error score of 60 or more to a person.</p>
    <ol class="net-steps"><li>Fit logistic regression on 240 synthetic tickets. Each epoch uses all training rows once. Check whether the average loss falls.</li>
    <li>Adjust the review threshold on 80 separate validation tickets. Each missed incident costs four points. Each false alarm costs one.</li>
    <li>Aim for at least 90% recall. Test a limited release. Inject a latency spike and restore the earlier rule.</li></ol>
    <form class="stack"><div class="form-grid">
      <label>Epochs<input type="number" name="epochs" min="1" max="300" value="60" required></label>
      <label>Learning rate<select name="rate"><option>0.05</option><option selected>0.5</option><option>1</option></select></label>
    </div>
    <div class="actions"><button class="primary">Train model</button><button type="reset">Reset lab</button></div></form>
    <div class="ai-run stack" hidden>
      <div class="fit"></div>
      <label>Review threshold <span class="cutoff"></span><input type="range" min="5" max="95" step="5" value="40" aria-label="Review threshold"></label>
      <div class="ai-grid"><div class="card stack"><h3>Validation tickets</h3><div class="scatter"></div>
      <p>Each circle represents a correct decision. Each cross marks an error. The shaded region goes to review.</p></div>
      <div class="card stack"><h3>Validation results</h3><div class="metrics" role="status"></div></div></div>
      <details><summary>Inspect every validation decision</summary><div class="audit table-wrap" tabindex="0" aria-label="Validation data" role="region"></div></details>
      <div class="card stack"><h3>Canary rehearsal</h3>
      <p>Simulated timings only. At least 95% of requests must finish within 100 ms. A release needs both recall and latency checks.</p>
      <div class="actions"><button class="canary">Test canary</button><button class="spike" disabled>Inject latency</button><button class="back" disabled>Roll back</button></div>
      <output aria-live="polite" class="outcome"></output></div>
      <details><summary>How the model works</summary><p>Subtract 50 from each input and divide by 50. Multiply each scaled input by its weight. Add the intercept. The sigmoid function maps the sum to a probability.</p>
      <p>Training uses the average gradient of binary cross-entropy. This loss penalizes confident errors. The learning rate sets the size of each update. Only the training rows change the weights.</p>
      <p>Record the weights, threshold, errors and rollback in a lesson note. Repeated threshold changes can overfit the validation set. Use unseen tickets before a real release.</p></details>
    </div>
    <small>All calculations use this browser. Reset clears the experiment. The lab has no access to your live tickets or infrastructure.</small>
  </section>`;
  const slider = $('input[type="range"]'),
    form = $("form");
  let model, result;
  const rollBack = (message) => {
    $(".canary").disabled = false;
    $(".spike").disabled = $(".back").disabled = true;
    $(".outcome").textContent = message;
  };
  function update() {
    const threshold = Number(slider.value) / 100;
    $(".cutoff").textContent = slider.value + "%";
    const predict = (row) => probability(model.weights, row) >= threshold;
    result = evaluate(validation, predict);
    // Solve logit(p) = b + w1 * delay + w2 * errors for the boundary.
    const [bias, wx, wy] = model.weights;
    const boundary = (x) =>
      Math.max(
        0,
        Math.min(
          100,
          50 -
            (50 *
              (Math.log(threshold / (1 - threshold)) -
                bias -
                (wx * (x - 50)) / 50)) /
              wy,
        ),
      );
    const zone = Array.from(
      { length: 101 },
      (_, x) => x + "," + boundary(x),
    ).join(" ");
    $(".scatter").innerHTML =
      `<svg viewBox="-16 -4 120 120" role="img" aria-label="Delay across, error score up. ${result.missed} missed incidents and ${result.falseAlarms} false alarms.">
    <rect width="100" height="100" fill="var(--surface-soft)" stroke="var(--border)" stroke-width=".5"/>
    <polygon points="0,0 100,0 ${zone.split(" ").reverse().join(" ")}" fill="var(--accent)" opacity=".22"/>
    ${result.table.map((t) => (t.review === !!t.urgent ? `<circle cx="${t.delay}" cy="${100 - t.errors}" r="1.25" fill="currentColor"/>` : `<path transform="translate(${t.delay} ${100 - t.errors})" d="M-1.8 -1.8L1.8 1.8M-1.8 1.8L1.8 -1.8" stroke="var(--danger)" stroke-width="1.2"/>`)).join("")}
    <g font-size="5" fill="currentColor"><text x="31" y="110">Delay →</text><text transform="translate(-6 65)rotate(-90)">Errors →</text></g></svg>`;
    const compare = (name, key) =>
      `<tr><th scope="row">${name}</th>${[baseline, result].map((r) => `<td>${key === "recall" ? r.recall.toFixed(1) + "%" : r[key]}</td>`).join("")}</tr>`;
    $(".metrics").innerHTML =
      `<table><thead><tr><th>Metric</th><th>Rule</th><th>Model</th></tr></thead><tbody>
      ${compare("Reviews", "reviews")}${compare("Caught", "caught")}${compare("Missed", "missed")}
      ${compare("False alarms", "falseAlarms")}${compare("Recall", "recall")}${compare("Cost", "cost")}</tbody></table>`;
    $(".audit").innerHTML =
      `<table><thead><tr><th>ID</th><th>Delay</th><th>Errors</th><th>Score</th><th>Urgent</th><th>Review</th></tr></thead><tbody>${result.table.map((t) => `<tr><td>${t.id}</td><td>${t.delay}</td><td>${t.errors}</td><td>${(100 * probability(model.weights, t)).toFixed(2)}%</td><td>${t.urgent ? "Yes" : "No"}</td><td>${t.review ? "Yes" : "No"}</td></tr>`).join("")}</tbody></table>`;
    rollBack("The original rule is active. Test the new threshold.");
  }
  form.onsubmit = (event) => {
    event.preventDefault();
    const epochs = Number(form.elements.epochs.value),
      rate = Number(form.elements.rate.value);
    model = train(data, epochs, rate);
    $(".fit").textContent =
      `${epochs} epochs · Learning rate ${rate} · Training loss ${model.losses[0].toFixed(4)} → ${model.losses.at(-1).toFixed(4)}. Weights (intercept, delay, errors) · ${model.weights.map((w) => w.toFixed(3)).join(", ")}.`;
    $(".ai-run").hidden = false;
    update();
  };
  form.onreset = () => {
    $(".ai-run").hidden = true;
    slider.value = 40;
    model = result = null;
  };
  slider.oninput = update;
  $(".canary").onclick = () => {
    const run = release(
      result,
      Array.from({ length: 40 }, (_, i) => 50 + i),
    );
    if (!run.ready)
      return rollBack(
        "Recall below 90%. Keep the rule. Lower the threshold and check the review workload.",
      );
    $(".outcome").textContent =
      `Canary active · p95 ${run.p95} ms. Both checks passed. Simulate an incident.`;
    $(".canary").disabled = true;
    $(".spike").disabled = $(".back").disabled = false;
  };
  $(".spike").onclick = () => {
    const run = release(
      result,
      Array.from({ length: 40 }, (_, i) => (i < 36 ? 50 + i : 132)),
    );
    $(".outcome").textContent =
      `Latency breach · p95 ${run.p95} ms. Stop expansion. Roll back and verify service latency.`;
    $(".spike").disabled = true;
  };
  $(".back").onclick = () =>
    rollBack(
      "Original rule restored. Verification passed. All 40 simulated responses finished in 90 ms or less.",
    );
}
