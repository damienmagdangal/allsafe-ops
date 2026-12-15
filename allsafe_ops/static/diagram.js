import { icon } from "./icons.js";

// Simulated fault and repair pairs. Indexes refer to devices in the text view.
const changes = {
  1: [1, "Staff WLAN disabled", "Staff WLAN enabled"],
  2: [1, "SW1 offline", "SW1 powered"],
  3: [3, "HTTP 403", "Authorized HTTP 200"],
  4: [1, "100 Mb/s", "1000 Mb/s"],
  5: [1, "No learned entry", "Port 3 learned"],
  6: [0, "169.254.8.2/16", "10.10.20.8/24"],
  7: [2, "Overlapping /24", "192.168.40.77/26"],
  8: [1, "No default router", "fe80::1"],
  9: [2, "SYN ACK missing", "TCP established"],
  10: [2, "127.0.0.1:3000", "10.10.30.10:3000"],
  11: [2, "No free leases", "Reserve .103 for lease"],
  12: [1, "Cached .8", "Refreshed .9"],
  13: [1, "Missing /24", "Via 10.10.10.3"],
  14: [1, "No PAT entry", "100.64.8.2:4010"],
  15: [1, "Profile inactive", "Lab profile active"],
  16: [1, "No local service", "Local HTTP 200"],
  17: [1, "DNS .99", "DNS .53"],
  18: [4, "Guest NIC detached", "Guest NIC attached"],
  19: [1, "No managed trunk", "Tagged trunk"],
  20: [2, "VLAN 20", "VLAN 50", true],
  21: [1, "PVID 30", "PVID 20"],
  22: [2, "Access 10", "Access 20", true],
  23: [2, "OPT1 unassigned", "OPT1 vtnet2"],
  24: [1, "No VLAN gateway", "VLANs 20 and 30"],
  25: [1, "Block first", "Pass HTTPS first"],
  26: [1, "Alias missing", "FILES · .30.10"],
  27: [1, "Forwarding loop", "Unbound upstream"],
  28: [1, "Behind wall · −78 dBm", "Central · −58 dBm"],
  29: [2, "Tag 50 excluded", "Tagged 20, 40, 50"],
  30: [1, "Missing VPN route", "Tunnel 10.60.2.0/24"],
  31: [2, "No reply observed", "ID 42 reply"],
  32: [1, "Scrape failed", "up = 1"],
  33: [1, "Clock skew", "UTC aligned"],
  34: [2, "Incorrect port 2282", "Listener 2283"],
  35: [2, "Read-only export", "Approved writer"],
  36: [1, "MSS exceeds path", "MSS 1360"],
  37: [1, "Shared power loss", "Independent feed"],
  38: [2, "Direct link failed", "Alternate forwarding"],
  39: [1, "eno2 failed", "eno3 active"],
  40: [1, "Wrong policy table", "Table 100 via .3"],
  41: [1, "Area 1", "Area 0 · Full"],
  42: [1, "Primary failed", "VIP moved to B"],
  43: [1, "A returns 503", "Send to healthy B"],
  44: [1, "Unshaped · 208 ms", "95 Mb/s · 32 ms"],
  45: [2, "Default deny", "Scoped TCP 443 pass"],
  46: [2, "Only app=batch", "Allow web and batch"],
  47: [1, "SSH from any", "Limit to jump host"],
  48: [1, "Path B · CRC errors", "Path B · clean cable"],
  49: [1, "NAT route missing", "Private default to NAT"],
  50: [1, "Public DNS answer", "Private 10.61.2.5"],
  51: [2, "No return route", "Office /16 via VPN"],
  52: [1, "Mismatch · exit 1", "Match · exit 0"],
  53: [2, "VLAN 10 removed", "VLAN 10 preserved"],
  54: [2, "Duplicate E1", "Update open E1"],
  55: [2, "Wrong gateway .254", "Gateway .1 and DNS .53"],
  56: [1, "Guest tag missing", "All six VLANs"],
  57: [2, "No return to office", "Office via 10.60.1.1"],
};

// Each entry names a device, its logical role and its incoming physical link.
export function diagram(root, d, e) {
  const nodes = d.diagram.map((x) => x.split("~"));
  const system = Boolean(d.transition);
  const [device, oldValue, newValue, restrict] = system
    ? [d.changedNode, ...d.transition]
    : changes[d.id];
  // Capacity, stale data and policy errors can still forward a packet.
  const degraded =
    !system &&
    [3, 4, 5, 12, 28, 33, 35, 36, 40, 44, 47, 48, 50, 52, 53, 54].includes(
      d.id,
    );
  let before = false;
  const roleAt = (i) => {
    if (i !== device) return nodes[i][1];
    if (before) return oldValue;
    return system || [3, 6, 10, 41].includes(d.id) ? newValue : nodes[i][1];
  };
  const flow = d.flow.length
    ? d.flow
    : nodes.slice(1).map((n, i) => `${i + 1}>${i + 2} ${roleAt(i + 1)}`);
  const steps = flow.map((s) => {
    const [, a, b, label] = s.match(/^(\d+)>(\d+) (.+)$/);
    return { a: +a - 1, b: +b - 1, label };
  });
  root.innerHTML = `<div class="topology">
    <div class="inline"><strong>${system ? "Simulated system" : "Simulated traffic"}</strong><span class="badge">${system ? "No live host" : "No live capture"}</span></div>
    <div class="toolbar"><button data-act="view">${system ? "Dependency view" : "Physical view"}</button><button data-act="state">Before change</button>
    <button aria-label="Zoom in" data-act="in">+</button><button aria-label="Zoom out" data-act="out">−</button>
    <button data-act="reset">Fit</button><button data-act="full">Full screen</button></div>
    <p class="comparison"></p>
    <div class="canvas" tabindex="0" aria-label="Diagram. Drag or scroll to pan. Select a device for details."><div class="drawing"></div></div>
    <div class="toolbar"><button data-act="play">Play flow</button><button data-act="step">${system ? "Next step" : "Next packet"}</button><button data-act="restart">Restart flow</button>
    <span class="small">→ Direction · ✓ Forward · × Block · △ Check</span></div>
    <p class="packet" role="status"></p><div class="callout device"></div>
    <details><summary>Text description</summary><p>Example links and original device details</p><p>${e(d.edges.map(([a, b, label]) => nodes[a][0] + " (" + nodes[a][1] + ") via " + label + " to " + nodes[b][0] + " (" + nodes[b][1] + ").").join(" "))}</p>
    <ol>${steps.map((s) => `<li>${e(nodes[s.a][0])} → ${e(nodes[s.b][0])} · ${e(s.label)}</li>`).join("")}</ol></details></div>`;
  const $ = (s) => root.querySelector(s),
    frame = $(".canvas"),
    drawing = $(".drawing");
  let zoom = 1,
    physical = false,
    index = 0,
    timer,
    drag,
    selected = 0;
  const info = (i) => {
    selected = i;
    const [name, , link] = nodes[i];
    $(".device").innerHTML =
      `<strong>${e(name)}</strong><p>${e(roleAt(i))} · ${e(link || "Origin")}${i === device ? " · " + e(before ? oldValue : newValue) : ""}</p>`;
  };
  function render() {
    const narrow = frame.clientWidth < 650;
    const w = narrow ? 310 : Math.max(nodes.length * 188, 760),
      h = narrow ? nodes.length * 142 : 250;
    const step = before
      ? { a: Math.max(0, device - 1), b: Math.max(1, device), label: oldValue }
      : steps[index];
    const block = before
      ? !restrict && !degraded
      : step.label.startsWith("!") || (restrict && index === steps.length - 1);
    $(".comparison").textContent =
      (before ? "Before" : "After") +
      " · " +
      nodes[device][0] +
      " · " +
      (before ? oldValue : newValue);
    for (const name of ["play", "step"])
      $('[data-act="' + name + '"]').disabled = before;
    const color = block ? "var(--danger)" : "var(--accent)";
    const pos = (i) =>
      narrow ? [155, 62 + 142 * i] : [((i + 0.5) * w) / nodes.length, 119];
    const [x, y] = pos(step.a),
      [xx, yy] = pos(step.b);
    const edge = narrow
      ? `M ${x + 90} ${y} Q 303 ${(y + yy) / 2} ${xx + 90} ${yy}`
      : `M ${x} ${y + 44} Q ${(x + xx) / 2} 237 ${xx} ${yy + 44}`;
    const paths = d.edges
      .map(([a, b]) => {
        const [x, y] = pos(a),
          [u, v] = pos(b);
        if (Math.abs(a - b) === 1) return "M" + x + " " + y + "L" + u + " " + v;
        return narrow ? `M${x} ${y}H22V${v}H${u}` : `M${x} ${y}V26H${u}V${v}`;
      })
      .join(" ");
    drawing.innerHTML = `<svg width="${Math.round(w * zoom)}" height="${Math.round(h * zoom)}" viewBox="0 0 ${w} ${h}" role="group" aria-label="Example architecture">
      <defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="${color}"/></marker></defs>
      <path stroke="var(--border-strong)" stroke-width="2" fill="none" d="${paths}"/>
      ${nodes
        .map(([name, role, link], i) => {
          const [a, b] = pos(i);
          const label = physical
            ? link || (system ? "Start" : "Source interface")
            : roleAt(i);
          return `<foreignObject x="${a - (narrow ? 93 : 80)}" y="${b - 45}" width="${narrow ? 186 : 160}" height="90">
          <button xmlns="http://www.w3.org/1999/xhtml" class="device-node" data-id="${i}" data-changed="${i === device}" aria-pressed="${selected === i}">
          ${icon(i === 0 ? "terminal" : i === nodes.length - 1 ? "server" : "network", 17)}${e(name)}<small>${e(label)}</small></button></foreignObject>`;
        })
        .join("")}
      <path d="${edge}" stroke="${color}" stroke-width="2.5" stroke-dasharray="${block ? "4 4" : "none"}" fill="none" marker-end="url(#arrow)"/>
      ${matchMedia("(prefers-reduced-motion: reduce)").matches ? "" : `<circle r="5" fill="${color}"><animateMotion path="${edge}" dur="1.3s" fill="freeze"/></circle>`}
      </svg>`;
    $(".packet").textContent =
      `${index + 1}/${steps.length} · ${nodes[step.a][0]} → ${nodes[step.b][0]} · ${block ? "× Block" : before && degraded ? "△ Check configuration" : "✓ Forward"} · ${step.label.replace(/^!/, "")}`;
    info(selected);
  }
  function stop() {
    clearInterval(timer);
    timer = null;
    $('[data-act="play"]').textContent = "Play flow";
  }
  function next() {
    if (!root.isConnected) return stop();
    index = before ? 0 : (index + 1) % steps.length;
    render();
  }
  function fit() {
    zoom = Math.min(
      1,
      frame.clientWidth /
        (frame.clientWidth < 650 ? 310 : Math.max(nodes.length * 188, 760)),
    );
    render();
  }
  $(".topology").onfullscreenchange = () => {
    $('[data-act="full"]').textContent = document.fullscreenElement
      ? "Exit full screen"
      : "Full screen";
  };
  root.onclick = async (event) => {
    const b = event.target.closest("button");
    if (!b) return;
    if (b.dataset.id !== undefined) {
      info(+b.dataset.id);
      drawing
        .querySelectorAll("button")
        .forEach((btn) => btn.setAttribute("aria-pressed", btn === b));
      return;
    }
    const act = b.dataset.act;
    if (act === "play" && timer) {
      stop();
      drawing.querySelector("svg").pauseAnimations?.();
      b.textContent = "Resume";
      return;
    }
    if (act === "play" && b.textContent === "Resume") {
      drawing.querySelector("svg").unpauseAnimations?.();
      timer = setInterval(next, 1900);
      b.textContent = "Pause";
      return;
    }
    stop();
    if (act === "restart") {
      index = 0;
      before = false;
      $('[data-act="state"]').textContent = "Before change";
    }
    if (act === "play" || act === "restart") {
      timer = setInterval(next, 1900);
      $('[data-act="play"]').textContent = "Pause";
    }
    if (act === "step") return next();
    if (act === "view") {
      physical = !physical;
      b.textContent = system
        ? physical
          ? "Component view"
          : "Dependency view"
        : physical
          ? "Logical view"
          : "Physical view";
    }
    if (act === "state") {
      before = !before;
      index = 0;
      b.textContent = before ? "After change" : "Before change";
    }
    if (act === "in") zoom = Math.min(3, zoom + 0.25);
    if (act === "out") zoom = Math.max(0.35, zoom - 0.25);
    if (act === "reset") return fit();
    if (act === "full") {
      const box = $(".topology");
      if (document.fullscreenElement) await document.exitFullscreen();
      else {
        try {
          await box.requestFullscreen();
        } catch {
          box.classList.toggle("full-map");
        }
      }
      b.textContent =
        document.fullscreenElement || box.classList.contains("full-map")
          ? "Exit full screen"
          : "Full screen";
      return fit();
    }
    render();
  };
  frame.onpointerdown = (event) => {
    if (event.target.closest("button") || event.pointerType === "touch") return;
    frame.setPointerCapture(event.pointerId);
    drag = [event.clientX + frame.scrollLeft, event.clientY + frame.scrollTop];
  };
  frame.onpointermove = (event) => {
    if (drag) frame.scrollTo(drag[0] - event.clientX, drag[1] - event.clientY);
  };
  frame.onlostpointercapture = () => {
    drag = null;
  };
  const observer = new ResizeObserver(() => {
    if (!root.isConnected) {
      stop();
      observer.disconnect();
    } else fit();
  });
  root.stopDiagram?.();
  root.stopDiagram = () => {
    observer.disconnect();
    stop();
  };
  observer.observe(frame);
  fit();
}
