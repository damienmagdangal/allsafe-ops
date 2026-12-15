import { bank, groups, accept } from "./bank.js";
import { tasks } from "./tasks.js";
import { lab } from "./lab.js";
const modes = [
  "Complete CSlash Mock Interview",
  "SQL Technical Interview",
  "Linux Application Support Interview",
  "Database Troubleshooting Interview",
];
function draw(list, n) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) {
    let j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a.slice(0, n);
}
export function session(mode) {
  const pick = (section, time, ids, n) =>
    draw(
      ids.flatMap((i) => bank[i]),
      n,
    ).map((q) => ({ id: q.id, section, time }));
  const sql = () =>
    draw(tasks.slice(0, 20), 2).map((t) => ({
      task: t.id,
      section: "SQL",
      time: 15,
    }));
  return [
    () => [
      { id: "7.0", section: "Introduction", time: 5 },
      ...pick("Linux", 10, [5], 3),
      ...pick("SQL", 15, [0], 1),
      ...sql(),
      ...pick("Troubleshooting", 10, [2, 3, 4, 6], 2),
      ...pick("Troubleshooting", 10, [8], 1),
      { id: draw(bank[7].slice(1), 1)[0].id, section: "Behavioral", time: 5 },
    ],
    () => [...pick("SQL", 15, [0, 1], 4), ...sql()],
    () => pick("Linux and applications", 20, [5, 6], 7),
    () => pick("Database support", 20, [2, 3, 4, 8], 8),
  ][mode]();
}
export function timer(root, c, key, minutes) {
  let left = c.state[key] ?? minutes * 60,
    handle;
  root.innerHTML =
    "<span></span> <button>Start timer</button> <button>Reset timer</button>";
  const [run, reset] = root.querySelectorAll("button");
  const paint = () =>
    (root.querySelector("span").textContent =
      Math.floor(left / 60) +
      ":" +
      String(left % 60).padStart(2, "0") +
      " remaining");
  function stop() {
    clearInterval(handle);
    handle = null;
    run.textContent = "Start timer";
    c.save(key, left);
  }
  run.onclick = () => {
    if (handle) return stop();
    run.textContent = "Pause timer";
    handle = setInterval(() => {
      left = Math.max(0, left - 1);
      paint();
      if (!left) stop();
    }, 1000);
  };
  reset.onclick = () => {
    left = minutes * 60;
    stop();
    paint();
  };
  paint();
  c.clean.push(() => {
    if (handle) stop();
  });
}
export function mock(root, c) {
  const { esc: e, state: s, save } = c;
  let m = s.mock,
    interval;
  c.clean.push(() => clearInterval(interval));
  function menu() {
    root.innerHTML = `<p>Use synthetic details. Your answers stay in your study account. Fixed answers and SQL receive automatic feedback. Rate verbal answers yourself.</p><p>Complete session · Introduction 5 min → Linux 10 → SQL 15 → Troubleshooting 10 → Behavioral 5 → Feedback 5.</p><label>Interview mode<select>${modes.map((v) => "<option>" + v + "</option>").join("")}</select></label><button class="primary">Start interview</button>`;
    root.querySelector("button").onclick = () => {
      const mode = root.querySelector("select").selectedIndex;
      m = { mode, questions: session(mode), answers: [] };
      save("mock", m);
      render();
    };
  }
  function render() {
    clearInterval(interval);
    const i = m.answers.length,
      row = m.questions[i],
      q = row?.id && bank.flat().find((a) => a.id === row.id);
    const section = row?.section || "Feedback and revision";
    root.innerHTML = `<div class="inline"><span class="badge">${modes[m.mode]}</span><strong>${section} · ${row?.time || 5} min for this section</strong><span class="watch"></span><button class="watchbtn">Start timer</button></div><progress value="${i}" max="${m.questions.length}"></progress><div class="item"></div>`;
    if (m.section !== section) {
      m.section = section;
      m.left = (row?.time || 5) * 60;
      m.timing = false;
    }
    const btn = root.querySelector(".watchbtn");
    const tick = () =>
      (root.querySelector(".watch").textContent =
        Math.floor(m.left / 60) + ":" + String(m.left % 60).padStart(2, "0"));
    function clock() {
      clearInterval(interval);
      tick();
      btn.textContent = m.timing ? "Pause" : "Start timer";
      if (m.timing)
        interval = setInterval(() => {
          m.left = Math.max(0, m.left - 1);
          tick();
          if (!m.left) {
            m.timing = false;
            clock();
          }
        }, 1000);
    }
    btn.onclick = () => {
      m.timing = !m.timing;
      clock();
    };
    clock();
    const box = root.querySelector(".item");
    if (!row) {
      const auto = m.answers.filter((r) => r.pass != null),
        rating = m.answers.filter((r) => r.pass == null);
      box.innerHTML = `<h3>Interview review</h3><p>Automatic · ${auto.filter((a) => a.pass).length} of ${auto.length} correct. Verbal self-evaluation · ${rating.filter((a) => a.met).length} of ${rating.length} met your rubric.</p>${m.answers.map((a) => `<details><summary>${a.pass == null ? (a.met ? "Self-rated ready" : "Rehearse") : a.pass ? "Correct" : "Review"} · ${e(a.prompt)}</summary><p>${e(a.answer)}</p><p>Model · ${e(a.model)}</p></details>`).join("")}<p>Spend five minutes rewriting your weakest response. State evidence, impact and next action.</p><button>Finish and save review</button>`;
      box.querySelector("button").onclick = async () => {
        clearInterval(interval);
        await save(
          "reviews",
          [
            {
              mode: modes[m.mode],
              date: new Date().toISOString(),
              correct: auto.filter((x) => x.pass).length,
              total: auto.length,
              self: rating.filter((x) => x.met).length,
              verbal: rating.length,
              answers: m.answers,
            },
            ...(s.reviews || []),
          ].slice(0, 5),
        );
        await save("mock", null);
        box.innerHTML =
          "<p>Review saved.</p>" +
          c.link("sql/stats", "Review progress", "btn primary") +
          " " +
          c.link("sql/mock", "New interview", "btn");
      };
      return;
    }
    box.innerHTML = `<h3>Question ${i + 1} of ${m.questions.length} · ${row.task ? "Executable SQL" : q.group}</h3><div class="prompt"></div><div class="review"></div>`;
    const prompt = box.querySelector(".prompt"),
      review = box.querySelector(".review");
    function submit(pass, answer) {
      const task = tasks[row.task - 1];
      m.current = {
        pass,
        answer,
        prompt: q?.prompt || task.goal,
        model: q?.model || task.sql,
        group: q?.group || "SQL",
      };
      save("mock", m);
      show();
    }
    function show() {
      prompt.hidden = true;
      const a = m.current;
      review.innerHTML = `<p>${e(a.prompt)}</p><pre>${e(a.answer)}</pre><strong>${a.pass == null ? "Self-evaluation" : a.pass ? "Correct" : "Review this answer"}</strong><h3>Model response</h3><pre>${e(a.model)}</pre><p>Rubric · ${a.pass == null ? (q.group === "Behavioral" ? "Use a genuine example. Explain your role, action and verified outcome." : "Define the issue. Cite evidence and describe a safe next action.") : row.task ? "Match columns, values, counts and requested ordering on both datasets." : "Supply the precise term, action or command in the model."}</p>${a.pass == null ? '<label>Your assessment<select required><option value="">Choose…</option><option>Meets rubric</option><option>Needs practice</option></select></label>' : ""}<button>Next</button>`;
      review.querySelector("button").onclick = () => {
        const rating = review.querySelector("select");
        if (rating && !rating.reportValidity()) return;
        m.answers.push({ ...a, met: rating?.selectedIndex === 1 });
        delete m.current;
        save("mock", m);
        render();
      };
    }
    if (m.current) return show();
    if (row.task)
      return lab(prompt, c, {
        fixed: true,
        mock: true,
        id: row.task,
        mode: "Interview Challenges",
        onCheck: submit,
      });
    prompt.innerHTML = `<form><label>${e(q.prompt)}<textarea required maxlength="650" rows="5"></textarea></label><p>${q.key ? "Automatic · Enter a short term, command or action." : "Verbal practice · Type your response before reviewing the model."}</p><button class="primary">Submit answer</button></form>`;
    prompt.querySelector("form").onsubmit = (ev) => {
      ev.preventDefault();
      const a = prompt.querySelector("textarea").value.trim();
      if (a) submit(q.key ? accept(q.key, a) : null, a);
    };
  }
  m ? render() : menu();
}
export function readiness(c) {
  const { state: s, esc: e, link } = c;
  const quizzes = Array.from({ length: 6 }, (_, i) =>
    Object.values(s["quiz" + (i + 1)] || {}).map((a) => a.first),
  );
  const results = (s.reviews || [])
    .flatMap((r) => r.answers)
    .filter((a) => a.pass != null);
  const group = (...names) =>
    results.filter((a) => names.includes(a.group)).map((a) => a.pass);
  const drills = (skill) =>
    tasks
      .slice(0, 20)
      .filter((t) => !skill || t.skill === skill)
      .map((t) => s["task" + t.id])
      .filter((t) => t?.attempts)
      .map((t) => !!t.first && !t.assisted);
  const data = [
    [
      "SQL queries",
      30,
      [...drills(), ...quizzes[1], ...quizzes[2], ...group("SQL")],
      2,
    ],
    ["Database fundamentals", 15, [...quizzes[0], ...group("Fundamentals")], 1],
    [
      "Database troubleshooting",
      20,
      [...quizzes[3], ...group(...groups.slice(2, 5))],
      4,
    ],
    ["Linux and log analysis", 20, [...quizzes[4], ...group("Linux")], 5],
    [
      "Application support",
      10,
      [...quizzes[5].slice(0, 4), ...group("Application support")],
      6,
    ],
    [
      "Escalation decisions",
      5,
      [...(s.quiz6?.[4] ? [s.quiz6[4].first] : []), ...group("Escalation")],
      6,
    ],
  ];
  const pct = (a) => (a.filter(Boolean).length * 100) / (a.length || 1);
  const score = Math.round(
    data.reduce((sum, [, weight, a]) => sum + (weight * pct(a)) / 100, 0),
  );
  const display = (a) =>
    a.length
      ? Math.round(pct(a)) + "% · " + a.length + " checked"
      : "Unassessed";
  return `<h3>Objective practice score · ${score}/100</h3><progress max="100" value="${score}"></progress><p>First checks and recent objective interview answers. Assisted SQL earns no independent credit. Unassessed domains contribute zero. This score cannot predict hiring success.</p>
 ${data.map(([k, w, a, n]) => `<div class="list-row"><span>${k} · ${w}% weight</span><b>${display(a)}</b>${pct(a) < 80 ? link("sql/prep/" + n, a.length ? "Revise" : "Start") : "✓"}</div>`).join("")}
 <h3>Skill detail</h3>${[["JOIN", drills("JOIN")], ["Aggregation", drills("Aggregation")], ["Application log interpretation", quizzes[4]], ...groups.slice(2, 5).map((k, i) => [k, [...(s.quiz4?.[i] ? [s.quiz4[i].first] : []), ...group(k)]])].map(([k, a]) => `<p>${k} · ${display(a)}</p>`).join("")}
 <h3>Recent interviews</h3>${(s.reviews || []).map((r) => `<details><summary>${e(r.date.slice(0, 10))} · ${e(r.mode)} · Automatic ${r.correct}/${r.total} · Self-rated ${r.self}/${r.verbal}</summary>${r.answers.map((a) => `<p>${e(a.prompt)}</p><pre>${e(a.answer)}</pre><p>Model · ${e(a.model)}</p>`).join("")}</details>`).join("") || link("sql/mock", "Take an interview")}`;
}
