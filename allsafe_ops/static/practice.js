// Browser-only simulations. Never dispatch learner input to a shell or network.
function ipv4(value) {
  const octets = value.trim().split(".");
  if (
    octets.length !== 4 ||
    octets.some((s) => !/^(0|[1-9]\d{0,2})$/.test(s) || +s > 255)
  )
    throw Error("Use four decimal IPv4 octets from 0 to 255.");
  return octets.reduce((acc, s) => 256 * acc + Number(s), 0);
}
const format = (v) => [24, 16, 8, 0].map((b) => (v >>> b) & 255).join(".");
const binary = (v) =>
  format(v)
    .split(".")
    .map((x) => (+x).toString(2).padStart(8, "0"))
    .join(".");
export function subnet(value) {
  const [ip, p, ...rest] = value.trim().split("/");
  if (rest.length || !/^(0|[1-9]\d?)$/.test(p) || +p > 32)
    throw Error("Use a CIDR prefix from /0 to /32.");
  const address = ipv4(ip),
    size = 2 ** (32 - p),
    network = Math.floor(address / size) * size;
  const last = network + size - 1,
    offset = p < 31 ? 1 : 0;
  return {
    address,
    network,
    last,
    prefix: +p,
    mask: 2 ** 32 - size,
    first: network + offset,
    end: last - offset,
  };
}
function contains(s, ip) {
  return ip >= s.network && ip <= s.last;
}
export function route(lines, destination) {
  const ip = ipv4(destination);
  return lines
    .trim()
    .split("\n")
    .map((line) => {
      const parts = line.trim().split(/\s+/);
      if (parts.length !== 3 || !/^\d+$/.test(parts[2]))
        throw Error("Use prefix, next hop and numeric metric.");
      const s = subnet(parts[0]);
      if (s.address !== s.network)
        throw Error("Use a network prefix with zero host bits.");
      if (parts[1] !== "direct") ipv4(parts[1]);
      return { ...s, metric: Number(parts[2]), hop: parts[1] };
    })
    .filter((s) => contains(s, ip))
    .sort((a, b) => b.prefix - a.prefix || a.metric - b.metric)[0];
}
function port(s, max = 65535) {
  if (!/^[1-9]\d*$/.test(s) || +s > max)
    throw Error("Use a number from 1 to " + max + ".");
  return Number(s);
}
export function firewall(lines, source, destination, protocol, target) {
  const src = ipv4(source),
    dst = ipv4(destination),
    service = port(target);
  const rules = lines
    .trim()
    .split("\n")
    .filter(Boolean)
    .map((line) => {
      const [action, a, b, proto, p, ...more] = line.trim().split(/\s+/);
      if (
        more.length ||
        !["allow", "block"].includes(action) ||
        !["TCP", "UDP", "any"].includes(proto)
      )
        throw Error(
          "Use allow or block, source, destination, TCP/UDP/any and port.",
        );
      const match = (s, v) =>
        s === "any" || contains(subnet(s.includes("/") ? s : s + "/32"), v);
      const from = match(a, src),
        to = match(b, dst),
        serviceMatch = p === "any" || port(p) === service;
      return {
        action,
        matches:
          from && to && (proto === "any" || proto === protocol) && serviceMatch,
      };
    });
  const i = rules.findIndex((r) => r.matches);
  return i < 0
    ? "BLOCK · Default deny. No rule matched."
    : rules[i].action.toUpperCase() +
        " · Rule " +
        (i + 1) +
        " matched first. Later rules do not apply.";
}
export function switchTest(ports, from, to, tag) {
  const a = ports[from],
    b = ports[to];
  const vlan = tag ? port(tag, 4094) : a.pvid;
  if (tag ? !a.tags.includes(vlan) : a.access !== vlan)
    return "BLOCK · Check ingress membership and PVID for VLAN " + vlan;
  if (b.tags.includes(vlan)) return "PASS · Tagged VLAN " + vlan + " on egress";
  if (b.access === vlan) return "PASS · Untagged on egress for VLAN " + vlan;
  return "BLOCK · Destination port excludes VLAN " + vlan;
}
const packets = [
  [
    "ARP",
    "Ethernet dst ff:ff:ff:ff:ff:ff · Who has 10.10.20.1?",
    "The sender needs a local MAC address.",
  ],
  [
    "UDP",
    "IPv4 protocol 17 · 0.0.0.0:68 → 255.255.255.255:67 · Discover",
    "DHCP uses UDP ports 67 and 68.",
  ],
  [
    "DNS",
    "ID 0x12 · QR=0 · QTYPE=A · files.home.arpa",
    "QR=0 marks the question. Match the ID to the reply.",
  ],
  [
    "TCP",
    "SYN seq=40 → SYN ACK ack=41 → ACK",
    "The SYN consumes one sequence number.",
  ],
  [
    "ICMP",
    "IPv4 protocol 1 · type 3 code 4 · MTU 1400",
    "The router needs a smaller packet or fragmentation.",
  ],
];
function terminal(root, d, e, buttons, field) {
  if (d.id !== 55 && d.id !== 17) {
    const cmds = d.command
      .split("\n")
      .filter((cmd) => cmd && !cmd.startsWith("#"));
    root.innerHTML = `<h3>Simulated console · ${e(d.title)}</h3>
      <p>Select a read-only example or type evidence. This console uses the supplied records. It does not run commands.</p>
      <pre class="net-evidence" role="log"></pre><form>${field("Command or query", "cmd", "evidence")}<div class="actions"><button>Inspect</button></div></form>
      <div class="actions">${(d.id === 52 ? ["valid", "mismatch", "malformed"] : cmds).map((c) => `<button type="button" data-cmd="${e(c)}">${e(c)}</button>`).join("")}</div>`;
    const form = root.querySelector("form"),
      log = root.querySelector("pre");
    const outputs = {
      2: ["eth0 DOWN NO-CARRIER · SW1 power loss"],
      4: [
        "Speed: 100Mb/s · Duplex: Full · Link detected: yes",
        "eno1 RX errors: 0 · TX errors: 0",
      ],
      8: [
        "eth0 inet6 2001:db8:20::8/64",
        "default via fe80::1 dev eth0",
        "fe80::1 dev eth0 lladdr 02:00:00:00:00:01 REACHABLE",
      ],
      10: ["LISTEN 0 4096 127.0.0.1:3000", "HTTP/1.1 200 OK"],
      15: [
        "ens18:connected:Lab",
        "ipv4.method: auto",
        "ens18 UP 10.10.20.8/24",
      ],
      16: [
        "Wi-Fi IPv4DefaultGateway 192.168.3.1",
        "default via 172.25.0.1 dev eth0",
        "nameserver 172.25.0.1",
        "HTTP/1.1 200 OK",
      ],
      18: [
        "eno1 UP · enp2s0 DOWN",
        "eno1 master vmbr0",
        "eno1 1 PVID Egress Untagged",
        "iface vmbr0 inet static · bridge-ports eno1",
        d.evidence,
        "No containers in the example.",
      ],
      23: [
        d.evidence,
        "vtnet0 WAN …01 · vtnet2 OPT1 …03",
        "default 192.168.3.1 UGS vtnet0",
      ],
      28: ["State: connected · Channel: 36 · Signal: 78%"],
      32: [
        "8000000 bits/s for a steady sample",
        "Empty result. The scrape succeeded.",
      ],
      33: [
        "System clock synchronized: yes",
        "10:00:02 UTC · request 71 status 502",
      ],
      34: ["HTTP/1.1 502 Bad Gateway", "LISTEN 0 4096 10.10.30.12:2283"],
      36: ["Receiver 94 Mbits/sec", "pmtu 1400"],
      37: ["RX bytes 6000000000 · 10 seconds after a zero baseline"],
      39: [d.evidence, "bond0 UP · RX errors 0"],
      42: ["carp: MASTER on B", "No established sessions in this snapshot."],
      44: ["qdisc fq_codel · backlog 1200b 1p"],
      54: ["No failed scrapes", "edge1 8 new errors"],
    };
    const fixtures = {
      valid: '{"name":"files","ok":true} · exit 0',
      mismatch: '{"name":"files","ok":false} · exit 1',
      malformed: '{"error":"invalid inventory"} · exit 2',
    };
    form.onsubmit = (ev) => {
      ev.preventDefault();
      const input = form.elements.cmd.value.trim(),
        i = cmds.indexOf(input);
      const result =
        input === "evidence"
          ? d.evidence
          : d.id === 52 && Object.hasOwn(fixtures, input)
            ? fixtures[input]
            : i >= 0
              ? outputs[d.id]?.[i] || d.evidence
              : "Use a listed example.";
      log.textContent += "$ " + input + "\n" + result + "\n";
      log.scrollTop = log.scrollHeight;
    };
    root.querySelectorAll("[data-cmd]").forEach(
      (b) =>
        (b.onclick = () => {
          form.elements.cmd.value = b.dataset.cmd;
          form.requestSubmit();
        }),
    );
    return;
  }
  const incident = d.id === 55;
  const broken = new Set(["route", "dns"]);
  const commands = () => ({
    "ip -br addr": "eth0 UP 10.10.30.25/24",
    "ip route":
      "10.10.30.0/24 dev eth0\ndefault via 10.10.30." +
      (broken.has("route") ? "254" : "1"),
    "cat /etc/resolv.conf":
      "nameserver 10.10.30." + (broken.has("dns") ? "99" : "53"),
    "ping gateway": "10.10.30.1 replies on the local link.",
    "ping service": broken.has("route")
      ? "No reply from 10.10.20.8"
      : "3 replies from 10.10.20.8",
    "dig files": broken.has("dns")
      ? "Resolver timeout"
      : "files.home.arpa. A 10.10.20.8",
    "curl files": broken.size ? "Connection failed" : "HTTP/1.1 200 OK",
    "fix route": () => {
      broken.delete("route");
      return "Default gateway now 10.10.30.1";
    },
    "fix dns": () => {
      broken.delete("dns");
      return "Resolver now 10.10.30.53";
    },
    reset: () => {
      broken.add("route");
      broken.add("dns");
      return "Restored both faults.";
    },
  });
  root.innerHTML = `<h3>Simulated terminal</h3><p>Use evidence to inspect this topic. Use the other commands for the ${incident ? "incident" : "optional connectivity drill"}.</p>
    <p>Server 10.10.30.25/24 · Router .1 · DNS .53 · Service 10.10.20.8</p>
    <pre class="net-evidence" role="log"></pre><form>${field("Command", "cmd", "evidence")}<div class="actions"><button>Run</button></div></form>
    <p class="small">evidence · ${e(Object.keys(commands()).join(" · "))}</p>${buttons("Next diagnostic hint")}`;
  const log = root.querySelector("pre"),
    form = root.querySelector("form");
  let i = 0;
  form.onsubmit = (event) => {
    event.preventDefault();
    const cmd = form.elements.cmd.value.trim(),
      options = commands();
    const res =
      cmd === "evidence" || cmd === d.command
        ? d.evidence
        : Object.hasOwn(options, cmd)
          ? options[cmd]
          : "Unknown simulation command. Use the listed commands.";
    log.textContent += `$ ${cmd}\n${typeof res === "function" ? res() : res}\n`;
    log.scrollTop = log.scrollHeight;
  };
  root.querySelector("[data-index]").onclick = () => {
    log.textContent += [
      "Check the subnet with ip -br addr.\n",
      "Compare ip route with the router address. Use fix route.\n",
      "Compare the resolver with .53. Use fix dns, then curl files.\n",
    ][Math.min(i++, 2)];
    log.scrollTop = log.scrollHeight;
  };
}
export function practice(root, d, e) {
  const field = (name, key, value, area = false) =>
    `<label>${e(name)}${area ? `<textarea name="${key}">${e(value)}</textarea>` : `<input name="${key}" value="${e(value)}">`}</label>`;
  const select = (name, key, list) =>
    `<label>${name}<select name="${key}">${list.map((s) => `<option>${s}</option>`).join("")}</select></label>`;
  const buttons = (...names) =>
    '<div class="actions">' +
    names
      .map((n, i) => `<button type="button" data-index="${i}">${n}</button>`)
      .join("") +
    "</div>";
  const value = (k) => root.querySelector('[name="' + k + '"]').value.trim();
  let action;
  if (d.tool === "subnet") {
    root.innerHTML =
      field("IPv4 address / prefix", "cidr", "192.168.40.77/26") +
      field("Your network address", "guess", "") +
      buttons("Calculate", "New problem", "Check network");
    action = (i) => {
      if (i === 1) {
        root.querySelector('[name="cidr"]').value =
          "10.10." +
          Math.floor(Math.random() * 255) +
          "." +
          Math.floor(Math.random() * 256) +
          "/" +
          (16 + Math.floor(Math.random() * 15));
        root.querySelector('[name="guess"]').value = "";
        return "Find the network address.";
      }
      const s = subnet(value("cidr"));
      if (i === 2)
        return ipv4(value("guess")) === s.network
          ? "Correct. Host bits are zero."
          : "Retry. Clear all host bits.";
      return `Network ${format(s.network)}/${s.prefix}\nBroadcast ${s.prefix < 31 ? format(s.last) : "None for a point-to-point /31 or host /32"}\nRange ${format(s.first)} – ${format(s.end)}\nMask ${format(s.mask)}\nIP   ${binary(s.address)}\nMask ${binary(s.mask)}`;
    };
  } else if (d.tool === "route") {
    root.innerHTML =
      field(
        "Routes · network/prefix next-hop metric",
        "routes",
        "0.0.0.0/0 10.10.10.1 1\n10.60.0.0/16 10.10.10.2 10\n10.60.2.0/24 10.10.10.3 50",
        true,
      ) +
      field("Destination IP", "ip", "10.60.2.7") +
      buttons("Find route");
    action = () => {
      const r = route(value("routes"), value("ip"));
      return r
        ? `Next hop ${r.hop} · longest prefix /${r.prefix} · lowest matching metric ${r.metric} in that prefix`
        : "No matching route.";
    };
  } else if (d.tool === "firewall") {
    root.innerHTML =
      field(
        "New connections · one rule per line in evaluation order",
        "rules",
        "allow 10.10.20.0/24 10.10.30.10 TCP 443\nblock any any any any",
        true,
      ) +
      '<div class="split">' +
      field("Source", "src", "10.10.20.8") +
      field("Destination", "dst", "10.10.30.10") +
      select("Protocol", "proto", ["TCP", "UDP"]) +
      field("Destination port", "port", "443") +
      "</div>" +
      buttons("Test packet", "Reverse rule order");
    action = (i) => {
      if (i)
        root.querySelector("textarea").value = value("rules")
          .split("\n")
          .reverse()
          .join("\n");
      return firewall(
        value("rules"),
        value("src"),
        value("dst"),
        value("proto"),
        value("port"),
      );
    };
  } else if (d.tool === "vlan") {
    const ports = ["1", "2", "3", "4"];
    root.innerHTML =
      "<p>One switch · Enter a PVID, untagged VLAN or dash, then tagged VLANs separated by commas. Use a dash for none.</p>" +
      ports
        .map((p, i) =>
          field(
            "Port " + p,
            "p" + p,
            ["1 - 10,20,30,40,50,60", "20 20 -", "30 30 -", "20 20 -"][i],
          ),
        )
        .join("") +
      '<div class="split">' +
      select("From port", "a", ports) +
      select("To port", "b", ["2", "3", "4", "1"]) +
      "</div>" +
      field("Incoming VLAN tag · blank for untagged", "tag", "20") +
      buttons("Test frame");
    action = () => {
      const config = {};
      for (const p of ports) {
        const [v, a, t, ...rest] = value("p" + p).split(/\s+/);
        if (!t || rest.length) throw Error("Each port needs three fields.");
        const tags = t === "-" ? [] : t.split(",").map((x) => port(x, 4094));
        if (tags.includes(+a)) throw Error("Choose one egress mode per VLAN.");
        config[p] = {
          pvid: port(v, 4094),
          access: a === "-" ? null : port(a, 4094),
          tags,
        };
      }
      if (value("a") === value("b"))
        throw Error("Select a different destination port.");
      return switchTest(config, value("a"), value("b"), value("tag"));
    };
  } else if (d.tool === "packets") {
    let index = 0;
    root.innerHTML =
      '<pre class="net-evidence"></pre>' +
      select("Identify the illustrated protocol", "proto", [
        "TCP",
        "UDP",
        "ICMP",
        "DNS",
        "ARP",
      ]) +
      buttons("Inspect header", "Next sample");
    const update = () =>
      (root.querySelector("pre").textContent = packets[index][1]);
    update();
    action = (i) => {
      if (i) {
        index = (index + 1) % packets.length;
        update();
        return "";
      }
      return (
        (value("proto") === packets[index][0] ? "Correct. " : "Retry. ") +
        packets[index][2]
      );
    };
  } else return terminal(root, d, e, buttons, field);
  root.insertAdjacentHTML("beforeend", "<output></output>");
  const out = root.querySelector("output");
  root.oninput = () => {
    out.textContent = "";
  };
  root.onclick = (ev) => {
    const b = ev.target.closest("button");
    if (!b) return;
    try {
      out.textContent = action(+b.dataset.index);
    } catch (err) {
      out.textContent = err.message;
    }
  };
}

export function segmentation(root, e) {
  const zones = [
    "Management",
    "Trusted",
    "Servers",
    "IoT",
    "Guest",
    "Security Lab",
  ];
  const ids = zones.map((_, i) => 10 * (i + 1));
  const field = (name, value) =>
    `<label>${name}<input value="${e(value)}"></label>`;
  root.innerHTML = `<h3>Virtual deployment · vmbr9</h3>
    <p>One virtual port per client. Each row sets the access PVID, pfSense interface and DHCP host range. No hardware required.</p>
    <form>${field("Trunk VLANs", "10,20,30,40,60")}
    ${zones
      .map(
        (z, i) => `<details><summary>${z} · VLAN ${ids[i]}</summary>
    ${field("Access PVID", ids[i])}${field("Gateway / prefix", "10.10." + ids[i] + ".1/24")}${field("DHCP start–end", "100-149")}</details>`,
      )
      .join("")}
    <label>Policy · first match<textarea>allow 10.10.20.0/24 10.10.30.10 TCP 443
block any any any any</textarea></label>
    <button>Deploy and test six virtual clients</button><button type="reset">Roll back</button></form><output></output>`;
  const form = root.querySelector("form"),
    out = root.querySelector("output");
  form.onreset = () => {
    out.textContent = "Initial settings restored.";
  };
  form.oninput = () => {
    out.textContent = "";
  };
  form.onsubmit = (event) => {
    event.preventDefault();
    try {
      const [trunk, ...rows] = Array.from(form.querySelectorAll("input"), (x) =>
        x.value.trim(),
      );
      const tags = trunk.split(",").map((x) => port(x.trim(), 4094));
      const rules = form.querySelector("textarea").value;
      out.textContent = ids
        .map((v, i) => {
          const [pvid, gw, pool] = rows.slice(i * 3, i * 3 + 3);
          if (!tags.includes(v) || port(pvid, 4094) !== v)
            return zones[i] + " · No lease. Check trunk and PVID.";
          if (gw !== "10.10." + v + ".1/24" || pool !== "100-149")
            return zones[i] + " · Check the approved gateway and pool.";
          const address = "10.10." + v + ".100";
          const status = (service) => {
            const action = firewall(
              rules,
              address,
              "10.10.30.10",
              "TCP",
              service,
            );
            return action.startsWith("ALLOW") ? "HTTP 200" : action;
          };
          if (v === 30)
            return zones[i] + " · " + address + " · Local service .10";
          const ssh = firewall(rules, address, "10.10.30.10", "TCP", "22");
          return (
            zones[i] +
            " · " +
            address +
            " · HTTPS " +
            status("443") +
            " · SSH " +
            ssh
          );
        })
        .join("\n");
    } catch (err) {
      out.textContent = err.message;
    }
  };
}

export function resilience(root) {
  const names = [
    "Gateway A",
    "Gateway B",
    "Backend A",
    "Backend B",
    "Office return route",
  ];
  root.innerHTML = `<h3>Service failover · simulation</h3><p>Uncheck a component to simulate failure. Each test represents two completed health probes.</p>
    <form>${names.map((name) => `<label class="answer-option"><input type="checkbox" checked>${name}</label>`).join("")}
    <div class="actions"><button>Test new request</button><button type="reset">Restore service</button></div></form><output></output>`;
  const form = root.querySelector("form"),
    out = root.querySelector("output");
  let request = 0;
  form.onreset = () => {
    out.textContent = "";
    request = 0;
  };
  form.onchange = () => {
    out.textContent = "";
  };
  form.onsubmit = (ev) => {
    ev.preventDefault();
    const [a, b, x, y, route] = Array.from(
      form.querySelectorAll("input"),
      (n) => n.checked,
    );
    const pool = [x ? "A" : "", y ? "B" : ""].filter(Boolean);
    const gateway = a ? "A" : b ? "B" : null;
    const service = pool.length
      ? "HTTP 200 via backend " + pool[request++ % pool.length]
      : "HTTP 503 · No healthy backend";
    out.textContent =
      (!gateway
        ? "No gateway owns the VIP"
        : "Gateway " +
          gateway +
          " owns VIP · " +
          (!route ? "Timeout · missing office route" : service)) +
      "\nHealthy targets " +
      pool.length +
      "/2 · " +
      (!route || !gateway || !pool.length
        ? "Availability alert"
        : "Service available");
  };
}
