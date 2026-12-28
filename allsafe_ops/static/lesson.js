import { related, bindReferences } from "./linux-records.js";
import { diagram } from "./diagram.js";
import { practice, segmentation, resilience } from "./practice.js";
import { recordPanel, connectRecords } from "./network-records.js";

export function question(q, n, e) {
  const value = q.result?.answer,
    type = q.kind;
  let controls;
  if (type === "sql") {
    controls =
      '<label>PostgreSQL query<textarea name="answer" required rows="4" maxlength="5000" spellcheck="false">' +
      e(value) +
      "</textarea></label>";
  } else if (["choice", "multi"].includes(type)) {
    controls = q.choices
      .map(
        (c) => `<label class="answer-option">
      <input name="answer" type="${type === "multi" ? "checkbox" : "radio"}" value="${e(c)}"
        ${(Array.isArray(value) ? value.includes(c) : value === c) ? "checked" : ""}>${e(c)}</label>`,
      )
      .join("");
  } else if (["order", "match"].includes(type)) {
    controls = (type === "order" ? q.choices : q.labels)
      .map(
        (label, i) =>
          `<label>${type === "order" ? "Step " + (i + 1) : e(label)}<select name="answer" required>
      <option value="">Choose…</option>${q.choices.map((c) => `<option ${value?.[i] === c ? "selected" : ""}>${e(c)}</option>`).join("")}</select></label>`,
      )
      .join("");
  } else
    controls = `<label>Short answer<input name="answer" type="text" value="${e(value)}" maxlength="160" autocomplete="off" required></label>`;
  return `<form class="quiz" data-number="${n}"><fieldset ${q.result?.correct ? "disabled" : ""}>
    <legend>${n}. ${e(q.prompt)}</legend>${controls}
    <button class="btn primary" ${q.result?.correct ? "hidden" : ""}>Check Answer</button></fieldset>
    <div class="response" role="status"></div></form>`;
}

export function lessonPage(ui, t, d, nav) {
  const { app, api, esc: e, panel, heading, link, notice } = ui;
  const base = "network/" + t.id;
  const list = (items) =>
    "<ul>" + items.map((s) => "<li>" + e(s) + "</li>").join("") + "</ul>";
  const code = (s) => "<pre class='net-evidence'>" + e(s) + "</pre>";
  const evidence = code(d.evidence);
  const steps = (items) =>
    '<ol class="net-steps">' +
    items
      .map(
        (s) => "<li>" + e(s).replace(/`([^`]+)`/g, "<code>$1</code>") + "</li>",
      )
      .join("") +
    "</ol>";
  const checks = d.checklist
    .map(
      (s, i) => `<label class="answer-option">
     <input type="checkbox" data-check="${i + 1}" ${d.checks.includes(i + 1) ? "checked" : ""}>${e(s)}</label>`,
    )
    .join("");
  const extra = d.extra
    .map(
      (lab) => `<details><summary>${e(lab.title)} · extended lab</summary>
    <span class="badge warn">${e(lab.mode)}</span>
    <p>Use a separate lab for the 10.77 examples. Check for subnet conflicts first.</p>
    <p>${e(lab.lesson)}</p><p>Example topology · ${e(lab.description)}</p>
    ${code(lab.evidence)}${steps(lab.steps)}
    <h3>Verify</h3><p>${e(lab.verify)}</p><h3>Roll back</h3><p>${e(lab.rollback)}</p></details>`,
    )
    .join("");
  app.innerHTML =
    link("network/path", "← Network Administration", "course-back") +
    heading(
      t.title,
      `Stage ${t.stage} · ${t.difficulty} · ${t.module} · ${t.minutes} min`,
    ) +
    nav +
    '<article class="stack unit">' +
    panel(
      "A · Mission briefing",
      `<p>${e(d.mission)}</p>${recordPanel(ui, t, d)}`,
    ) +
    panel("B · Learning objectives", list(t.objectives)) +
    panel(
      "C · Prerequisites",
      `<p>${e(t.requires)} · ${e(t.equipment)}</p>
      <p>All addresses and configurations are examples. Use the supplied evidence if equipment or access is unavailable.</p>
      <p>Verify device versions and interface assignments first. Keep management, active pfSense interfaces and home Wi-Fi unchanged.</p>`,
    ) +
    panel(
      "D · Theory",
      `<p>${e(d.theory)}</p><p><strong>Common mistake</strong> · ${e(d.mistake)}</p>`,
    ) +
    panel("E · Visual explanation", '<div class="diagram"></div>') +
    panel(
      "F · Worked example",
      evidence + `<p>${e(d.steps[0])}</p><p>${e(d.verify)}</p>`,
    ) +
    panel(
      "G · Commands and configuration",
      `<span class="badge info">${d.change ? "Configuration change · disposable lab only" : "Read-only inspection or offline simulation"}</span>
      <p>${d.change ? "Back up the isolated guest first. Keep console access. " : ""}${e(t.objectives[0])}</p>
      ${code(d.command)}<p>${e(d.interpretation)}</p><p>Verify · ${e(d.verify)}</p>`,
    ) +
    panel(
      "H · Guided practical exercise",
      `<p>${e(t.objectives.at(-1))} · ${e(t.type)}</p>
      <p>Start with the example in section F. Use the browser for a simulation. Save a snapshot before any lab change.</p>
      ${steps(d.steps)}<div class="practice"></div>${t.id === 56 ? '<div class="practice deploy"></div>' : ""}
      <h3>Expected result and verification</h3><p>${e(d.verify)}</p>
      <p>Troubleshooting · ${e(d.mistake)}</p><h3>Cleanup and rollback</h3><p>${e(d.rollback)}</p>${extra}
      <h3>Self-check · ungraded</h3>${checks}`,
    ) +
    panel(
      "I · Independent exercise",
      `<p>${e(d.independent)}</p><div id="hints"></div><button id="hint">Show next hint</button>
      <div><button id="ready" ${d.ready || d.attempted ? "hidden" : ""}>Ready for assessment</button></div>`,
    ) +
    panel(
      "J · Assessment",
      `<p>Attempt every question. Get at least 80% (${Math.ceil(0.8 * d.questions.length)} of ${d.questions.length}) correct to pass.
      Retry missed answers without losing correct ones. We grade only fixed answers. A pass does not verify hands-on work.</p>
      <details><summary>Review the supplied evidence</summary>${evidence}</details>
      ${d.questions.map((q, i) => question(q, i + 1, e)).join("")}<div class="quiz-score" role="status"></div>`,
    ) +
    panel(
      "K · Knowledge consolidation",
      `<p>${e(d.verify)}</p>${code(d.command)}<p>Remember · ${e(d.mistake)}</p>
      <p>Official reference · <a href="${e(d.reference)}" rel="noopener noreferrer" target="_blank">${e(new URL(d.reference).hostname + d.reference.split(new URL(d.reference).hostname)[1])}</a></p>
      ${related(ui, d)}<div id="notes"></div><div id="next"></div>`,
    ) +
    "</article>";
  const $ = (s) => app.querySelector(s);
  const map = $(".diagram");
  diagram(map, d, e);
  practice($(".practice"), d, e);
  if (t.id === 56) segmentation($(".deploy"), e);
  if ([42, 43, 57].includes(t.id)) {
    const extra = document.createElement("div");
    extra.className = "practice";
    $(".practice").after(extra);
    resilience(extra);
  }
  bindReferences(ui);
  connectRecords(ui, t, d);
  return bindLesson(ui, t, d, map);
}

export function bindLesson(ui, t, d, map, direct = false) {
  const { app, esc: e, api, notice, link } = ui;
  const track = d.track || "network",
    base = track + "/" + t.id;
  const $ = (s) => app.querySelector(s);
  function score(state) {
    if (track !== "network") {
      $("#" + track + "-status").textContent = state.passed
        ? "Completed"
        : state.attempted === state.total
          ? "Needs Review"
          : state.attempted || state.ready
            ? "Assessment Pending"
            : "In Progress";
      $('progress[aria-label="Pathway progress"]').value =
        ui.model[track].filter((x) => x.id !== t.id && x.passed).length +
        Number(state.passed);
      $("#review").innerHTML =
        (state.passed
          ? "<h3>Assessment review</h3><p>" +
            e(state.method) +
            " · Best " +
            state.best +
            "% · First " +
            state.first_score +
            "% · " +
            state.retries +
            " retries · " +
            state.assessment_seconds +
            " s</p>" +
            "<p>" +
            e(d.verify) +
            "</p>" +
            (state.draft
              ? link("article/" + state.draft, "Review your KMS draft", "btn")
              : "")
          : state.retries >= 2 || state.attempted - state.first >= 2
            ? link(base, "Review the guided lesson", "btn")
            : "") +
        (state.missed.length
          ? "<p>Review first-attempt errors</p><ul>" +
            state.missed.map((x) => "<li>" + e(x) + "</li>").join("") +
            "</ul>"
          : "");
    }
    $(".quiz-score").textContent =
      `${state.score}% · ${state.passed ? "Passed" : state.attempted + " of " + d.questions.length + " attempted · Not passed yet"}`;
    $("#next").innerHTML = state.passed
      ? d.next
        ? link(
            track + "/" + d.next,
            d.next === "path"
              ? "Choose next assignment"
              : ui.model[track].find((u) => u.id === d.next)?.challenge
                ? "Practical challenge"
                : "Next Topic",
            "btn primary",
          )
        : link(
            track + "/stats",
            "Pathway complete · View progress",
            "btn primary",
          )
      : "<button disabled>Next Topic · Locked</button>";
  }
  score(d);
  async function hint(number) {
    return (await api(base + "/hints/" + number, "POST")).hint;
  }
  const hints = $("#hints"),
    more = $("#hint");
  let count = 0;
  function reveal(s) {
    hints.insertAdjacentHTML("beforeend", "<p>" + e(s) + "</p>");
    more.hidden = ++count === 2;
  }
  d.revealed.forEach(reveal);
  more.onclick = async () => {
    more.disabled = true;
    try {
      reveal(await hint(-count - 1));
    } catch (err) {
      notice(err.message);
    } finally {
      more.disabled = false;
    }
  };
  $("#ready").onclick = async (event) => {
    const button = event.currentTarget;
    try {
      await api(base + "/ready", "POST");
      button.hidden = true;
      if (track !== "network")
        $("#" + track + "-status").textContent = "Assessment Pending";
      $(".quiz input,.quiz select")?.focus();
    } catch (err) {
      notice(err.message);
    }
  };
  for (const box of app.querySelectorAll("[data-check]")) {
    box.onchange = async () => {
      box.disabled = true;
      try {
        await api(base + "/checks/" + box.dataset.check, "PUT", {
          checked: box.checked,
        });
      } catch (err) {
        box.checked = !box.checked;
        notice(err.message);
      } finally {
        box.disabled = false;
      }
    };
  }
  for (const form of app.querySelectorAll(".quiz")) {
    const n = Number(form.dataset.number),
      q = d.questions[n - 1];
    const fieldset = form.querySelector("fieldset"),
      response = form.querySelector(".response");
    function show(result) {
      response.setAttribute("aria-live", "polite");
      if (!result) return;
      fieldset.disabled = result.correct;
      form.querySelector("button").hidden = result.correct;
      response.innerHTML = result.correct
        ? `<p><strong class="good-text">Correct.</strong> ${e(result.explanation)}</p>`
        : '<p class="warn-text">Incorrect. Try again.</p><button type="button">Show hint</button>';
      const button = response.querySelector("button");
      if (button)
        button.onclick = async () => {
          try {
            button.replaceWith(document.createTextNode(await hint(n)));
          } catch (err) {
            notice(err.message);
          }
        };
    }
    show(q.result);
    if (q.kind === "sql" && q.result)
      ui.displaySQL(response, {}, q, q.result.correct);
    form.oninput = () => {
      response.textContent = "";
    };
    form.onsubmit = async (event) => {
      event.preventDefault();
      const values = new FormData(form).getAll("answer");
      const answer = ["match", "order", "multi"].includes(q.kind)
        ? values
        : values[0];
      if (!values.length) {
        response.textContent = "Choose an answer.";
        return;
      }
      fieldset.disabled = true;
      try {
        let evidence = {};
        if (q.kind === "sql") {
          response.textContent =
            "Checking the result on two practice datasets…";
          evidence = await ui.checkSQL(q, answer);
          if (!ui.active()) return;
        }
        const elapsed = track !== "network" ? tick(true) : 0;
        const r = await api(base + "/answers/" + n, "POST", {
          answer,
          proof: evidence.proof || "",
          direct,
          elapsed,
        });
        if (!ui.active()) return;
        show(r.result);
        if (q.kind === "sql")
          ui.displaySQL(response, evidence, q, r.result.correct);
        if (r.attempted >= d.attempted && r.score >= d.score) {
          score(r);
          form.closest("article.unit")?.dispatchEvent(new CustomEvent("assessment-change", {detail: r}));
          Object.assign(d, { score: r.score, attempted: r.attempted });
        }
        $("#ready").hidden = true;
      } catch (err) {
        fieldset.disabled = false;
        notice(err.message);
      }
    };
  }
  let last = performance.now();
  let visible = !document.hidden;
  let assessing = direct;
  const assessment = $("#assessment-start");
  if (assessment) {
    assessment.closest(".panel").addEventListener("focusin", () => {
      if (!assessing) {
        tick();
        assessing = true;
      }
    });
    app.addEventListener(
      "focusin",
      function change(event) {
        if (!ui.active()) return app.removeEventListener("focusin", change);
        if (
          assessing &&
          event.target.closest(".panel") &&
          !assessment.closest(".panel").contains(event.target)
        ) {
          tick();
          assessing = false;
        }
      },
      { signal: map.controller.signal },
    );
  }
  function tick(submitting = false) {
    const now = performance.now(),
      seconds = Math.min(30, Math.floor((now - last) / 1000));
    last = now;
    if (
      seconds > 0 &&
      visible &&
      !document.body.classList.contains("signed-out")
    ) {
      fetch("/api/" + base + "/time", {
        method: "POST",
        keepalive: true,
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": ui.me.csrf,
        },
        body: JSON.stringify({ seconds, assessing: assessing && !submitting }),
      }).catch(() => {});
    }
    return submitting && visible ? seconds : 0;
  }
  const visibility = () => {
    tick();
    visible = !document.hidden;
  };
  document.addEventListener("visibilitychange", visibility);
  const timer = setInterval(tick, 30000);
  return () => {
    map.controller?.abort();
    clearInterval(timer);
    map.stopDiagram?.();
    document.removeEventListener("visibilitychange", visibility);
    tick();
  };
}
