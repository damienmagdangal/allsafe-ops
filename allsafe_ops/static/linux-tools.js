// All interactive work stays in local models or the account's simulated filesystem.
export function terminal(ui, root, n, d) {
  const { api, esc: e } = ui;
  let history = [],
    index = 0,
    selected = "/",
    busy = false;
  root.innerHTML = `<h3>Simulated Linux terminal</h3><p>Isolated practice machine · ana · No host shell. Use help for supported commands. Lesson evidence is a separate recording.</p>
 <pre role="log" tabindex="0" aria-label="Simulated output"></pre>
 <form><label><span class="prompt">ana $</span><input autocomplete="off" aria-label="Linux command" maxlength="512" name="command" placeholder="help" required></label>
 <div class="actions"><button class="btn primary">Run command</button><button type="button" data-reset>Reset exercise</button></div></form>
 <p role="status"></p><div class="actions">${(d ? ["evidence", "help", "check"] : ["help", "ls -li", "cat /etc/os-release", "systemctl status ledger"]).map((x) => `<button data-run="${x}">${x}</button>`).join("")}</div>
 <details><summary>Hints and command help</summary><p>${e(d?.mistake || "Use pwd, then ls -li. Try cd /var/log and grep ERROR app.log.")}</p><div class="manual"></div></details>
 <details ${d?.tool === "tree" ? "open" : ""}><summary>Filesystem Explorer</summary><div class="tree"></div></details>`;
  const $ = (s) => root.querySelector(s),
    input = $("input"),
    log = $("pre"),
    tree = $(".tree");
  function browse(state) {
    const files = state.files;
    if (!Object.hasOwn(files, selected)) selected = "/";
    const f = files[selected],
      parent = selected.slice(0, selected.lastIndexOf("/")) || "/";
    const go = (path, text) =>
      `<button data-path="${e(path)}">${e(text)}</button>`;
    const entries = Object.keys(files)
      .sort()
      .filter(
        (p) =>
          p !== selected &&
          (p.slice(0, p.lastIndexOf("/")) || "/") === selected,
      );
    tree.innerHTML = `<h3>${e(selected)}</h3><p>${e(f.owner)}:${e(f.group)} · mode ${e(f.mode)} · inode ${f.inode} · ${state.mounted && /^\/srv\/data(\/|$)/.test(selected) ? "/dev/vdb1" : "/dev/vda1"}</p>
  <div class="actions">${selected !== "/" ? go(parent, "↑ Parent") : ""}${entries.map((p) => go(p, files[p].type + " " + p.split("/").at(-1))).join("")}</div>
  ${f.type === "l" ? "Link → " + (files[f.body] ? go(f.body, f.body) : "missing target") : f.body ? "<pre>" + e(f.body) + "</pre>" : ""}`;
    tree.onclick = (ev) => {
      if (ev.target.dataset.path) {
        selected = ev.target.dataset.path;
        browse(state);
      }
    };
  }
  async function send(command = "", reset = false) {
    if (busy) return;
    busy = true;
    input.disabled = true;
    try {
      const s = await api("linux/" + n + "/terminal", "POST", {
        command,
        reset,
      });
      history = s.history;
      index = history.length;
      log.textContent =
        history.map(([c, r]) => "$ " + c + "\n" + r).join("\n") ||
        "Ready. Type help to list commands.";
      log.scrollTop = log.scrollHeight;
      $(".prompt").textContent = "ana:" + s.cwd + " $";
      $('[role="status"]').textContent =
        s.commands[command.split(" ")[0]] || "";
      $(".manual").innerHTML = Object.entries(s.commands)
        .map(([k, v]) => `<p><code>${e(k)}</code> · ${e(v)}</p>`)
        .join("");
      input.value = "";
      browse(s);
    } catch (err) {
      ui.notice(err.message);
    } finally {
      busy = false;
      input.disabled = false;
      if (command) input.focus();
    }
  }
  $("form").onsubmit = (ev) => {
    ev.preventDefault();
    send(input.value);
  };
  input.onkeydown = (ev) => {
    if (["ArrowUp", "ArrowDown"].includes(ev.key)) {
      ev.preventDefault();
      index = Math.max(
        0,
        Math.min(history.length, index + (ev.key === "ArrowUp" ? -1 : 1)),
      );
      input.value = history[index]?.[0] || "";
    }
  };
  $("[data-reset]").onclick = () => send("", true);
  root
    .querySelectorAll("[data-run]")
    .forEach((b) => (b.onclick = () => send(b.dataset.run)));
  send();
}
export function symbolic(mode) {
  if (!/^[0-7]{3,4}$/.test(mode))
    throw Error("Enter three or four octal digits.");
  const n = parseInt(mode, 8);
  return [..."rwxrwxrwx"]
    .map((c, i) => {
      const yes = n & (256 >> i),
        k = (i - 2) / 3;
      return Number.isInteger(k) && n & (2048 >> k)
        ? k === 2
          ? yes
            ? "t"
            : "T"
          : yes
            ? "s"
            : "S"
        : yes
          ? c
          : "-";
    })
    .join("");
}
export function octal(input) {
  if (!/^([r-][w-][xsS-]){2}[r-][w-][xtT-]$/.test(input))
    throw Error("Use nine symbolic bits.");
  return [...input]
    .reduce(
      (n, c, i) =>
        n +
        (/[rwxst]/.test(c) ? 256 >> i : 0) +
        (/[sStT]/.test(c) ? 2048 >> ((i - 2) / 3) : 0),
      0,
    )
    .toString(8)
    .padStart(4, "0");
}
function permissions(root) {
  root.innerHTML = `<h3>Permission calculator</h3><div class="check-grid">${["SUID", "SGID", "Sticky", ...["Owner", "Group", "Other"].flatMap((k) => ["read", "write", "execute"].map((v) => k + " " + v))].map((label) => `<label><input type="checkbox">${label}</label>`).join("")}</div>
 <label>Octal<input name="mode" value="0750"></label><label>Symbolic<input name="bits"></label>
 <label>Creation umask<input name="mask" value="022"></label><label>Object<select><option>Directory</option><option>File</option></select></label><output></output>
 <details><summary>Practice</summary>Give the owner full directory access. Give the group read and search only. Set SGID. <button>Check mode</button><p></p></details>`;
  const $ = (s) => root.querySelector(s),
    mode = $("[name=mode]"),
    bits = $("[name=bits]"),
    checks = [...root.querySelectorAll("[type=checkbox]")];
  root.oninput = (ev) => {
    try {
      if (ev?.target === bits) mode.value = octal(bits.value);
      if (checks.includes(ev?.target))
        mode.value = checks
          .reduce((n, b, i) => n + (b.checked ? 2048 >> i : 0), 0)
          .toString(8)
          .padStart(4, "0");
      bits.value = symbolic(mode.value);
      checks.forEach(
        (b, i) => (b.checked = !!(parseInt(mode.value, 8) & (2048 >> i))),
      );
      const mask = $("[name=mask]").value,
        dir = $("select").value === "Directory";
      if (!/^[0-7]{3}$/.test(mask))
        throw Error("Use three octal digits for umask.");
      $("output").textContent =
        (dir ? "d" : "-") +
        bits.value +
        " · New " +
        (dir ? "directory" : "file") +
        " with this mask · " +
        ((dir ? 511 : 438) & ~parseInt(mask, 8)).toString(8).padStart(3, "0") +
        "\n" +
        (dir
          ? "x permits traversal. Write and search allow changes to entries."
          : "x permits execution. Write allows editing the contents.");
    } catch (err) {
      $("output").textContent = err.message;
    }
  };
  $("button").onclick = () =>
    ($("p").textContent =
      mode.value === "2750" && bits.value === "rwxr-s---"
        ? "Correct. New files inherit the directory group."
        : "Check group execute and the leading special digit.");
  root.oninput();
}

export function storage(
  disks,
  size,
  raid,
  failed,
  partition,
  lv,
  used,
  inodes,
) {
  if (
    ![disks, size, failed, partition, lv, used, inodes].every(
      Number.isSafeInteger,
    ) ||
    disks < 1 ||
    disks > 64 ||
    size < 1 ||
    size > 65536 ||
    failed < 0 ||
    failed > disks ||
    Math.min(partition, lv, used, inodes) < 0 ||
    inodes > 100
  )
    throw Error("Use valid whole capacities and failure counts.");
  const parity = raid === "5" ? 1 : raid === "6" ? 2 : 0;
  if (
    disks < { 0: 2, 1: 2, 5: 3, 6: 4, 10: 4 }[raid] ||
    (raid === "10" && disks % 2)
  )
    throw Error("Insufficient disks or incomplete mirror pairs.");
  const capacity =
    size * (raid === "1" ? 1 : raid === "10" ? disks / 2 : disks - parity);
  const down = failed > (raid === "1" ? disks - 1 : raid === "10" ? 1 : parity);
  if (partition > capacity || lv > partition || used > lv)
    throw Error(
      "Require used ≤ LV ≤ partition ≤ array (" + capacity + " GiB).",
    );
  return {
    capacity,
    down,
    free: lv - used,
    group: partition - lv,
    full: used === lv || inodes === 100,
  };
}
function volumes(root) {
  const fields = [
    "Disk count",
    "GiB per disk",
    "Failed disks",
    "Partition / PV (GiB)",
    "LV and filesystem (GiB)",
    "Used GiB",
    "Inodes used %",
    "Thin data %",
    "Thin metadata %",
  ];
  root.innerHTML = `<h3>Storage and LVM</h3><p>Equal disks. Ignore metadata overhead. RAID 10 failures start in the same mirror pair. Expand each layer in order.</p><label>RAID<select>${[1, 0, 5, 6, 10].map((x) => "<option>" + x + "</option>").join("")}</select></label><div class="check-grid">${fields.map((x, i) => `<label>${x}<input type="number" value="${[2, 32, 0, 24, 20, 18, 70, 96, 61][i]}"></label>`).join("")}</div>
 <label>Mount UUID<input value="LAB-42" name="uuid"></label><div class="actions"><button>Fail disk</button><button>Replace and rebuild</button><button>Expand disks</button><button>Extend LV</button><button>Exhaust inodes</button><button>Reset model</button></div><output></output>`;
  const inputs = [...root.querySelectorAll("[type=number]")],
    out = root.querySelector("output");
  function render() {
    try {
      const values = inputs.map((x) => x.valueAsNumber),
        [n, size, failed, p, lv, used, i, data, meta] = values;
      if (![data, meta].every((x) => x >= 0 && x <= 100))
        throw Error("Pool percentages must be 0–100.");
      const r = storage(
        n,
        size,
        root.querySelector("select").value,
        failed,
        p,
        lv,
        used,
        i,
      );
      out.textContent = `Array ${r.capacity} GiB · ${r.down ? "Offline" : failed ? "Degraded" : "Healthy"} → partition ${p} → PV → VG free ${r.group} → LV ${lv} → ext4 free ${r.free} GiB
 /srv/data · ${r.down || !lv || root.querySelector("[name=uuid]").value !== "LAB-42" ? "Mount failed" : r.full ? "No space left" : "Mounted"}
 Separate thin pool · ${Math.max(data, meta) >= 100 ? "Exhausted" : Math.max(data, meta) >= 90 ? "Capacity warning" : "Healthy"} · Check data and metadata.`;
    } catch (err) {
      out.textContent = err.message;
    }
  }
  root.oninput = render;
  root.querySelectorAll("button").forEach(
    (b, i) =>
      (b.onclick = () => {
        if (i === 5) return volumes(root);
        const x = inputs[[2, 2, 1, 4, 6][i]];
        x.value = i === 4 ? 100 : Math.max(0, +x.value + [1, -1, 8, 2, 0][i]);
        render();
      }),
  );
  render();
}
export function serviceModel() {
  const jobs = [
    { name: "systemd", pid: 1, parent: 0, active: true },
    { name: "postgresql", pid: 31, parent: 1, active: false },
    { name: "ledger", pid: 42, parent: 1, active: false },
  ];
  let next = 50;
  return {
    jobs,
    act(i, action) {
      const job = jobs[i];
      if (!job || !i) return "Select a service.";
      if (action === "Fork") {
        if (!job.active) return "Start the parent first.";
        jobs.push({
          pid: next++,
          parent: job.pid,
          name: "worker",
          active: true,
        });
        return "Child started.";
      }
      job.active = action !== "Stop" && (i !== 2 || jobs[1].active);
      if (!jobs[1].active) jobs[2].active = false;
      for (const child of jobs.slice(3))
        if (!jobs.some((x) => x.pid === child.parent && x.active))
          child.active = false;
      return job.active
        ? "Running"
        : action === "Stop"
          ? "Stopped"
          : "Failed · Start postgresql first.";
    },
  };
}
function processes(root) {
  const m = serviceModel();
  function render(message) {
    root.innerHTML =
      "<h3>Service dependencies</h3><p>ledger requires postgresql. A stop also stops dependent workers.</p>" +
      m.jobs
        .map(
          (j, i) =>
            `<p>${j.name} · PID ${j.pid} ← ${j.parent} · ${j.active ? "Running · " + (2 + i) + "% CPU · " + (32 + i * 8) + " MiB" : "Inactive · 0% CPU · 0 MiB"}</p>${i ? '<div class="actions">' + ["Restart", "Stop", "Fork"].map((x) => `<button data-job="${i}">${x}</button>`).join("") + "</div>" : ""}`,
        )
        .join("") +
      "<output>" +
      message +
      "</output>";
    root
      .querySelectorAll("button")
      .forEach(
        (b) => (b.onclick = () => render(m.act(+b.dataset.job, b.textContent))),
      );
  }
  render("Try restarting ledger.");
}

const configurations = {
  Kubernetes: [
    "readinessProbe:\n  httpGet:\n    path: /health\n    port: 8081",
    "readinessProbe:\n  httpGet:\n    path: /health\n    port: 8080",
    "Send the readiness probe to the application on port 8080.",
  ],
  UFW: [
    "ufw allow from any to any port 443 proto tcp",
    "ufw allow from 10.10.20.0/24 to any port 443 proto tcp",
    "Replace the source with Trusted (10.10.20.0/24) in the proposed rule.",
  ],
  TLS: [
    "ssl_certificate /etc/nginx/photos-expired.pem;",
    "ssl_certificate /etc/nginx/photos-fullchain.pem;",
    "Select the renewed chain file photos-fullchain.pem.",
  ],
  fstab: [
    "UUID=LAB-24 /srv/data ext4 defaults 0 2",
    "UUID=LAB-42 /srv/data ext4 defaults 0 2",
    "Mount LAB-42 at /srv/data.",
  ],
  SSH: [
    "PermitRootLogin yes\nPubkeyAuthentication yes",
    "PermitRootLogin no\nPubkeyAuthentication yes",
    "Disable direct root login. Keep public keys.",
  ],
  Nginx: [
    "location / {\n  proxy_pass http://127.0.0.1:8081;\n}",
    "location / {\n  proxy_pass http://127.0.0.1:8080;\n}",
    "The app listens on 8080.",
  ],
  systemd: [
    "[Service]\nExecStart=ledger",
    "[Service]\nExecStart=/opt/ledger",
    "Require the absolute path /opt/ledger.",
  ],
  Netplan: [
    "network:\n  version: 2\n  ethernets:\n    ens18:\n      dhcp4: false",
    "network:\n  version: 2\n  ethernets:\n    ens18:\n      dhcp4: true",
    "Enable DHCPv4 on ens18.",
  ],
  "Docker Compose": [
    "services:\n  web:\n    image: ledger:latest",
    "services:\n  web:\n    image: ledger:2",
    "Pin image version 2.",
  ],
  Ansible: [
    "hosts: lab\nserial: 0",
    "hosts: lab\nserial: 1",
    "Use one host per batch.",
  ],
  Cron: [
    "0 2 * * * report",
    "0 2 * * * /usr/bin/report",
    "Use the full executable path.",
  ],
  "Log rotation": [
    "/var/log/app.log {\n  daily\n  rotate 0\n}",
    "/var/log/app.log {\n  daily\n  rotate 7\n}",
    "Retain seven daily archives.",
  ],
};
export function validateConfig(name, value) {
  return value.trimEnd() === configurations[name][1];
}
function workbench(root, id) {
  root.innerHTML =
    "<h3>Configuration workbench</h3><label>Fragment<select>" +
    Object.keys(configurations)
      .map((x) => "<option>" + x + "</option>")
      .join("") +
    '</select></label><p></p><label>Configuration<textarea rows="8"></textarea></label><button>Validate change</button><output></output>';
  const select = root.querySelector("select"),
    text = root.querySelector("textarea"),
    out = root.querySelector("output");
  select.value =
    {
      20: "fstab",
      28: "TLS",
      33: "UFW",
      37: "fstab",
      46: "Kubernetes",
      32: "SSH",
      25: "Netplan",
      45: "Docker Compose",
      51: "Ansible",
      16: "Cron",
      15: "Log rotation",
      14: "systemd",
    }[id] || "Nginx";
  select.onchange = () => {
    const [before, , goal] = configurations[select.value];
    text.value = before;
    root.querySelector("p").textContent =
      goal +
      " Change only the requested value. Keep spacing. This checks the example fragment.";
    out.textContent = "";
  };
  select.onchange();
  root.querySelector("button").onclick = () =>
    (out.textContent = validateConfig(select.value, text.value)
      ? "Approved change matches. Validate the full file in a lab."
      : "Compare the target value and original indentation.");
}

export function script(source) {
  // A bounded, line-oriented subset. No evaluation or system calls.
  const lines = source
    .split("\n")
    .map((x) => x.trim())
    .filter((x) => x && !x.startsWith("#"));
  const funcs = new Map(),
    vars = new Map([["1", "ledger"]]),
    output = [];
  let status = 0,
    budget = 400,
    halt = false;
  const expand = (s) =>
    s
      .replace(/["']/g, "")
      .replace(/\$(\w+|\?)/g, (_, k) =>
        k === "?" ? String(status) : vars.get(k) || "",
      );
  function block(a, b, depth) {
    if (depth > 8) throw Error("Maximum nesting reached.");
    for (let i = a; i < b && !halt; i++) {
      if (--budget < 0) throw Error("Step limit reached.");
      const line = lines[i];
      let m;
      if ((m = line.match(/^(\w+)=(.*)$/))) {
        vars.set(m[1], expand(m[2]));
        status = 0;
      } else if ((m = line.match(/^(\w+)\(\)\s*\{$/))) {
        const end = lines.indexOf("}", i + 1);
        if (end < 0) throw Error("Missing }");
        funcs.set(m[1], [i + 1, end]);
        i = end;
      } else if (funcs.has(line)) block(...funcs.get(line), depth + 1);
      else if ((m = line.match(/^for (\w+) in (.+); do$/))) {
        const end = lines.indexOf("done", i + 1);
        if (end < 0) throw Error("Missing done");
        for (const v of expand(m[2]).split(/\s+/)) {
          vars.set(m[1], v);
          block(i + 1, end, depth + 1);
        }
        i = end;
      } else if (
        (m = line.match(/^if \[ (\S+) (-ge|-gt|-lt|=) (\S+) \]; then$/))
      ) {
        const end = lines.indexOf("fi", i + 1),
          alt = lines.indexOf("else", i + 1),
          split = alt > i && alt < end ? alt : end;
        if (end < 0) throw Error("Missing fi");
        const x = expand(m[1]),
          y = expand(m[3]);
        if (
          { "-ge": +x >= +y, "-gt": +x > +y, "-lt": +x < +y, "=": x === y }[
            m[2]
          ]
        )
          block(i + 1, split, depth + 1);
        else if (split < end) block(split + 1, end, depth + 1);
        i = end;
      } else if (line.startsWith("echo ")) {
        let value = expand(line.slice(5));
        if (value.length > 2048) throw Error("Output too large.");
        status = 0;
        const pipe = value.split(" | grep ");
        if (pipe.length === 1 || pipe[0].includes(pipe[1]))
          output.push(pipe[0]);
        else status = 1;
      } else if (/^exit \d+$/.test(line)) {
        status = Number(line.slice(5)) % 256;
        halt = true;
      } else throw Error("Unsupported line · " + line);
      if ([...vars.values()].some((v) => v.length > 2048))
        throw Error("Variable too long.");
    }
  }
  block(0, lines.length, 0);
  return output.join("\n") + "\nExit status " + status;
}
const timeline = `09:00:00 sshd Accepted publickey for ana
09:00:01 kernel ata1 WRITE timeout
09:00:02 storage controller reset
09:00:03 kernel EXT4-fs error · remounting read-only
09:00:04 postgresql EROFS writing WAL
09:00:05 systemd postgresql failed
09:00:06 docker app database unavailable
09:00:07 nginx upstream failed 502
09:00:08 apache proxy error 503
09:01:00 backup failed · source unavailable`;
export function tools(ui, root, d) {
  const $ = (s) => root.querySelector(s),
    output = (v) => ($("output").textContent = v);
  if (d.tool === "permissions") permissions(root);
  if (d.tool === "storage") volumes(root);
  if (d.tool === "service") processes(root);
  if (d.tool === "config") workbench(root, d.id);
  if (d.tool === "cron") {
    root.innerHTML = `<h3>Cron trainer</h3><p>Schedule a weekday check at 02:15. Enter minute, hour, day, month and weekday. An asterisk means every value.</p>
 <label>Cron expression<input value="15 2 * * 1-5"></label><label>Time zone<input name="zone" value="Asia/Manila"></label><button>Preview schedule</button><output></output>
 <details><summary>Missing output</summary>Use the absolute program path and redirect both output streams. A systemd timer can catch missed runs with Persistent=true. Inspect its service journal.</details>`;
    $("button").onclick = async () => {
      try {
        const expression = $("input").value,
          r = await ui.api("linux/schedule", "POST", {
            expression,
            zone: $("[name=zone]").value,
          });
        output(
          [
            expression.trim() === "15 2 * * 1-5"
              ? "Weekdays at 02:15 · correct"
              : "Compare the next runs with the target.",
            r.meaning,
            ...r.next,
          ].join("\n"),
        );
      } catch (err) {
        output(err.message);
      }
    };
  }
  if (d.tool === "logs") {
    root.innerHTML = `<h3>Event correlation</h3><label>Case<select><option>Storage cascade</option><option>Lesson evidence</option></select></label><label>Filter logs<input type="search"></label><output></output>
 <label>First fault in the storage cascade<select name="cause"><option>SSH</option><option>Storage timeout</option><option>HTTP 502</option></select></label><button>Check sequence</button><p role="status"></p>`;
    root.oninput = () =>
      output(
        ($("select").selectedIndex ? d.evidence : timeline)
          .split("\n")
          .filter((x) =>
            x.toLowerCase().includes($("input").value.toLowerCase()),
          )
          .join("\n") || "No match",
      );
    root.oninput();
    $("button").onclick = () =>
      ($("p").textContent =
        $("[name=cause]").selectedIndex === 1
          ? "Correct. The timeout precedes the read-only remount. Check the complete storage path."
          : "Sort by time. An accepted login is normal.");
  }
  if (d.tool === "performance") {
    const loads = [
      [94, 43, 0, 40, 1, 1, 8, 120, "render"],
      [31, 98, 89, 45, 6, 12, 5, 12, "cache"],
      [14, 52, 1, 89, 185, 68, 11, 5, "backup"],
    ];
    root.innerHTML =
      '<h3>Two-core performance dashboard</h3><label>Workload<select><option>Alpha</option><option>Bravo</option><option>Charlie</option></select></label><div></div><label>Primary constraint<select name="limit"><option>CPU</option><option>Memory</option><option>Storage</option></select></label><button>Diagnose</button><output></output>';
    $("select").onchange = () => {
      const vals = loads[$("select").selectedIndex];
      $("div").innerHTML = [
        "CPU busy %",
        "RAM used %",
        "Swap used %",
        "Disk used %",
        "Disk latency ms",
        "I/O wait %",
        "Load average",
        "Network Mb/s",
        "Top process",
      ]
        .map(
          (x, i) =>
            `<p>${x} · ${vals[i]}</p>${[0, 1, 2, 3, 5].includes(i) ? `<progress aria-label="${x}" value="${vals[i]}" max="100"></progress>` : ""}`,
        )
        .join("");
      output("");
    };
    $("select").onchange();
    $("button").onclick = () => {
      const i = $("select").selectedIndex;
      output(
        i === $("[name=limit]").selectedIndex
          ? "Correct · " +
              [
                "CPU busy with little wait.",
                "RAM and swap are both near capacity. Confirm with page-in rates.",
                "High latency and I/O wait explain the queue.",
              ][i]
          : "Compare CPU busy with wait, swap and disk latency.",
      );
    };
  }
  if (d.tool === "bash") {
    root.innerHTML = `<h3>Bash subset · simulated</h3><p>Change used to 60. Check the exit status. Use one instruction per line. Try echo OK | grep OK. Use one loop or condition per block. External programs cannot run.</p><label>Health script<textarea maxlength="3000" rows="15">used=92
report() {
echo "$name $used%"
}
for name in web db; do
report
done
if [ "$used" -ge 90 ]; then
echo WARN
exit 1
else
echo OK
fi</textarea></label><button>Run script</button><output></output>`;
    $("button").onclick = () => {
      try {
        output(script($("textarea").value));
      } catch (err) {
        output(err.message);
      }
    };
  }
  if (d.id === 47 || d.id === 57) {
    root.insertAdjacentHTML(
      "beforeend",
      '<fieldset><legend>Health probes</legend><label><input type="checkbox" checked> Backend A</label><label><input type="checkbox" checked> Backend B</label><button>Send request</button><output></output></fieldset>',
    );
    const box = $("fieldset");
    let index = 0;
    box.querySelector("button").onclick = () => {
      const live = [...box.querySelectorAll("input")].flatMap((x, i) =>
        x.checked ? ["AB"[i]] : [],
      );
      box.querySelector("output").textContent = live.length
        ? "200 via " + live[index++ % live.length]
        : "503 · No healthy backend";
    };
  }

  if (d.id === 54) {
    root.insertAdjacentHTML(
      "beforeend",
      '<fieldset><legend>F17 · Local incident workflow</legend><div class="actions"><button>Receive F17</button><button disabled>Approve simulated rollback</button><button>Reset workflow</button></div><output>Waiting for a simulated failure.</output></fieldset>',
    );
    const box = $("fieldset"),
      [send, approve, reset] = box.querySelectorAll("button"),
      status = box.querySelector("output");
    let count = 0;
    send.onclick = async () => {
      send.disabled = true;
      try {
        const notes = ui.app.querySelector("#resolution");
        if (!count && !d.record.status) {
          await ui.api("linux/54/ticket", "PUT", {
            status: "Investigating",
            notes: notes.value || "F17 · HTTP 503. Awaiting human approval.",
          });
          if (!notes.value)
            notes.value = "F17 · HTTP 503. Awaiting human approval.";
          d.record.status = "Investigating";
        }
        status.textContent = `${++count} observations · 1 incident · ${d.ticket} · Approval pending. No action taken.`;
        approve.disabled = false;
      } catch (err) {
        ui.notice(err.message);
      } finally {
        send.disabled = false;
      }
    };
    approve.onclick = () => {
      status.textContent =
        "Rollback approved in simulation. Health probe HTTP 200. Record the result in the ticket.";
      approve.disabled = true;
    };
    reset.onclick = () => {
      count = 0;
      approve.disabled = true;
      status.textContent = "Waiting for F17. The practice record stays saved.";
    };
  }
}
