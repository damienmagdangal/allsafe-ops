import { icon } from "./icons.js";

const example = [
  [
    "host",
    "M70q Gen 4",
    "Host",
    [],
    [],
    "VE 9.2",
    "Example only. Check pveversion -v and the management path.",
  ],
  [
    "isp",
    "Huawei",
    "Router",
    [],
    ["nic"],
    "EG8041X6-10",
    "Confirm the client gateway and cable at both ends.",
  ],
  [
    "disk",
    "Guest pool",
    "Storage",
    ["host"],
    [],
    "local-lvm",
    "Compare pvesm status with the thin pool counters.",
  ],
  [
    "nic",
    "Ethernet",
    "NIC",
    ["host"],
    [],
    "eno1",
    "Verify the physical port with ip -br link.",
  ],
  [
    "br",
    "LAN bridge",
    "Bridge",
    ["nic"],
    [],
    "vmbr0",
    "Check bridge link before assigning an uplink.",
  ],
  [
    "apps",
    "Ubuntu",
    "VM",
    ["disk", "br"],
    [],
    "VM 210",
    "Check the console, filesystem and service logs.",
  ],
  [
    "dns",
    "Pi-hole",
    "Container",
    ["disk", "br"],
    [],
    "CT 211",
    "Verify an internal DNS lookup.",
  ],
  [
    "fw",
    "pfSense",
    "VM",
    ["disk"],
    [],
    "VM 100",
    "Role and bridge assignments unknown. No household routing assumed.",
  ],
  [
    "proxy",
    "Nginx Proxy",
    "Service",
    ["apps", "dns"],
    [],
    "HTTPS",
    "Compare the proxy log with a direct upstream health check.",
  ],
  [
    "media",
    "Jellyfin",
    "Service",
    ["apps"],
    [],
    "TCP 8096",
    "Test media access from the lab client.",
  ],
  [
    "photo",
    "Immich",
    "Service",
    ["apps"],
    [],
    "TCP 2283",
    "Check a test image and the library mount.",
  ],
  [
    "cloud",
    "Nextcloud",
    "Service",
    ["proxy"],
    [],
    "Private URL",
    "Test the private URL and a file download.",
  ],
].map(([id, name, kind, needs, links, address, notes]) => ({
  id,
  name,
  kind,
  needs,
  links,
  address,
  notes,
}));

const glyph = {
  Host: "server",
  VM: "cpu",
  Storage: "database",
  Router: "network",
  Service: "activity",
  Client: "terminal",
  NIC: "plug",
  Container: "layers",
  Bridge: "link",
  Switch: "network",
  VLAN: "network",
  Other: "board",
};

// Each requirement is mandatory. A cable alone is not evidence of a dependency.
export function impact(items, id) {
  const affected = new Set([id]);
  let before;
  do {
    before = affected.size;
    for (const a of items)
      if (a.needs.some((key) => affected.has(key))) affected.add(a.id);
  } while (before !== affected.size);
  return affected;
}

function layout(items) {
  const byId = new Map(items.map((a) => [a.id, a]));
  const ranks = new Map();
  function level(a) {
    if (!ranks.has(a.id))
      ranks.set(
        a.id,
        Math.max(0, ...a.needs.map((k) => level(byId.get(k)) + 1)),
      );
    return ranks.get(a.id);
  }
  const rows = [];
  for (const a of items) (rows[level(a)] ??= []).push(a);
  const width = Math.max(...rows.map((r) => r.length)) * 176 + 58;
  const positions = new Map();
  rows.forEach((r, i) =>
    r.forEach((a, j) =>
      positions.set(a.id, {
        x: width / 2 + (j - (r.length - 1) / 2) * 176,
        y: 58 + i * 116,
      }),
    ),
  );
  return { width, height: rows.length * 116, positions };
}

export async function inventory({ app, api, esc: e, heading, notice, active }) {
  const data = await api("inventory");
  if (!active()) return;
  let items = data.items,
    selected = items[0]?.id,
    drill = null,
    view = "map",
    zoom = innerWidth < 600 ? 0.78 : 1,
    wires = true;
  const get = (id) => items.find((a) => a.id === id);
  const cables = (a) => [
    ...new Set([
      ...a.links,
      ...items.filter((b) => b.links.includes(a.id)).map((b) => b.id),
    ]),
  ];
  app.innerHTML =
    heading(
      "Homelab Inventory",
      "Private workspace · Manual records only. No live connections.",
      `<div class="actions"><button id="load-assets">Import</button><button id="export-assets">${icon("download", 15)} JSON</button><button id="new-asset" class="primary">${icon("plus", 15)} Add asset</button></div>`,
    ) +
    `<div id="estate"></div><dialog id="asset-modal" aria-labelledby="asset-title"></dialog>`;
  const $ = (s) => app.querySelector(s),
    root = $("#estate"),
    dialog = $("#asset-modal");
  const button = (action, label, cls = "") =>
    `<button data-invest="${action}" class="${cls}">${label}</button>`;
  function modal(title, body, submit, handler) {
    dialog.innerHTML = `<form class="stack"><h2 id="asset-title">${e(title)}</h2>${body}<p class="error-text" role="alert"></p><div class="actions"><button class="primary" type="submit">${submit}</button><button type="button" data-cancel>Cancel</button></div></form>`;
    dialog.querySelector("[data-cancel]").onclick = () => dialog.close();
    const form = dialog.querySelector("form");
    form.onsubmit = async (ev) => {
      ev.preventDefault();
      const confirm = ev.submitter || form.querySelector("[type=submit]");
      if (confirm.disabled) return;
      confirm.disabled = true;
      try {
        await handler(new FormData(form));
      } catch (err) {
        form.querySelector('[role="alert"]').textContent = err.message;
      } finally {
        confirm.disabled = false;
      }
    };
    if (!dialog.open) dialog.showModal();
    dialog.querySelector("input, button")?.focus();
  }
  async function save(next, focus) {
    const result = await api("inventory", "PUT", {
      items: next,
      revision: data.revision,
    });
    if (!active()) return;
    data.revision = result.revision;
    items = next;
    selected = focus ?? items[0]?.id;
    if (!focus && innerWidth < 600) zoom = 0.78;
    drill = null;
    dialog.close();
    draw(true);
    notice("Inventory saved.");
  }
  function edit(a) {
    const refs = (label, key, ids) =>
      `<fieldset><legend>${label}</legend><div class="asset-checks">${
        items
          .filter((x) => x !== a)
          .map(
            (x) =>
              `<label><input type="checkbox" name="${key}" value="${x.id}" ${ids.includes(x.id) ? "checked" : ""}>${e(x.name)} · ${x.id}</label>`,
          )
          .join("") || "Add other assets to connect them."
      }</div></fieldset>`;
    modal(
      a ? "Edit asset" : "Add asset",
      `<p>Use labels and example addresses. Never enter passwords or tokens.</p>
    <div class="form-grid"><label>Asset ID<input required name="id" maxlength="40" pattern="[A-Za-z0-9][A-Za-z0-9_.\\-]*" placeholder="vm210" value="${a?.id || ""}" ${a ? "readonly" : ""}></label>
    <label>Name<input required name="name" maxlength="80" value="${e(a?.name)}"></label>
    <label>Type<select name="kind">${data.kinds.map((k) => `<option ${k === a?.kind ? "selected" : ""}>${k}</option>`).join("")}</select></label>
    <label>IP, interface or identifier<input name="address" maxlength="120" value="${e(a?.address)}"></label></div>
    <label>Notes and recovery check<textarea maxlength="500" name="notes">${e(a?.notes)}</textarea></label>
    ${refs("Requires · failure affects this asset", "needs", a?.needs || [])}
    ${refs("Physical connections · no automatic outage", "links", a ? cables(a) : [])}`,
      "Save asset",
      async (f) => {
        const item = Object.fromEntries(f);
        item.name = item.name.trim();
        item.needs = f.getAll("needs");
        item.links = f.getAll("links");
        const next = items.map((x) =>
          x === a
            ? item
            : { ...x, links: x.links.filter((k) => k !== item.id) },
        );
        if (!a) next.push(item);
        await save(next, item.id);
      },
    );
  }
  function preview(assets, sample = false) {
    modal(
      sample ? "Load M70q example" : "Review import",
      `<p>${sample ? "All relationships and identifiers are examples. Verify them before planning changes." : ""} ${assets.length} assets. ${items.length ? `This replaces your ${items.length} saved assets. Export your JSON first to keep a copy.` : ""}</p>
      <div class="asset-checks">${assets.map((a) => `<p>${e(a.name)} · ${a.kind} · ${a.id}</p>`).join("")}</div>`,
      items.length ? "Replace inventory" : "Save inventory",
      () => save(assets),
    );
  }
  $("#load-assets").onclick = () =>
    modal(
      "Import inventory",
      `<p>Use UTF-8 CSV or a JSON array. Limit the file to 1.5 MB and 120 assets. Include all referenced IDs.</p>
  <p>Types · ${data.kinds.join(", ")}</p>
  <pre>id,name,kind,address,notes,needs,links
pve,M70q,Host,lab.test,,,
vm1,Ubuntu,VM,VM 210,,pve,
web,Portal,Service,HTTPS,,vm1;pve,</pre>
  <p>Separate IDs with semicolons. Only needs affects recovery order.</p>
  <label>Inventory file<input required type="file" accept=".csv,.json" name="upload"></label>`,
      "Review import",
      async (f) => {
        const file = f.get("upload");
        if (file.size > 1500000) throw Error("Use a file up to 1.5 MB.");
        const format = file.name.split(".").pop().toLowerCase();
        const assets = await api("inventory/preview", "POST", {
          format,
          content: await file.text(),
        });
        if (active() && dialog.open) preview(assets);
      },
    );
  $("#new-asset").onclick = () => edit();
  $("#export-assets").onclick = () => {
    const a = document.createElement("a");
    a.download = "allsafe-inventory.json";
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify(items)], { type: "application/json" }),
    );
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };

  const state = (a) =>
    !drill
      ? ""
      : drill.down.has(a.id)
        ? a.id === drill.fault
          ? "Offline"
          : "Affected"
        : drill.all.has(a.id)
          ? "Verified"
          : "Unaffected";
  const pick = (id) => `<button data-node="${id}">${e(get(id).name)}</button>`;
  function graph() {
    const { width, height, positions } = layout(items);
    const edges = [],
      seen = new Set();
    function path(from, to, cable) {
      const a = positions.get(from),
        b = positions.get(to);
      const key = [from, to].sort().join("/");
      if (cable && seen.has(key)) return;
      if (cable) seen.add(key);
      const y = a.y + 36,
        end = b.y - 38,
        mid = (y + end) / 2;
      const lane = a.x < width / 2 ? 12 : width - 12;
      const route =
        !cable && end - y > 60
          ? `M${a.x} ${y} V${y + 12} H${lane} V${end - 12} H${b.x} V${end}`
          : cable
            ? `M${a.x} ${a.y} Q${Math.max(a.x, b.x) + 55} ${Math.min(a.y, b.y) - 84} ${b.x} ${b.y}`
            : `M${a.x} ${y} C${a.x} ${mid} ${b.x} ${mid} ${b.x} ${end}`;
      edges.push(
        `<path d="${route}" class="${cable ? "wire" : drill?.down.has(from) ? "lost" : "dependency"} ${[from, to].includes(selected) ? "trace" : ""}" ${cable ? "" : 'marker-end="url(#end-arrow)"'}/>`,
      );
    }
    for (const a of items) {
      if (wires) a.links.forEach((k) => path(k, a.id, true));
      a.needs.forEach((k) => path(k, a.id, false));
    }
    return `<div class="map-scroll" tabindex="0" aria-label="Dependency map. Scroll to explore or use list view.">
      <div class="estate-graph" style="width:${width}px;height:${height}px;zoom:${zoom}">
      <svg width="${width}" height="${height}" aria-hidden="true"><defs><marker id="end-arrow" orient="auto" refX="5" refY="3" markerWidth="6" markerHeight="6"><path fill="var(--muted)" d="M0 0L6 3L0 6Z"/></marker></defs>${edges.join("")}</svg>
      ${items
        .map((a) => {
          const { x, y } = positions.get(a.id);
          return `<button data-node="${a.id}" aria-pressed="${a.id === selected}" data-state="${state(a)}" style="left:${x - 78}px;top:${y - 36}px" title="${e(a.name)} · ${e(a.address)}">${icon(glyph[a.kind], 20)}<span><small>${state(a) || a.kind}</small><strong>${e(a.name)}</strong><small>${e(a.address || a.id)}</small></span></button>`;
        })
        .join("")}</div></div>`;
  }

  function detail() {
    const a = get(selected);
    const rows = (label, ids) =>
      `<div><p class="meta">${label}</p><div class="asset-refs">${ids.map(pick).join("") || "None recorded"}</div></div>`;
    return `<div class="stack asset-detail"><div class="inline"><span class="eyebrow">${a.kind} · ID ${a.id}</span>${button("edit", "Edit")}</div><div><h2>${e(a.name)}</h2><code>${e(a.address)}</code></div><p>${e(a.notes)}</p>
    ${rows("Requires", a.needs)}${rows(
      "Direct dependents",
      items.filter((b) => b.needs.includes(a.id)).map((b) => b.id),
    )}${rows("Physical links", cables(a))}
    ${!drill ? `<p>${impact(items, a.id).size - 1} other assets depend on this asset.</p>${button("simulate", icon("activity") + " Simulate outage", "primary")}${button("delete", "Delete asset")}` : ""}</div>`;
  }
  async function saveRunbook(session) {
    if (session.down.size || session.saving || session.draft) return;
    session.saving = true;
    try {
      const steps = session.log.map((id, n) => {
        const asset = get(id);
        return `${n + 1}. Check ${asset.kind} \`${id}\`. Required assets: ${asset.needs.join(", ") || "none"}.`;
      });
      const article = await api("knowledge", "POST", {
        kind: "Runbook",
        title: "Simulated recovery · " + session.fault,
        category: "Homelab Inventory",
        tags: "homelab simulation recovery",
        body: [
          "## Impact",
          `Simulated failure of \`${session.fault}\`. Affected assets including the source: ${session.all.size}.`,
          "## Dependency checks",
          steps.join("\n"),
          "## Review",
          `Blocked attempts: ${session.errors}. All simulated checks passed. No live equipment was tested.`,
          "## Before live work",
          "Verify the map. Confirm backups, console access, change approval and a rollback plan. Check service access from a client after recovery.",
        ].join("\n\n"),
      });
      session.draft = article.id;
      if (active() && drill === session) {
        draw();
        $(".outage a").focus();
      }
    } catch (err) {
      if (active()) notice(err.message);
    } finally {
      session.saving = false;
    }
  }
  function recovery() {
    const left = drill.down.size;
    return `<section class="outage stack"><div class="inline"><h2>${left ? "Outage simulation" : "Recovery complete"} · ${e(get(drill.fault).name)}</h2>${button("stop", "End simulation")}</div>
      <p>${drill.all.size - left} of ${drill.all.size} verified · ${drill.errors} blocked checks. ${left ? "Restore each requirement before its dependents. Select an asset below to test recovery." : "All affected assets passed the simulated dependency checks."}</p>
      <div class="actions">${items
        .filter((a) => drill.down.has(a.id))
        .map((a) => button("repair-" + a.id, "Restore " + e(a.name)))
        .join("")}</div>
      <p role="status">${e(drill.message)}</p>${drill.log.length ? `<p>Verified in order · ${drill.log.map((id) => e(get(id).name)).join(" → ")}</p>` : ""}
      ${left ? "" : drill.draft ? `<a href="#article/${e(drill.draft)}">Review recovery draft</a>` : `<small>Save the asset IDs, types and recovery order in a private KMS draft. Addresses and notes stay in your inventory.</small>${button("runbook", "Save recovery draft", "primary")}`}</section>`;
  }
  function draw(center = false) {
    $("#export-assets").disabled = !items.length;
    $("#new-asset").disabled = $("#load-assets").disabled = !!drill;
    if (!items.length) {
      root.innerHTML = `<section class="map-intro stack">${icon("network", 46)}<h2>Map your first service</h2><p>Start with your own assets or explore a fictional M70q lab. Trace cables, inspect service dependencies and rehearse an outage.</p><div class="actions">${button("sample", "Load M70q example", "primary")}${button("manual", "Start from scratch")}</div></section>`;
      return;
    }
    const prev = $(".map-scroll");
    const oldX = prev?.scrollLeft,
      oldY = prev?.scrollTop,
      oldList = $(".asset-list")?.scrollTop;
    root.innerHTML = `${drill ? recovery() : ""}<div class="asset-layout">
    <section class="panel"><div class="panel-head"><h2>Dependency map · ${items.length}</h2><div class="actions">${button("view", view === "map" ? "List view" : "Map view")}
    ${view === "map" ? button("out", "− Zoom") + button("in", "+ Zoom") : ""}</div></div>
    <div class="asset-controls"><label>Inspect asset<select id="asset-jump">${items.map((a) => `<option value="${a.id}" ${a.id === selected ? "selected" : ""}>${e(a.name)} · ${a.id}</option>`).join("")}</select></label>
    <label><input id="wires" type="checkbox" ${wires ? "checked" : ""}> Physical links</label></div>
    ${view === "map" ? graph() : `<div class="asset-list">${items.map((a) => `<button data-node="${a.id}" aria-pressed="${a.id === selected}"><b>${e(a.name)} · ${a.kind} · ${a.id} ${state(a)}</b><span>Requires ${e(a.needs.join(", ") || "—")} ${wires ? " · Linked to " + e(cables(a).join(", ") || "—") : ""}</span></button>`).join("")}</div>`}
    <div class="asset-caption">↓ Required by · Dashed line = physical connection only. All failures are simulations.</div></section>
    <aside class="panel">${detail()}</aside></div><div class="inline asset-caption">Save changes only after you end a simulation. ${button("sample", "Load M70q example")}</div>`;
    if (drill)
      for (const b of root.querySelectorAll(
        '[data-invest="edit"],[data-invest="sample"]',
      ))
        b.disabled = true;
    $("#asset-jump").onchange = (ev) => {
      selected = ev.target.value;
      draw(true);
      $("#asset-jump").focus({ preventScroll: true });
    };
    $("#wires").onchange = (ev) => {
      wires = ev.target.checked;
      draw();
      $("#wires").focus({ preventScroll: true });
    };
    const scroller = $(".map-scroll");
    if (scroller) {
      const node = scroller.querySelector('[aria-pressed="true"]');
      scroller.scrollTo(
        !prev && !center
          ? (scroller.scrollWidth - scroller.clientWidth) / 2
          : center || !prev
            ? (node.offsetLeft + 78) * zoom - scroller.clientWidth / 2
            : oldX,
        center
          ? (node.offsetTop + 36) * zoom - scroller.clientHeight / 2
          : oldY || 0,
      );
    } else {
      const list = $(".asset-list");
      const node = list.querySelector('[aria-pressed="true"]');
      list.scrollTop =
        center || oldList == null
          ? node.offsetTop - list.clientHeight / 2
          : oldList;
    }
  }
  root.onclick = (ev) => {
    const b = ev.target.closest("button");
    if (!b) return;
    const action = b.dataset.invest;
    if (b.dataset.node) {
      selected = b.dataset.node;
      draw(true);
      root
        .querySelector(`[data-node="${selected}"]`)
        .focus({ preventScroll: true });
      if (matchMedia("(max-width: 900px)").matches) {
        const detail = $(".asset-detail");
        detail.tabIndex = -1;
        detail.focus({ preventScroll: true });
        detail.scrollIntoView({ block: "start" });
      }
      return;
    }
    if (action === "manual") return edit();
    if (action === "sample") return preview(example, true);
    if (action === "edit") return edit(get(selected));
    if (action === "delete") {
      if (items.some((a) => a.needs.includes(selected)))
        return notice(
          "Edit dependent assets first. Remove this requirement before deleting it.",
        );
      return modal(
        "Delete asset?",
        `<p>Remove ${e(get(selected).name)} and its physical links from this inventory?</p>`,
        "Delete",
        () =>
          save(
            items
              .filter((a) => a.id !== selected)
              .map((a) => ({
                ...a,
                links: a.links.filter((k) => k !== selected),
              })),
          ),
      );
    }
    if (action === "view") view = view === "map" ? "list" : "map";
    if (action === "in" || action === "out")
      zoom = Math.min(
        1.6,
        Math.max(0.5, zoom + (action === "in" ? 0.15 : -0.15)),
      );
    if (action === "simulate") {
      const all = impact(items, selected);
      drill = {
        all,
        down: new Set(all),
        fault: selected,
        errors: 0,
        log: [],
        message: "No equipment will change.",
      };
    }
    if (action === "runbook") return saveRunbook(drill);
    if (action === "stop") drill = null;
    if (action.startsWith("repair-")) {
      selected = action.slice(7);
      const a = get(selected),
        missing = a.needs.filter((k) => drill.down.has(k));
      if (missing.length) {
        drill.errors++;
        drill.message = `Blocked · ${a.name} still requires ${missing.map((k) => get(k).name).join(", ")}.`;
      } else {
        drill.down.delete(selected);
        drill.log.push(selected);
        drill.message = `Verified · ${a.name}. ${a.notes}`;
      }
    }
    draw(true);
    if (action === "simulate") root.scrollIntoView();
    (
      root.querySelector(`[data-invest="${action}"]`) ||
      root.querySelector(".outage .actions button, .outage button")
    )?.focus({ preventScroll: true });
  };
  draw();
}
