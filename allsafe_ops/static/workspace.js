import { icon } from "./icons.js";
import { currentUnit, duration, pathways } from "./network-records.js";
import { remaining } from "./network.js";

const tracks = {
  ai: [pathways.ai.title, "Train models, build AI assistants and operate private inference services.", "cpu"],
  linux: [
    pathways.linux.title,
    "Manage servers, storage and services.",
    "terminal",
  ],
  network: [
    pathways.network.title,
    "Build networks and trace connectivity.",
    "network",
  ],
  sql: [
    pathways.sql.title,
    "Query data and diagnose application faults.",
    "database",
  ],
  proxmox: [
    pathways.proxmox.title,
    "Operate VMs and containers on VE 9.3.",
    "cpu",
  ],
  homelab: [
    pathways.homelab.title,
    "Build and recover self-hosted services.",
    "server",
  ],
};
const art = {
  ai: `<g stroke-width="1.4">${[-28,0,28].map(y=>[-36,-12,12,36].map(z=>`<path d="M-57 ${y} L0 ${z} L57 ${y}"/>`).join("")).join("")}
  ${[[-57,[-28,0,28]],[0,[-36,-12,12,36]],[57,[-28,0,28]]].map(([x,ys])=>ys.map(y=>`<circle cx="${x}" cy="${y}" r="7" fill="url(#ai-fill)"/><circle cx="${x}" cy="${y}" r="2" fill="currentColor"/>`).join("")).join("")}</g>`,
  proxmox: `<path fill="url(#proxmox-fill)" d="M-52 6L0-19 52 6V22L0 47-52 22Z"/><path d="M-52 6L0 31 52 6M0 31v16M-45 15l20 10M10 33l6-3m4-2 6-3"/>${[-24, 24].map((x) => `<g transform="translate(${x} -15)"><path fill="url(#proxmox-fill)" d="M-21-9L0-19 21-9V13L0 23-21 13Z"/><path d="M-21-9L0 1 21-9M0 1v22m-16-21 10 5"/></g>`).join("")}`,

  linux: `<path d="M-48 20v-39l56-24 39 17v42l-55 26z" fill="url(#linux-fill)"/><path d="M-48-19l39 17 56-24M-9-2v44M-9 2l56-24M-48-14l39 17"/><g transform="matrix(1 -.43 0 1 -2 14)" stroke-width="2.5"><path d="M0 0l7 6-7 6M12 12h11"/></g><path d="M-42 1l26 11m-26-6 26 11m-26-6 26 11" opacity=".6"/><circle cx="38" cy="13" r="1.6" fill="currentColor"/>`,
  network: `<path d="M0-28L52 0 0 28-52 0zM0-28v56M-52 0H52" stroke-width="1.5"/>${[
    [0, -25],
    [0, 28],
    [52, 0],
    [-52, 0],
    [0, 0],
  ]
    .map(
      ([x, y], i) =>
        `<g transform="translate(${x} ${y}) scale(${i === 4 ? 1.25 : 1})"><path d="M-14-5L0-12 14-5v10L0 12-14 5z" fill="url(#network-fill)"/><path d="M-14-5L0 2 14-5M0 2v10"/><circle cx="5" cy="4" r="1" fill="currentColor"/></g>`,
    )
    .join("")}`,
  sql: [14, -6, -26]
    .map(
      (y) =>
        `<g transform="translate(0 ${y})"><path d="M-38 0v17a38 13 0 0 0 76 0V0" fill="url(#sql-fill)"/><ellipse rx="38" ry="13" fill="url(#sql-fill)"/><ellipse rx="29" ry="9" opacity=".45"/><path d="M-28 13v4m5-3v5m5-4v5" stroke-width="2"/></g>`,
    )
    .join(""),
  homelab: [17, -3, -23]
    .map(
      (y) =>
        `<g transform="translate(0 ${y})"><path d="M-49 0L-7-20 49 0v14L7 34-49 14z" fill="url(#homelab-fill)"/><path d="M-49 0L7 20 49 0M7 20v14M-42 8l23 8m-23-5 23 8"/><path d="M16 20l4-2m5-2 4-2m5-2 4-2" stroke-width="2"/></g>`,
    )
    .join(""),
};
function illustration(id) {
  return `<svg class="track-art" viewBox="-140 -58 280 116" aria-hidden="true"><defs><linearGradient id="${id}-fill"><stop stop-color="var(--art-ink)"/><stop offset="1" stop-color="var(--art-mid)"/></linearGradient></defs><g fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round"><g opacity=".45"><path d="M-151 -35L-91 -7h40m-100 49 84-40h36M151 -44L61-2h-32m122 39-75-34h-36"/><circle cx="-91" cy="-7" r="2"/><circle cx="76" cy="3" r="2"/><circle cx="-67" cy="2" r="2"/></g>${art[id]}</g></svg>`;
}
export function learningCards(model, { esc: e, link }) {
  return `<div class="section-line"><h2>Learning pathways</h2>${link("sql/prep", "CSlash Interview Preparation · 6 hours")}</div><div class="paths">${Object.entries(
    tracks,
  )
    .map(([id, [title, summary, symbol]]) => {
      const items = model[id],
        current = currentUnit(items),
        topics = items.filter((t) => !t.challenge);
      const done = items.filter((t) => t.passed),
        percent = Math.floor((100 * done.length) / items.length);
      return `<section class="path-card ${id}">
 <a class="artwork" aria-hidden="true" tabindex="-1" href="#${id}">${illustration(id)}</a>
 <div class="path-body"><div class="path-meta">${icon(symbol, 16)} ${current?.difficulty || "Completed"}<span>${icon("clock", 14)} ${duration(remaining(items))} left</span></div>
 <h2>${link(id, title)}</h2><p>${summary}</p>
 <div class="path-stat">${done.filter((t) => !t.challenge).length}/${topics.length} topics · ${done.filter((t) => t.challenge).length}/${items.length - topics.length} challenges <strong>${percent}%</strong></div>
 <progress aria-label="${title}" max="${items.length}" value="${done.length}"></progress>
 <div class="up-next" title="${e(current?.title || "Review your results")}"><small>${current ? (current.challenge ? current.ticket : "Topic " + current.id) : "Completed"}</small><div>${e(current?.title || "Review your results")}</div></div>
 <div class="path-actions">${link(id + "/" + (current?.id || "stats"), current ? "Continue Learning" : "View progress", "btn")}<a class="btn" href="#${id}/path" title="View Roadmap" aria-label="View Roadmap">${icon("roadmap", 16)}</a></div></div></section>`;
    })
    .join("")}</div>`;
}

const $ = (s) => document.querySelector(s);
function preference(me, key, fallback, value) {
  try {
    const name = "allsafe:" + me.id + ":" + key;
    if (value !== undefined) localStorage.setItem(name, JSON.stringify(value));
    return JSON.parse(localStorage.getItem(name)) ?? fallback;
  } catch {
    return fallback;
  }
}
export function activity(model) {
  const history = new Map(model.activity.map((row) => [row.day, row]));
  const date = (n) =>
    new Date(Date.parse(model.day) - n * 86400000).toISOString().slice(0, 10);
  let offset = history.has(model.day) ? 0 : 1,
    streak = 0,
    best = 0,
    run = 0,
    last;
  while (history.has(date(offset + streak))) streak++;
  for (const row of [...model.activity].reverse()) {
    const day = Date.parse(row.day);
    run = day - last === 86400000 ? run + 1 : 1;
    last = day;
    best = Math.max(best, run);
  }
  const units = Object.keys(tracks).flatMap((k) => model[k]),
    passed = units.filter((u) => u.passed);
  const badges = [
    ["First pass", passed.length >= 1, "check"],
    ["Three-day streak", best >= 3, "activity"],
    ["Challenge solved", passed.some((u) => u.challenge), "shield"],
    [
      "Four pathways",
      Object.keys(tracks).filter((k) => model[k].some((u) => u.passed))
        .length >= 4,
      "layers",
    ],
  ];
  return `<div class="insights"><section class="panel"><div class="panel-head"><h2>${icon("chart")} Learning activity</h2><select id="period" aria-label="Activity period"><option value="7">Last 7 days</option><option value="14">Last 14 days</option><option value="28">Last 28 days</option></select></div><div class="panel-body"><div id="bars"></div><div id="bar-readout" role="status"></div></div></section>
 <section class="panel"><div class="panel-head"><h2>${icon("activity")} Achievements</h2><span class="meta">${badges.filter((b) => b[1]).length} / 4</span></div><div class="panel-body"><div class="streak"><strong>${streak} day${streak === 1 ? "" : "s"}</strong> current streak · Best ${best}</div><div class="awards">${badges.map(([name, ok, s]) => `<div class="${ok ? "earned" : ""}">${icon(s)}${name}${icon(ok ? "check" : "lock", 13)}</div>`).join("")}</div></div></section></div>`;
}
function drawActivity(model) {
  const period = $("#period");
  period.onchange = () => {
    const count = Number(period.value);
    const days = Array.from({ length: count }, (_, i) => {
      const day = new Date(Date.parse(model.day) - (count - 1 - i) * 86400000)
        .toISOString()
        .slice(0, 10);
      return (
        model.activity.find((d) => d.day === day) || {
          day,
          checks: 0,
          correct: 0,
        }
      );
    });
    const max = Math.max(1, ...days.map((d) => d.checks));
    const summary =
      days.reduce((a, d) => a + d.checks, 0) +
      " answers checked · " +
      days.filter((d) => d.checks).length +
      " active days · Manila time";
    const out = $("#bar-readout");
    out.textContent = summary;
    $("#bars").innerHTML = days
      .map((d) => {
        const description =
          d.day + " · " + d.correct + " correct / " + d.checks + " checked";
        return `<button title="${description}" aria-label="${description}"><span><i style="height:${(100 * d.checks) / max}%"></i></span><small>${count === 7 ? new Date(d.day).toLocaleDateString("en", { weekday: "short", timeZone: "UTC" }) : d.day.slice(8)}</small></button>`;
      })
      .join("");
    $("#bars")
      .querySelectorAll("button")
      .forEach((b) => {
        b.onfocus =
          b.onmouseenter =
          b.onclick =
            () => (out.textContent = b.title);
        b.onblur = b.onmouseleave = () => (out.textContent = summary);
      });
  };
  period.onchange();
}
export function customize(me, model) {
  drawActivity(model);
  const controls = [
    [".insights", "Learning activity and achievements"],
    [".metric-grid", "Operations metrics"],
    ...Array.from(
      document.querySelectorAll(".dashboard-grid>.panel"),
      (p, i) => [
        ".dashboard-grid>.panel:nth-child(" + (i + 1) + ")",
        p.querySelector("h2").textContent,
      ],
    ),
  ];
  const hidden = preference(me, "hidden", []);
  const dialog = $("#custom");
  const apply = () =>
    controls.forEach(
      ([selector]) => ($(selector).hidden = hidden.includes(selector)),
    );
  apply();
  dialog.innerHTML =
    "<h2>Customize dashboard</h2><p>Choose panels for this browser.</p>" +
    controls
      .map(
        ([s, label], i) =>
          `<label><input type="checkbox" data-panel="${i}" ${hidden.includes(s) ? "" : "checked"}>${label}</label>`,
      )
      .join("") +
    '<button class="primary">Done</button>';
  dialog.querySelectorAll("input").forEach(
    (input, i) =>
      (input.onchange = () => {
        const s = controls[i][0];
        if (input.checked) hidden.splice(hidden.indexOf(s), 1);
        else hidden.push(s);
        preference(me, "hidden", [], hidden);
        apply();
      }),
  );
  dialog.querySelector("button").onclick = () => dialog.close();
  $("#customize").onclick = () => dialog.showModal();
}
export function workspace(me, { api, notice, esc: e }, getModel) {
  const collapse = $("#collapse"),
    palette = $("#palette"),
    search = $("#search-all"),
    theme = $("#theme-switch");
  function sidebar(small) {
    document.body.classList.toggle("collapsed", small);
    collapse.setAttribute("aria-expanded", !small);
    collapse.title = small ? "Expand sidebar" : "Collapse sidebar";
    collapse.setAttribute("aria-label", collapse.title);
  }
  sidebar(preference(me, "compact", false));
  collapse.innerHTML = icon("sidebar");
  collapse.onclick = () => {
    sidebar(!document.body.classList.contains("collapsed"));
    preference(
      me,
      "compact",
      false,
      document.body.classList.contains("collapsed"),
    );
  };
  function setTheme() {
    document.documentElement.dataset.theme = me.theme;
    theme.innerHTML = icon(me.theme === "light" ? "moon" : "sun");
    theme.title =
      "Switch to " + (me.theme === "light" ? "dark" : "light") + " theme";
    theme.setAttribute("aria-label", theme.title);
  }
  setTheme();
  theme.onclick = async () => {
    const value = me.theme === "light" ? "dark" : "light";
    theme.disabled = true;
    try {
      await api("settings", "PUT", { weekly: me.weekly, theme: value });
      me.theme = value;
      setTheme();
      if ($("#prefs select")) $("#prefs select").value = value;
    } catch (err) {
      notice(err.message);
    } finally {
      theme.disabled = false;
    }
  };
  search.innerHTML =
    icon("search", 16) + "<span>Search workspace</span><kbd>Ctrl K</kbd>";
  const input = palette.querySelector("input"),
    results = palette.querySelector(".matches");
  let entries = [];
  search.onclick = () => {
    const m = getModel();
    if (!m) return;
    entries = [
      ...Array.from(document.querySelectorAll("#navigation a"), (a) => [
        a.hash.slice(1),
        a.textContent,
        "Workspace",
      ]),
      ["labs", "Browse labs", "Action"],
      ["sql/play", "SQL Playground", "Tool"],
      ["sql/prep", "CSlash Interview Preparation", "Study"],
      ["linux/terminal", "Terminal Playground", "Tool"],
      ...Object.entries(tracks).flatMap(([key, [name]]) => [
        [key + "/path", name + " roadmap", "Learning path"],
        [key + "/stats", name + " progress", "Statistics"],
      ]),
      ...Object.entries(tracks).flatMap(([k, [title]]) => [
        [k, title, "Pathway"],
        ...m[k].map((u) => [
          k + "/" + u.id,
          u.title,
          [k, u.ticket, u.status].filter(Boolean).join(" · "),
        ]),
      ]),
      ...m.catalog.map((s) => ["scenario/" + s.id, s.title, "Lab"]),
      ...m.articles.map((a) => ["article/" + a.id, a.title, "KMS · " + a.id]),
      ...m.tasks.map((t) => ["board/" + t.id, t.title, "Workboard"]),
      ...m.runs.map((r) => [
        "run/" + r.id,
        r.title || r.scenario,
        r.ticket || "Session",
      ]),
    ];
    input.value = "";
    input.oninput();
    palette.showModal();
    input.focus();
  };
  input.oninput = () => {
    const terms = input.value.toLowerCase().trim().split(/\s+/);
    const matches = entries.filter((row) =>
      terms.every((t) => row.join(" ").toLowerCase().includes(t)),
    );
    results.innerHTML =
      matches
        .map(
          ([path, name, tag]) =>
            `<a href="#${e(path)}"><span>${e(name)}</span><small>${e(tag)}</small></a>`,
        )
        .join("") || "<p>No matching items</p>";
    results.scrollTop = 0;
  };
  palette.onclose = () => {
    results.replaceChildren();
    entries = [];
  };
  palette.onclick = (ev) => {
    if (ev.target.closest("a,button")) palette.close();
  };
  palette.onkeydown = (ev) => {
    const rows = [...results.querySelectorAll("a")],
      i = rows.indexOf(document.activeElement);
    if (ev.key === "Enter" && ev.target === input) {
      ev.preventDefault();
      rows[0]?.click();
    }
    if (["ArrowUp", "ArrowDown"].includes(ev.key)) {
      ev.preventDefault();
      const next = i + (ev.key === "ArrowUp" ? -1 : 1);
      if (next < 0) input.focus();
      else rows[next]?.focus();
    }
  };
}
