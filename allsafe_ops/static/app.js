import {study} from "./study.js";
import {banner,nightShift,skillMap,shiftDesk,deskFilter} from "./night-shift.js";
import { linuxPage } from "./linux.js";
import { serviceQueue, pathways } from "./network-records.js";
import { learningCards, workspace, customize, activity } from "./workspace.js";
import { homelabPage, addProjects } from "./homelab.js";
import { networkPage } from "./network.js";
import { icon } from "./icons.js";
const $ = (s) => document.querySelector(s),
  app = $("#app");
let me,
  model,
  teardown,
  timer,
  generation = 0;
const pages = {
  dashboard: ["Operations Center", "dashboard"],
  desk: ["Service Desk", "ticket"],
  incidents: ["Incident Simulator", "activity"],
  inventory: ["Homelab Inventory", "network"],
  labs: ["Infrastructure Lab", "server"],
  assessment: ["Competency Assessment", "assessment"],
  shift: ["Night Shift", "moon"],
  skills: ["Skill map", "layers"],
  readiness: ["Career readiness", "chart"],
  knowledge: ["Allsafe Knowledge Base", "book"],
  roadmap: ["Analyst Development Program", "roadmap"],
  board: ["Analyst Workboard", "board"],
  mentor: ["Allsafe L2 Support", "mentor"],
  automation: ["Allsafe Automations", "automation"],
  integration: ["Integrations", "plug"],
  admin: ["Administration", "shield"],
  settings: ["Settings", "settings"],
};
const esc = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const link = (page, label, cls = "") =>
  '<a class="' + cls + '" href="#' + esc(page) + '">' + esc(label) + "</a>";
const badge = (v) => '<span class="badge">' + esc(v) + "</span>";
const panel = (name, body) =>
  '<section class="panel"><div class="panel-head"><h2>' +
  esc(name) +
  '</h2></div><div class="panel-body">' +
  body +
  "</div></section>";
const button = (label, id, cls = "") =>
  '<button type="button" class="btn ' +
  cls +
  '" id="' +
  id +
  '">' +
  esc(label) +
  "</button>";
const field = (label, name, value = "", type = "text") =>
  "<label>" +
  esc(label) +
  (type === "textarea"
    ? '<textarea name="' + name + '">' + esc(value) + "</textarea>"
    : '<input name="' +
      name +
      '" type="' +
      type +
      '" value="' +
      esc(value) +
      '">') +
  "</label>";
const select = (label, name, opts, value = "") =>
  "<label>" +
  esc(label) +
  '<select aria-label="' +
  esc(label) +
  '" name="' +
  name +
  '">' +
  opts
    .map(
      (v) =>
        "<option " +
        (v === value ? "selected" : "") +
        ">" +
        esc(v) +
        "</option>",
    )
    .join("") +
  "</select></label>";
const form = (id, body, submit) =>
  '<form class="stack" id="' +
  id +
  '">' +
  body +
  '<button class="btn primary">' +
  esc(submit) +
  "</button></form>";
const heading = (name, sub = "", act = "") =>
  '<div class="page-head"><div><h1>' +
  esc(name) +
  '</h1><p class="muted">' +
  esc(sub) +
  "</p></div>" +
  act +
  "</div>";
const table = (heads, rs, empty) =>
  rs.length
    ? '<div class="table-wrap" tabindex="0"><table><thead><tr>' +
      heads.map((s) => "<th>" + esc(s) + "</th>").join("") +
      "</tr></thead><tbody>" +
      rs
        .map(
          (r) => "<tr>" + r.map((c) => "<td>" + c + "</td>").join("") + "</tr>",
        )
        .join("") +
      "</tbody></table></div>"
    : '<p class="empty-state">' + esc(empty) + "</p>";
function notice(s) {
  $("#toast").textContent = s;
  $("#toast").classList.add("show");
  clearTimeout(notice.timeout);
  notice.timeout = setTimeout(() => {
    $("#toast").textContent = "";
    $("#toast").classList.remove("show");
  }, 5000);
}
function bind(id, fn) {
  const n = document.getElementById(id);
  if (n)
    n.onclick = async () => {
      try {
        await fn();
      } catch (e) {
        notice(e.message);
      }
    };
}
function submit(id, fn) {
  const n = document.getElementById(id);
  n.onsubmit = async (e) => {
    e.preventDefault();
    const b = n.querySelector("button:not([type=button])");
    if (b) b.disabled = true;
    try {
      await fn(Object.fromEntries(new FormData(n)));
    } catch (err) {
      notice(err.message);
    } finally {
      if (b) b.disabled = false;
    }
  };
}
async function api(path, method = "GET", data, headers = {}) {
  const r = await fetch("/api/" + path, {
    method,
    headers: {
      ...(data !== undefined ? { "Content-Type": "application/json" } : {}),
      ...headers,
      "X-CSRF-Token": me?.csrf || "",
    },
    body: data === undefined ? undefined : JSON.stringify(data),
  });
  const j = await r.json();
  if (!r.ok) {
    if (r.status === 401 && me) {
      me = null;
      location.hash = "dashboard";
      login();
    }
    throw Error(
      typeof j.detail === "string" ? j.detail : "Check the submitted fields.",
    );
  }
  return j;
}
function login() {
  model = null;
  $("#palette .matches").replaceChildren();
  $("#custom").replaceChildren();
  setMenu(false);
  document.querySelectorAll("dialog[open]").forEach(d=>d.close());
  document.title = "Analyst sign in · Allsafe Ops";
  document.body.classList.add("signed-out");
  app.innerHTML =
    '<section class="auth-card"><div class="eyebrow">ALLSAFE OPS</div><h1>Analyst sign in</h1><p>Infrastructure Operations · Allsafe Cybersecurity</p>' +
    form(
      "login",
      field("Username", "name") + field("Password", "password", "", "password"),
      "Sign in",
    ) +
    "</section>";
  submit("login", async (data) => {
    await api("login", "POST", data);
    await bootstrap();
  });
}
async function bootstrap() {
  try {
    me = await api("me");
  } catch {
    login();
    return;
  }
  document.body.classList.remove("signed-out");
  document.documentElement.dataset.theme = me.theme;
  $("#identity").textContent = me.name;
  $("#navigation").innerHTML = Object.entries(pages)
    .filter(
      ([k]) =>
        !["integration", "admin"].includes(k) || me.role === "Administrator",
    )
    .map(
      ([k, [label, i]]) =>
        '<a class="nav-link" href="#' +
        k +
        '">' +
        icon(i) +
        "<span>" +
        label +
        "</span></a>",
    )
    .join("");
  for(const a of document.querySelectorAll("#navigation a")) {
    a.title=a.textContent;
    const group={"#dashboard":"Workspace","#shift":"Learning","#integration":"System","#settings":me.role==="Administrator"?null:"System"}[a.hash];
    if(group)a.insertAdjacentHTML("beforebegin",'<div class="nav-group">'+group+'</div>');
  }
  workspace(me, { api, notice, esc }, () => model);
  await route();
}
document.addEventListener("keydown",event=>{
  if(me && (event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==="k"&&!document.querySelector("dialog[open]")){
    event.preventDefault();
    $("#search-all").click();
  }
});
function setMenu(open) {
  document.body.classList.toggle("nav-open", open);
  $("#menu").setAttribute("aria-expanded", String(open));
}
bind("menu", () => {
  const open = !document.body.classList.contains("nav-open");
  setMenu(open);
  if (open) ($("#navigation [aria-current]") || $("#navigation a"))?.focus();
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && document.body.classList.contains("nav-open")) {
    setMenu(false);
    $("#menu").focus();
  }
});
$(".skip-link").addEventListener("click", event => {
  event.preventDefault();
  setMenu(false);
  app.focus();
});
$("#navigation").addEventListener("click", event => {
  const anchor = event.target.closest("a");
  if (anchor && anchor.hash === location.hash) {
    setMenu(false);
    app.focus();
  }
});
window.matchMedia("(max-width: 51rem)").addEventListener("change", () => setMenu(false));
bind("logout", async () => {
  await api("logout", "POST");
  me = null;
  ++generation;
  clearTimeout(timer);
  await teardown?.();
  teardown = null;
  login();
});
function queue(rs) {
  return table(
    ["Ticket / Lab", "Scenario", "Status", "Analyst"],
    rs.map((r) => [
      link("run/" + r.id, r.ticket || "Lab session", "mono"),
      esc(r.title || model.catalog.find((s) => s.id === r.scenario)?.title),
      badge(r.status || r.state),
      esc(r.analyst),
    ]),
    "No sessions yet. Start a scenario in Infrastructure Lab.",
  );
}
function metric(label, value, note) {
  return (
    '<div class="metric"><div class="metric-label">' +
    esc(label) +
    '</div><div class="metric-value">' +
    esc(value) +
    '</div><div class="metric-note">' +
    esc(note) +
    "</div></div>"
  );
}
function dashboard() {
  const open = model.runs.filter(
    (x) => !["failed", "finished"].includes(x.state),
  );
  app.innerHTML =
    heading(
      "Operations Center",
      new Date(model.day).toLocaleDateString("en-US",{weekday:"long",month:"long",day:"numeric",year:"numeric",timeZone:"UTC"}) + " · Asia/Manila",
      '<div class="actions"><button id="customize">'+icon("settings",16)+'Customize</button>'+link("curriculum", "Explore pathways", "btn")+link("labs", "Browse labs", "btn primary")+'</div>',
    ) +
    banner(model,link) + learningCards(model, { esc, link }) + activity(model) +
    '<div class="metric-grid">' +
    metric(
      "Daily ticket quota",
      model.quota + " / 4",
      "Successfully prepared",
    ) +
    metric(
      "Operational slot",
      model.reserved ? "Reserved" : "Available",
      "Across all analysts",
    ) +
    metric(
      "Lab worker",
      model.worker_online ? "Online" : "Offline",
      "Provider heartbeat",
    ) +
    metric(
      "Assessed scenarios",
      model.completed.length,
      "Passed state checks",
    ) +
    '</div><div class="dashboard-grid">' +
    panel("Active work", queue(open)) +
    panel(
      "Lab providers",
      Object.entries(model.providers)
        .map(([k, v]) => "<p>" + esc(k) + " " + badge(v) + "</p>")
        .join("") || "Awaiting worker heartbeat",
    ) +
    panel(
      "Recent tickets",
      queue(model.runs.filter((r) => r.ticket).slice(0, 6)),
    ) +
    panel(
      "Shift activity",
      "<p>Automation " +
        badge(
          model.killed ? "Emergency stop" : model.paused ? "Paused" : "Enabled",
        ) +
        "</p><p>" +
        model.tasks.length +
        " work items · " +
        model.attempts.length +
        " assessment attempts</p>" +
        link(
          "knowledge",
          model.articles.filter((a) => a.status === "Draft").length +
            " drafts to review",
        ),
    ) +
    panel(
      "Recent knowledge",
      model.articles
        .slice(0, 4)
        .map(
          (a) =>
            "<p>" +
            link("article/" + a.id, a.title) +
            " " +
            badge(a.status) +
            "</p>",
        )
        .join("") || "No articles yet.",
    ) +
    panel(
      "Learning this week",
      table(
        ["Validation", "Score"],
        model.attempts
          .filter((a) => new Date(a.at).getTime() >= Date.now() - 7 * 86400000)
          .slice(0, 6)
          .map((a) => [link("run/" + a.run, a.ticket), a.score + "%"]),
        "No validations in the last seven days.",
      ),
    ) +
    panel(
      "Ticket history",
      table(
        ["Manila date", "Created"],
        model.history.map((x) => [esc(x.day), x.n]),
        "No tickets recorded.",
      ),
    ) +
    panel(
      "Notification delivery",
      model.delivery
        .map((x) => "<p>" + esc(x.state) + " · " + x.n + "</p>")
        .join("") || "No events.",
    ) +
    "</div>";
  customize(me, model);
}
function labs() {
  const keys = [
    "mode",
    "difficulty",
    "providers",
    "distributions",
    "competencies",
  ];
  app.innerHTML =
    heading(
      "Infrastructure Lab",
      "Choose a practical scenario and inspect its objectives.",
    ) +
    '<div class="form-grid">' +
    keys
      .map((k) =>
        select(k[0].toUpperCase() + k.slice(1), k, [
          "All",
          ...new Set(model.catalog.flatMap((s) => s[k])),
        ]),
      )
      .join("") +
    '</div><div id="catalog" class="card-grid"></div>';
  function draw() {
    const list = model.catalog.filter((s) =>
      keys.every((k) => {
        const v = $('[name="' + k + '"]').value;
        return v === "All" || [].concat(s[k]).includes(v);
      }),
    );
    $("#catalog").innerHTML =
      list
        .map((s) =>
          panel(
            s.title,
            '<div class="inline">' + badge(s.mode) +
              ' <span class="muted">' +
              esc(s.difficulty) +
              " · " +
              s.estimated_minutes +
              " min</span></div><p>" +
              esc(s.description) +
              "</p>" +
              link("scenario/" + s.id, "View lab", "btn"),
          ),
        )
        .join("") || "No matching scenarios.";
  }
  app.querySelectorAll("select").forEach((n) => (n.onchange = draw));
  draw();
}
function scenario(id) {
  const s = model.catalog.find((x) => x.id === id);
  app.innerHTML =
    heading(s.title, s.description) +
    panel(
      "Exercise brief",
      "<p>" +
        esc(s.mode) +
        " · " +
        esc(s.environment.hostname) +
        " · " +
        esc(s.distributions.join(", ")) +
        "</p>" +
        [...s.objectives, ...s.instructions, ...s.expected_evidence]
          .map((t) => "<p>" + esc(t) + "</p>")
          .join("") +
        "<p>Prerequisites · " +
        esc(s.prerequisites.join(", ") || "None") +
        "</p>" +
        form(
          "start",
          select("Provider", "provider", s.providers) +
            (s.mode === "Practical assessment"
              ? field(
                  "Time limit in minutes (0 for unlimited)",
                  "limit_minutes",
                  0,
                  "number",
                )
              : ""),
          "Start lab",
        ),
    );
  submit("start", async (d) => {
    const r = await api("runs", "POST", {
      scenario: id,
      provider: d.provider,
      limit_minutes: Number(d.limit_minutes || 0),
    });
    location.hash = "run/" + r.id;
  });
}
async function run(id, seq) {
  const d = await api("runs/" + id),
    t = d.ticket,
    r = d.run,
    s = d.scenario;
  if (generation !== seq) return;
  const active = r.state === "active";
  const acts = t
    ? {
        New: [["Assign", "Assigned"]],
        Assigned: [["Start investigation", "In Progress"]],
        "In Progress": [
          ["Validate", "validate"],
          ["On hold", "On Hold"],
          ["Escalate", "Escalated"],
        ],
        Escalated: [["Resume investigation", "In Progress"]],
        "On Hold": [["Resume investigation", "In Progress"]],
        Resolved: [["Close ticket", "close"]],
      }[t.status] || []
    : [];
  if (active)
    acts.push(
      ["Request hint", "hint"],
      [t ? "Reset lab" : "End free practice", "reset"],
    );
  if (r.state === "recovery" && me.role === "Administrator")
    acts.push(["Recover lab", "recover"]);
  const notes = {
    notes: "Investigation notes",
    commands: "Commands executed",
    evidence: "Approved evidence",
    summary: "Resolution summary",
    ...(s.mode === "Change request"
      ? {
          prechecks: "Prechecks",
          postchecks: "Postchecks",
          rollback: "Rollback plan",
        }
      : {}),
  };
  app.innerHTML =
    heading(t?.id || "Lab session", s.title) +
    panel(
      "Assignment",
      badge(t?.status || r.state) +
        " <code>" +
        esc(s.environment.hostname) +
        "</code><p>" +
        esc(r.detail || s.description) +
        "</p>" +
        s.instructions.map((v) => "<p>" + esc(v) + "</p>").join("") +
        '<div class="actions">' +
        (active ? button("Connect terminal", "connect") : "") +
        acts
          .filter((a) => active || a[1] === "recover")
          .map(([l], i) => button(l, "act" + i))
          .join("") +
        '</div><p id="hint"></p><div id="tty"></div>',
    ) +
    (t && active
      ? panel(
          "Investigation record",
          form(
            "notes",
            Object.entries(notes)
              .map(([k, l]) => field(l, k, t[k], "textarea"))
              .join(""),
            "Save notes",
          ),
        )
      : "") +
    panel(
      "Assessment and documentation",
      d.articles
        .map(
          (a) =>
            "<p>" +
            link("article/" + a.id, "Review report · " + a.title) +
            " " +
            badge(a.status) +
            "</p>",
        )
        .join("") +
        d.attempts
          .map(
            (a) =>
              "<p>" +
              a.score +
              "% · " +
              esc(
                JSON.parse(a.results)
                  .map((c) => (c.passed ? "Pass" : "Review") + " · " + c.label)
                  .join(" / "),
              ) +
              "</p>",
          )
          .join("") || "Awaiting validation.",
    ) +
    panel(
      "Audit trail",
      table(
        ["UTC", "Action", "Detail"],
        d.audit.map((a) => [esc(a.at), esc(a.action), esc(a.detail)]),
        "No events.",
      ),
    );
  if ($("#notes"))
    submit("notes", async (v) => {
      await api("runs/" + id + "/notes", "PUT", v);
      notice("Investigation saved.");
    });
  acts
    .filter((a) => active || a[1] === "recover")
    .forEach(([label, action], i) =>
      bind("act" + i, async () => {
        if (
          action === "reset" &&
          !confirm("Reset this disposable guest and its changes?")
        )
          return;
        const reason =
          action === "Escalated" ? prompt("Escalation reason") || "" : "";
        // A status change replaces the assignment. Do not attach a terminal
        // to the previous panel while the new run state is loading.
        const controls = [...app.querySelectorAll("#connect, button[id^=act]")].filter(b => !b.disabled);
        controls.forEach(b => { b.disabled = true; });
        try {
          const out = await api("runs/" + id + "/actions", "POST", {
            action,
            reason,
          });
          if (generation !== seq) return;
          if (out?.hint) $("#hint").textContent = out.hint;
          else await route();
        } finally {
          controls.forEach(b => { b.disabled = false; });
        }
      }),
    );
  bind("connect", async () => {
    const connect = $("#connect"), tty = $("#tty");
    connect.disabled = true;
    const { Terminal, FitAddon } = await import("./vendor/terminal.js").catch((error) => {
      connect.disabled = false;
      throw error;
    });
    if (generation !== seq) return;
    if (!document.querySelector('link[href="/assets/vendor/terminal.css"]')) {
      const css = document.createElement("link");
      css.rel = "stylesheet";
      css.href = "/assets/vendor/terminal.css";
      document.head.append(css);
    }
    const term = new Terminal({ cursorBlink: true, rows: 18 }),
      fit = new FitAddon();
    term.loadAddon(fit);
    tty.style.height = "340px";
    term.open(tty);
    fit.fit();
    const sock = new WebSocket(
      (location.protocol === "https:" ? "wss://" : "ws://") +
        location.host +
        "/terminal/" +
        id,
    );
    sock.binaryType = "arraybuffer";
    sock.onmessage = (e) => term.write(new Uint8Array(e.data));
    const resize = () => {
      fit.fit();
      if (sock.readyState === 1)
        sock.send(JSON.stringify({ size: [term.cols, term.rows] }));
    };
    sock.onopen = () => {
      resize();
      term.focus();
    };
    term.onData((x) => {
      if (sock.readyState === 1) sock.send(new TextEncoder().encode(x));
    });
    const obs = new ResizeObserver(resize);
    obs.observe(tty);
    teardown = () => {
      obs.disconnect();
      sock.close();
      term.dispose();
    };
    sock.onclose = () => {
      connect.disabled = false;
      tty.replaceChildren();
      obs.disconnect();
      term.dispose();
    };
  });
  if (!active && !["failed", "finished", "recovery"].includes(r.state))
    timer = setTimeout(route, 1400);
}
async function library(seq) {
  const d = await api("knowledge");
  if (generation !== seq) return;
  app.innerHTML =
    heading(
      "Allsafe Knowledge Base",
      "Article library and documentation reviews",
      link("article/new", "New article", "btn primary"),
    ) +
    select("View", "kbview", [
      "All articles",
      "Favorites",
      "Recently viewed",
      "Drafts",
    ]) +
    field("Search articles", "search") +
    '<div id="articles"></div>';
  const draw = (list) =>
    ($("#articles").innerHTML = table(
      ["Article", "Type", "Category", "State"],
      list.map((a) => [
        link("article/" + a.id, a.title),
        esc(a.kind),
        esc(a.category),
        badge(a.status),
      ]),
      "No matching articles.",
    ));
  let items = d.articles;
  function filter() {
    const choice = $("[name=kbview]").value;
    let selected = items;
    if (choice === "Favorites") selected = items.filter((a) => a.favorite);
    if (choice === "Drafts")
      selected = items.filter((a) => a.status === "Draft");
    if (choice === "Recently viewed")
      selected = items
        .filter((a) => a.viewed)
        .sort((a, b) => b.viewed.localeCompare(a.viewed));
    draw(selected);
  }
  filter();
  $("[name=kbview]").onchange = filter;
  $("[name=search]").oninput = async (e) => {
    const query = e.target.value;
    const result = await api("knowledge?q=" + encodeURIComponent(query));
    if ($("[name=search]")?.value === query) {
      items = result.articles;
      filter();
    }
  };
}
async function article(id, seq) {
  const meta = await api("knowledge"),
    fresh = id === "new",
    a = fresh
      ? {
          title: "",
          kind: "Personal note",
          category: "Linux / Fundamentals",
          tags: "",
          body: "",
          version: 0,
          can_edit: true,
        }
      : await api("knowledge/" + id);
  const { mountEditor, renderMarkdown } = await import("./knowledge-editor.js");
  if (generation !== seq) return;
  app.innerHTML =
    heading(fresh ? "New article" : a.title, a.status || "Draft") +
    (a.can_edit
      ? form(
          "doc",
          field("Title", "title", a.title) +
            select("Article type", "kind", meta.kinds, a.kind) +
            field("Category", "category", a.category) +
            field("Tags", "tags", a.tags) +
            button("Insert template", "template") +
            '<label>Import Markdown<input type="file" id="md" accept=".md,.txt"></label><div id="editor"></div>',
          "Save draft",
        )
      : '<div id="preview"></div>') +
    (!fresh
      ? panel(
          "Article tools",
          button("Toggle favorite", "fav") +
            (a.can_edit
              ? button("Publish", "publish") +
                button("Delete article", "delete")
              : "") +
            ' <a href="/api/knowledge/' +
            esc(id) +
            '/export">Export Markdown</a><p>' +
            [...a.backlinks, ...a.related]
              .map((x) => link("article/" + x.id, x.title))
              .join(" · ") +
            "</p>" +
            a.files
              .map(
                (f) =>
                  '<p><a href="/api/files/' +
                  esc(f.id) +
                  '">' +
                  esc(f.name) +
                  "</a> " +
                  (a.can_edit
                    ? button("Remove attachment", "remove-" + f.id)
                    : "") +
                  "</p>",
              )
              .join("") +
            (a.can_edit
              ? '<label>Attach file<input id="attach" type="file"></label>' +
                select(
                  "Revision",
                  "version",
                  a.revisions.map((v) => String(v.version)),
                ) +
                button("Compare revision", "diff") +
                button("Restore revision", "restore") +
                '<pre id="delta"></pre>'
              : ""),
        )
      : "");
  async function upload(file) {
    if (fresh) throw Error("Save the article before attaching a file.");
    const res = await fetch(
      "/api/knowledge/" + id + "/files?name=" + encodeURIComponent(file.name),
      { method: "POST", headers: { "X-CSRF-Token": me.csrf }, body: file },
    );
    const j = await res.json();
    if (!res.ok) throw Error(j.detail);
    return j.url;
  }
  if (a.can_edit) {
    for (const file of a.files || [])
      bind("remove-" + file.id, async () => {
        if (confirm("Remove " + file.name + " from this article?")) {
          await api("files/" + file.id, "DELETE");
          document
            .getElementById("remove-" + file.id)
            ?.closest("p")
            ?.remove();
        }
      });
    const ed = await mountEditor($("#editor"), {
      markdown: a.body,
      draftKey: me.id + ":" + id,
      onUpload: upload,
    });
    if (generation !== seq) {
      await ed.destroy();
      return;
    }
    teardown = () => ed.destroy();
    submit("doc", async (v) => {
      const result = await api(
        fresh ? "knowledge" : "knowledge/" + id,
        fresh ? "POST" : "PUT",
        { ...v, version: a.version, body: ed.getMarkdown() },
      );
      ed.clearDraft();
      if (fresh) location.hash = "article/" + result.id;
      else {
        await route();
        notice("Draft saved.");
      }
    });
    bind("template", () =>
      ed.setMarkdown(
        ed.getMarkdown() +
          "\n" +
          (meta.templates[$("[name=kind]").value] || ""),
      ),
    );
    $("#md").onchange = async (e) => {
      const f = e.target.files[0];
      if (f && f.size <= 200000) await ed.setMarkdown(await f.text());
    };
    if ($("#attach"))
      $("#attach").onchange = async (e) => {
        try {
          await upload(e.target.files[0]);
          notice("Attachment saved.");
        } catch (err) {
          notice(err.message);
        }
      };
    bind("publish", async () => {
      if (ed.getMarkdown() !== a.body)
        throw Error("Save your edited draft before publishing.");
      await api("knowledge/" + id + "/publish?version=" + a.version, "POST");
      if (generation === seq) await route();
    });
    bind(
      "diff",
      async () =>
        ($("#delta").textContent =
          (
            await api(
              "knowledge/" + id + "/versions/" + $("[name=version]").value,
            )
          ).diff || "No text changes."),
    );
    bind("restore", async () => {
      await api(
        "knowledge/" +
          id +
          "/restore/" +
          $("[name=version]").value +
          "?current=" +
          a.version,
        "POST",
      );
      await route();
    });
    bind("delete", async () => {
      if (confirm("Delete this article and its attachments?")) {
        await api("knowledge/" + id, "DELETE");
        location.hash = "knowledge";
      }
    });
  } else await renderMarkdown($("#preview"), a.body);
  bind("fav", async () => {
    await api("knowledge/" + id + "/favorite", "POST");
    notice("Favorite updated.");
  });
}
const stages = [
  "Backlog",
  "Ready",
  "In Progress",
  "Practice",
  "Review",
  "Completed",
];
async function board(edit) {
  let t = model.tasks.find((x) => String(x.id) === edit) || {};
  if (edit) {
    app.innerHTML =
      heading(t.id ? "Edit work item" : "New work item") +
      form(
        "task",
        field("Title", "title", t.title) +
          select("Column", "stage", stages, t.stage) +
          select(
            "Priority",
            "priority",
            ["Normal", "High", "Low"],
            t.priority,
          ) +
          field("Deadline", "due", t.due, "date") +
          field("Topic tags", "tags", t.tags) +
          field("Learning platform", "platform", t.platform) +
          field("Estimated minutes", "minutes", t.minutes || 30, "number") +
          select(
            "Scenario",
            "scenario",
            ["", ...model.catalog.map((x) => x.id)],
            t.scenario,
          ) +
          select(
            "Knowledge article",
            "article",
            ["", ...model.articles.map((x) => x.id)],
            t.article,
          ) +
          select(
            "Prerequisite task ID",
            "prerequisite",
            [
              "",
              ...model.tasks
                .filter((x) => x.id !== t.id)
                .map((x) => String(x.id)),
            ],
            String(t.prerequisite || ""),
          ) +
          field("Notes and course progress", "notes", t.notes, "textarea"),
        "Save work item",
      );
    submit("task", async (v) => {
      await api("tasks/" + (t.id || 0), "PUT", {
        ...v,
        due: v.due || null,
        minutes: Number(v.minutes),
        prerequisite: Number(v.prerequisite) || null,
      });
      location.hash = "board";
    });
    return;
  }
  app.innerHTML =
    heading(
      "Analyst Workboard",
      "Move a card between columns or edit its column using the keyboard.",
      link("board/new", "New work item", "btn primary"),
    ) +
    '<div class="kanban" role="region" aria-label="Workboard columns" tabindex="0">' +
    stages
      .map(
        (s) =>
          '<section class="panel" data-column="' +
          s +
          '"><div class="panel-head"><h2>' +
          s +
          '</h2></div><div class="panel-body">' +
          model.tasks
            .filter((t) => t.stage === s)
            .map(
              (x) =>
                '<p draggable="true" data-task="' +
                x.id +
                '">' +
                link("board/" + x.id, x.title) +
                "<br>" +
                esc(x.priority) +
                " · " +
                x.minutes +
                " min</p>",
            )
            .join("") +
          "</div></section>",
      )
      .join("") +
    "</div>";
  app
    .querySelectorAll("[data-task]")
    .forEach(
      (n) =>
        (n.ondragstart = (e) =>
          e.dataTransfer.setData("text/plain", n.dataset.task)),
    );
  app.querySelectorAll("[data-column]").forEach((n) => {
    n.ondragover = (e) => e.preventDefault();
    n.ondrop = async (e) => {
      e.preventDefault();
      const t = model.tasks.find(
        (x) => String(x.id) === e.dataTransfer.getData("text/plain"),
      );
      if (!t) return;
      const { id, uid, completed, ...data } = t;
      try {
        await api("tasks/" + id, "PUT", { ...data, stage: n.dataset.column });
        await route();
      } catch (err) {
        notice(err.message);
      }
    };
  });
}
async function manage(key, seq) {
  if (key === "settings") {
    app.innerHTML =
      heading("Settings", me.name) +
      form(
        "prefs",
        select("Theme", "theme", ["dark", "light"], me.theme) +
          field("Weekly study target (hours)", "weekly", me.weekly, "number"),
        "Save settings",
      ) +
      panel(
        "About Allsafe Ops",
        "An unofficial fictional training environment for Allsafe Cybersecurity, Infrastructure Operations. This project has no affiliation with the television production or any real organization.",
      );
    submit("prefs", async (v) => {
      await api("settings", "PUT", { ...v, weekly: Number(v.weekly) });
      await bootstrap();
    });
    return;
  }
  if (key === "automation") {
    app.innerHTML =
      heading("Allsafe Automations") +
      panel(
        "Generation controls",
        badge(
          model.killed ? "Emergency stop" : model.paused ? "Paused" : "Running",
        ) +
          (me.role === "Administrator"
            ? form(
                "controls",
                select(
                  "Automation",
                  "mode",
                  ["Running", "Paused", "Emergency stop"],
                  model.killed
                    ? "Emergency stop"
                    : model.paused
                      ? "Paused"
                      : "Running",
                ) +
                  field(
                    "Schedule interval in minutes (0 to disable)",
                    "interval",
                    model.interval,
                    "number",
                  ) +
                  field("Scheduler account", "account", me.name),
                "Apply controls",
              )
            : ""),
      );
    if ($("#controls"))
      submit("controls", async (v) => {
        await api("automation", "PUT", {
          paused: v.mode === "Paused",
          killed: v.mode === "Emergency stop",
          interval: Number(v.interval),
          account: v.account,
        });
        await route();
      });
    return;
  }
  if (key === "admin") {
    const d = await api("admin");
    if (generation !== seq) return;
    app.innerHTML =
      heading("Administration") +
      panel(
        "Scenario import",
        form(
          "import",
          field("Reviewed manifest JSON", "source", "", "textarea"),
          "Import for review",
        ) +
          d.imports
            .map(
              (i, n) =>
                "<details><summary>" +
                esc(i.id) +
                "</summary><pre>" +
                esc(i.manifest) +
                "</pre>" +
                (i.enabled
                  ? "Enabled"
                  : button("Approve handler", "approve" + n)) +
                "</details>",
            )
            .join(""),
      ) +
      panel(
        "Application accounts",
        table(
          ["Account", "Role"],
          d.users.map((u) => [esc(u.name), esc(u.role)]),
          "No accounts.",
        ),
      ) +
      panel(
        "Audit log",
        table(
          ["UTC", "Action"],
          d.audit.map((x) => [esc(x.at), esc(x.action)]),
          "No activity.",
        ),
      );
    submit("import", async (v) => {
      await api("imports", "POST", JSON.parse(v.source));
      await route();
    });
    d.imports.forEach((i, n) =>
      bind("approve" + n, async () => {
        await api("imports/" + i.id + "/enable", "POST");
        await route();
      }),
    );
    return;
  }
  const d = await api("integration");
  if (generation !== seq) return;
  app.innerHTML =
    heading("Integrations", "Outbound n8n notifications") +
    panel(
      "Destination",
      esc(
        d.destination ||
          "Set the approved endpoint in the service environment.",
      ) +
        "<p>Header authentication · " +
        (d.auth_configured ? "Configured" : "Unconfigured") +
        "</p>" +
        form(
          "int",
          select(
            "Delivery",
            "enabled",
            ["Disabled", "Enabled"],
            d.enabled ? "Enabled" : "Disabled",
          ) +
            d.types
              .map(
                (t) =>
                  '<label><input type="checkbox" name="' +
                  t +
                  '" ' +
                  (d.subscriptions.includes(t) ? "checked" : "") +
                  "> " +
                  esc(t) +
                  "</label>",
              )
              .join(""),
          "Save subscriptions",
        ) +
        button("Send test event", "test") +
        (d.can_rotate
          ? form(
              "secret",
              field("Replacement header secret", "token", "", "password"),
              "Replace credential",
            )
          : ""),
    ) +
    panel(
      "Delivery history",
      table(
        ["Event", "State", "Result", "Retry"],
        d.events.map((x, i) => [
          esc(x.type),
          badge(x.state),
          esc(x.result),
          x.state === "failed" ? button("Retry", "retry" + i) : "",
        ]),
        "No events.",
      ),
    );
  if ($("#secret"))
    submit("secret", async (v) => {
      await api("integration/rotate", "POST", v);
      await route();
      notice("Credential replaced.");
    });
  submit("int", async (v) => {
    await api("integration", "PUT", {
      enabled: v.enabled === "Enabled",
      subscriptions: d.types.filter((t) => v[t]),
    });
    await route();
  });
  bind("test", async () => {
    await api("integration/test", "POST");
    await route();
  });
  d.events.forEach((x, i) =>
    bind("retry" + i, async () => {
      await api("integration/retry/" + x.id, "POST");
      await route();
    }),
  );
}
async function route(focusContent = false) {
  if (!me) return;
  const seq = ++generation;
  clearTimeout(timer);
  const cleanup = teardown;
  teardown = null;
  await cleanup?.();
  setMenu(false);
  const [key = "dashboard", id, mode] = location.hash.slice(1).split("/");
  try {
    const overview = await api(key === "shift" ? "overview?shift_history=1" : "overview");
    if (seq !== generation) return;
    model = overview;
    const isPathway = Object.hasOwn(pathways, key);
    const parent = isPathway ? "dashboard" :
      { run: "desk", scenario: "labs", article: "knowledge", placements: "assessment", projects: "readiness", curriculum: "dashboard" }[key] || key || "dashboard";
    $("#breadcrumb").textContent = pages[parent]?.[0] || "Operations Center";
    document.querySelectorAll(".nav-link").forEach((n) => {
      const current = n.hash === "#" + parent;
      n.classList.toggle("active", current);
      if (current) n.setAttribute("aria-current", "page");
      else n.removeAttribute("aria-current");
    });
    if (!key || key === "dashboard") dashboard();
    else if (key === "shift" || key === "skills") {
      const view = key === "shift" ? nightShift : skillMap;
      view({app, model, link, panel, api, notice, esc, heading, active: () => seq === generation});
    }
    else if (key === "incidents") {
      app.innerHTML = '<p role="status">Loading private incidents…</p>';
      const { incidents } = await import("./incidents.js");
      const dispose = await incidents({ app, api, esc, heading, panel, link, notice, active: () => seq === generation }, id);
      if (seq === generation) teardown = dispose;
      else dispose?.();
    }
    else if (key === "placements") {
      app.innerHTML = '<p role="status">Loading work samples…</p>';
      const { placements } = await import("./placements.js");
      await placements({ app, api, esc, heading, link, model, notice, active: () => seq === generation }, id, mode);
    }
    else if (key === "curriculum") {
      app.innerHTML = '<p role="status">Loading learning pathways…</p>';
      const { curriculum } = await import("./curriculum.js");
      await curriculum({ app, api, esc, heading, link, active: () => seq === generation }, id);
    }
    else if (key === "projects") {
      app.innerHTML = '<p role="status">Loading private portfolio…</p>';
      const { portfolio } = await import("./portfolio.js");
      await portfolio({ app, api, esc, heading, link, panel, notice, active: () => seq === generation }, id, mode);
    }
    else if (key === "readiness") {
      app.innerHTML = '<p role="status">Loading your evidence…</p>';
      const { readiness } = await import("./readiness.js");
      await readiness({ app, api, esc, heading, link, model, active: () => seq === generation }, id);
    }
    else if (key === "inventory") {
      const { inventory } = await import("./inventory.js");
      await inventory({ app, api, esc, heading, notice, active: () => seq === generation });
    }
    else if (isPathway) {
      $("#breadcrumb").textContent = pathways[key].title;
      const ui = {
        app, api, esc, panel, heading, link, notice, me, model,
        active: () => seq === generation,
      };
      const render = key === "sql"
        ? (await import("./adops/home.js")).sqlPage
        : key === "ai" ? (await import("./ai.js")).aiPage
        : { linux: linuxPage, network: networkPage, homelab: homelabPage, proxmox: homelabPage }[key];
      const clean = await render(ui, id, mode, key);
      if (!ui.active()) {
        clean?.();
        return;
      }
      if (["linux", "network", "sql"].includes(key) && (!id || id === "overview" || /^\d+$/.test(id))) {
        addProjects(ui, key, id === "overview" ? null : id);
      }
      const exitStudy = study(ui, key, id, mode === "assessment");
      teardown = () => {exitStudy?.(); return clean?.();};
      window.scrollTo(0, 0);
    } else if (key === "labs") labs();
    else if (key === "scenario") scenario(id);
    else if (key === "run") await run(id, seq);
    else if (key === "knowledge") await library(seq);
    else if (key === "article") await article(id, seq);
    else if (key === "board") await board(id);
    else if (key === "desk") {
      app.innerHTML =
        heading(
          "Service Desk",
          "Ticket queue and lab session history",
          '<div class="actions">' + link("incidents", "Incident Simulator", "btn") +
            link("labs", "Browse labs", "btn primary") + "</div>",
        ) +
        shiftDesk(model, link) +
        panel("Tickets and sessions", queue(model.runs)) +
        `<div id="practice-queue" class="stack"><div class="inline">
          <label>Find practice tickets<input type="search" placeholder="Ticket ID, title or status"></label>
          <label>Pathway<select><option value="">All pathways</option>${Object.entries(pathways).map(([key, p])=>`<option value="${key}">${p.label}</option>`).join("")}</select></label>
          <output aria-live="polite"></output></div>` +
        Object.keys(pathways).map(track => `<div data-team="${track}">${serviceQueue({ model, panel, link }, track)}</div>`).join("") + "</div>" +
        panel("AdOps incident queue", link("sql/tickets", "Investigate 20 database incidents", "btn"));
      deskFilter(app);
    } else if (key === "assessment")
      app.innerHTML =
        heading(
          "Competency Assessment",
          "Review guest checks or take an independent work sample.",
          '<div class="actions">' + link("placements", "Practical placements", "btn primary") +
            link("readiness", "Career readiness", "btn") +
            link("projects", "Portfolio projects", "btn") +
            '<a class="btn" href="/api/portfolio">Export portfolio</a></div>',
        ) +
        panel(
          "Assessment attempts",
          table(
            ["Ticket", "Result", "Time", "Hints"],
            model.attempts.map((a) => [
              link("run/" + a.run, a.ticket),
              a.score + "%",
              a.seconds + "s",
              a.hints,
            ]),
            "Complete a practical validation to see its result.",
          ),
        );
    else if (key === "roadmap")
      app.innerHTML =
        heading(
          "Analyst Development Program",
          me.weekly +
            " hours per week · " +
            model.completed.length +
            " assessed scenarios",
        ) +
        panel(
          "Learning stages",
          table(
            ["Activity", "Prerequisites", "Progress"],
            model.catalog.map((s) => [
              link("scenario/" + s.id, s.title),
              esc(s.prerequisites.join(", ") || "Entry level"),
              badge(
                model.completed.includes(s.id)
                  ? "Passed"
                  : s.eligible
                    ? "Recommended"
                    : "Locked",
              ),
            ]),
            "No stages.",
          ),
        ) +
        panel(
          "Self-reported learning",
          link("board/new", "Record course progress") +
            "<p>" +
            model.tasks.filter((t) => t.stage === "Completed").length +
            ' completed work items</p><a href="https://linuxupskillchallenge.org/">Linux Upskill Challenge</a>',
        );
    else if (key === "mentor")
      app.innerHTML =
        heading(
          "Allsafe L2 Support",
          "Open your active investigation to request a progressive hint or record an escalation.",
        ) + queue(model.runs.filter((r) => r.state === "active"));
    else if (pages[key]) await manage(key, seq);
    else dashboard();
    if (seq === generation) {
      document.title = (app.querySelector("h1")?.textContent || "Operations Center") + " · Allsafe Ops";
      if (focusContent) { app.focus({ preventScroll: true }); window.scrollTo(0, 0); }
      if (isPathway && mode === "assessment") {
        const target = app.querySelector("#assessment-start");
        target?.focus();
        target?.scrollIntoView();
      }
    }
  } catch (e) {
    if (me && generation === seq) {
      app.innerHTML =
        heading("Workspace unavailable", e.message) +
        link("dashboard", "Operations Center");
      notice(e.message);
    }
  }
}
window.addEventListener("hashchange", () => route(true));
bootstrap();
