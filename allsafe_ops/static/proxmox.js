// Only recorded observations and local arithmetic. No host connection.
export function consoleLab(root, unit, e) {
  const { observations, id } = unit;
  const nodes = unit.diagram.split(" → ");
  root.innerHTML = `<p class="meta">Simulation · Example devices and addresses · Read-only evidence</p>
 <div class="lab-flow">${nodes.map((name, i) => `${i ? '<span aria-hidden="true">→</span>' : ""}<span>${e(name)}</span>`).join("")}</div>
 <p>Select a command or record to inspect its sample output. Compare both sources.</p>
 <div class="actions">${observations.map(([label], i) => `<button data-inspect="${i}" aria-pressed="false">${e(label)}</button>`).join("")}</div>
 <pre role="log">No observations yet.</pre>
 <div class="actions"><button data-reset>Reset console</button><button data-note disabled>Append evidence to lesson notes</button></div>`;
  const log = root.querySelector("pre");
  const seen = new Set();
  const note = root.querySelector("[data-note]");
  const buttons = root.querySelectorAll("[data-inspect]");
  function draw() {
    log.textContent =
      [...seen].map((i) => observations[i].join("\n")).join("\n\n") ||
      "No observations yet.";
    buttons.forEach((button, i) =>
      button.setAttribute("aria-pressed", seen.has(i)),
    );
    note.disabled = !seen.size;
  }
  buttons.forEach(
    (button, i) =>
      (button.onclick = () => {
        seen.add(i);
        draw();
      }),
  );
  root.querySelector("[data-reset]").onclick = () => {
    seen.clear();
    root.querySelectorAll("input, select").forEach((field) => {
      if (field.tagName === "SELECT") field.selectedIndex = 0;
      else field.value = field.defaultValue;
      field.dispatchEvent(
        new Event(field.tagName === "SELECT" ? "change" : "input", {
          bubbles: true,
        }),
      );
    });
    draw();
  };
  note.onclick = () => {
    const box = root.closest(".unit").querySelector("#takeaway");
    box.value = [box.value, "Simulated evidence", log.textContent]
      .filter(Boolean)
      .join("\n\n");
    box.focus();
  };
  if (experiments[id]) experiment(root, id, e);
  if ([2, 9, 20, 36, 44, 45, 52, 57].includes(id)) labCalculator(root, id);
}

function labCalculator(root, id) {
  const pool = id === 20,
    quorum = id === 44,
    time = [36, 45, 57].includes(id);
  const [title, fields, calculate] = pool
    ? [
        "Thin pool forecast",
        [
          ["Pool size (GiB)", 200],
          ["Used (%)", 92],
          ["Daily growth (GiB)", 4],
        ],
        (size, used, growth) => {
          if (!size || used > 100)
            return "Enter a positive size and usage from 0 to 100%.";
          const free = (size * (100 - used)) / 100;
          return `${free.toFixed(2)} GiB free · ${growth ? (free / growth).toFixed(2) + " days at this rate" : "No growth projected"}. Check metadata separately.`;
        },
      ]
    : quorum
      ? [
          "Quorum · One vote per node, no QDevice",
          [
            ["Expected votes", 3],
            ["Visible votes", 2],
          ],
          (total, seen) => {
            if (
              !Number.isInteger(total) ||
              !Number.isInteger(seen) ||
              !total ||
              seen > total
            )
              return "Use whole votes. Visible votes cannot exceed expected votes.";
            const needed = Math.floor(total / 2) + 1;
            return `Majority ${needed} · ${seen >= needed ? "Quorate" : "No quorum · Configuration read-only"}`;
          },
        ]
      : time
        ? [
            "Recovery target check",
            [
              ["Elapsed minutes", id === 45 ? 24 : id === 57 ? 32 : 38],
              ["Target minutes", id === 45 ? 15 : id === 57 ? 40 : 45],
            ],
            (elapsed, target) =>
              elapsed <= target
                ? `Within target · ${target - elapsed} min remaining`
                : `Missed by ${elapsed - target} min`,
          ]
        : [
            "Guest memory budget",
            [
              ["Available (GiB)", id === 9 ? 5 : id === 52 ? 6 : 7],
              ["Reserve (GiB)", id === 52 ? 0 : 3],
              ["Request (GiB)", 4],
            ],
            (available, reserve, request) => {
              const delta = available - reserve - request;
              return delta < 0
                ? `Short by ${-delta} GiB`
                : `${delta} GiB left before overhead`;
            },
          ];
  const widget = document.createElement("fieldset");
  widget.innerHTML = `<legend>${title}</legend><div class="form-grid">${fields.map(([name, value]) => `<label>${name}<input type="number" min="0" step="${quorum ? 1 : "any"}" value="${value}"></label>`).join("")}</div><output aria-live="polite"></output>`;
  root.append(widget);
  const inputs = [...widget.querySelectorAll("input")];
  widget.oninput = () => {
    const values = inputs.map((i) => i.valueAsNumber);
    widget.querySelector("output").textContent = values.every(
      (n) => Number.isFinite(n) && n >= 0,
    )
      ? calculate(...values)
      : "Use nonnegative numbers in all fields.";
  };
  widget.oninput();
}

export const drills = {
  55: {
    controls: [
      ["Boot device", "ide2", "scsi0"],
      ["Network", "Disconnected", "vmbr0", "vmbr9"],
      ["nginx", "Inactive", "Start after syntax check"],
    ],
    test([disk, bridge, service]) {
      if (bridge === "vmbr0")
        return ["Safety stop. Do not attach the restored clone to management."];
      if (disk !== "scsi0")
        return ["Firmware · No bootable media. Compare the drive slots."];
      if (bridge !== "vmbr9")
        return [
          "Ubuntu ready",
          "Lab client cannot connect. Check virtual link state.",
        ];
      if (service === "Inactive")
        return [
          "Lab link up",
          "Connection refused. Check the service state and configuration.",
        ];
      return [
        "Boot OK · Isolated link up · nginx -t successful",
        "Checks passed · HTTP 200 from the lab client. Original VM unchanged.",
      ];
    },
  },
  56: {
    controls: [
      ["Restore set", "08:15 unmatched", "08:00 pair"],
      ["Destination", "910 original", "950 on vmbr0", "950 on vmbr9 VLAN 30"],
      ["Firewall", "Deny all", "Pass all", "Trusted HTTPS only"],
    ],
    test([copy, target, policy]) {
      if (target.startsWith("910"))
        return ["Safety stop. The original must remain available."];
      if (target.includes("vmbr0"))
        return ["Safety stop. Select the isolated server segment."];
      if (!copy.includes("pair"))
        return ["Data validation failed. The database backup is missing."];
      return [
        "Clone 950 · Files and database match",
        policy === "Deny all"
          ? "Trusted HTTPS denied. Check the pass rule."
          : policy === "Pass all"
            ? "Guest SSH accepted. Restrict management access."
            : "Checks passed · Trusted HTTP 200 · Guest SSH denied and logged.",
      ];
    },
  },
  57: {
    controls: [
      ["Archive identity", "m20", "r91"],
      ["Restore target", "910", "960 disconnected"],
      [
        "Verification",
        "Boot only",
        "Private DNS, checksum, HTTP and access tests",
      ],
      ["Monitoring", "Stale", "Fresh"],
    ],
    test([identity, target, proof, health]) {
      if (target === "910") return ["Safety stop. VM 910 now serves media."];
      if (identity !== "r91")
        return [
          "Wrong service. Compare the archive identity with the inventory.",
        ];
      if (proof === "Boot only")
        return [
          "OS started. Application health and management isolation remain unverified.",
        ];
      return [
        "Isolated test network · DNS OK · Checksum OK · HTTP 200 · Guest management denied",
        "Data loss window 10 min · Recovery 32 min",
        health === "Stale"
          ? "Hold cutover. Restore telemetry."
          : "Checks passed · Prepare the handover for human approval. Root cause remains open.",
      ];
    },
  },
};

// Alternative outcomes for the sample environment only. These do not award credit.
const experiments = {
  1: [
    "Version comparison",
    ["9.2.4, original kernel", "Baseline recorded. No host change."],
    [
      "9.3.1, original kernel",
      "Manager changed. Check whether a newer kernel awaits reboot.",
    ],
  ],
  5: [
    "Proposed uplink",
    ["Repurpose eno1", "Management would lose its only known path."],
    [
      "Investigate eno2",
      "No bridge change. Verify cable, NIC mapping and route from the console.",
    ],
  ],
  6: [
    "Inventory tool",
    ["qm list", "VM 100 and VM 910 visible. Containers absent."],
    ["pct list", "CT 210 and CT 920 visible. VMs absent."],
  ],
  13: [
    "Kernel module lab",
    ["LXC", "Shares the host kernel. Reject this placement."],
    ["KVM", "Separate guest kernel. Use a disposable VM."],
  ],
  19: [
    "24 GiB guest disk",
    ["local", "Space available, but disk images are disabled."],
    ["local-lvm", "Images accepted. 56 GiB remains in the allocation budget."],
  ],
  21: [
    "Mirror event",
    ["Disk B unavailable", "Degraded. Disk A is the only online member."],
    [
      "Disk A also fails",
      "Both mirror members unavailable. Recover from an independent backup.",
    ],
  ],
  34: [
    "Inventory match",
    [
      "VMID only",
      "Reports and media would merge. Retention still groups both VM backups.",
    ],
    [
      "Check guest uid",
      "Separate histories. Verify archive provenance before recovery.",
    ],
  ],
  37: [
    "Repository suite",
    ["bookworm", "Suite conflicts with the installed Debian release."],
    [
      "trixie",
      "Suite matches. Check subscription, signature and candidate versions next.",
    ],
  ],
  39: [
    "Retry timing",
    ["Storage offline", "Target unavailable. Backup cannot start."],
    [
      "Storage verified online",
      "Retry is ready for approval. Review its task log before reporting success.",
    ],
  ],
  49: [
    "Inventory key",
    ["VMID", "Two sites collapse into one row."],
    [
      "Cluster ID and guest uid",
      "Two distinct rows. Keep site information with the identifiers.",
    ],
  ],
  3: [
    "Installer target",
    ["A72", "Stop. This disk holds the only photo archive."],
    [
      "N91",
      "The serial matches the test disk. Wait for approval before installation.",
    ],
  ],
  4: [
    "Console URL",
    ["HTTP port 80", "Connection refused."],
    [
      "HTTPS port 8006",
      "TLS negotiation started. Verify the certificate before signing in.",
    ],
  ],
  7: [
    "Guest disk store",
    ["local ISO only", "This store does not accept disk images."],
    ["lab-thin", "20 GiB fits. Ubuntu installer ready. NIC disconnected."],
  ],
  8: [
    "First boot device",
    ["ide2", "No media detected."],
    ["scsi0", "UEFI found the Ubuntu loader. Login prompt ready."],
  ],
  10: [
    "Guest network profile",
    ["ens19", "No matching interface. Address missing."],
    ["ens18", "Profile applied to the matching MAC. Test link ready."],
  ],
  11: [
    "Agent service",
    ["Inactive", "Agent ping timed out."],
    [
      "Active",
      "Agent ping succeeded. The host option and guest service are both active.",
    ],
  ],
  12: [
    "Clone 912 address",
    ["10.77.9.11", "Collision with 911. Leave both clones disconnected."],
    [
      "10.77.9.12",
      "Distinct from 911. Check the lab address register before connection.",
    ],
  ],
  14: [
    "CT disk request",
    ["16 GiB", "Request exceeds the test budget by 4 GiB."],
    [
      "4 GiB",
      "CT 920 running unprivileged. No uplink. 8 GiB of budget remains.",
    ],
  ],
  15: [
    "Read grant on disposable copy",
    ["Host UID 1000", "Inside UID 1000 still receives permission denied."],
    [
      "Host UID 101000",
      "Inside UID 1000 can read. Container remains unprivileged.",
    ],
  ],
  16: [
    "Recovery source",
    ["Container backup", "Database present. Bind mount contents missing."],
    [
      "Container and separate media copy",
      "Database and media checksums match the fixture.",
    ],
  ],
  17: [
    "Worker concurrency",
    ["4", "Job killed. oom_kill increased by one."],
    ["1", "Batch complete. No new OOM kill during the test."],
  ],
  18: [
    "nginx configuration",
    ["Current", "Line 8 failed validation. Restart stopped."],
    [
      "Last verified copy",
      "nginx -t successful. Service active. Lab HTTP 200.",
    ],
  ],
  22: [
    "NFS export",
    ["/export/pve", "Mount failed. No matching export."],
    ["/exports/pve", "nas-backup active. Remote mount verified before writes."],
  ],
  23: [
    "Growth sequence",
    ["Filesystem only", "Partition still limits ext4 to 20 GiB."],
    [
      "Partition then filesystem",
      "Recovered copy mounts. Capacity is about 40 GiB before overhead.",
    ],
  ],
  24: [
    "Import queue",
    [
      "Retry writes",
      "EROFS persists. More retries cannot repair the SATA path.",
    ],
    [
      "Pause imports",
      "New writes stopped. Preserve the kernel logs and verify the separate backup.",
    ],
  ],
  25: [
    "Bridge connections",
    ["A only", "Destination host unreachable. Guest B is disconnected."],
    [
      "A and B, no uplink",
      "3 transmitted, 3 received. Only 10.77.9.0/24 connected. No management route.",
    ],
    [
      "A and B with home uplink",
      "Safety stop. This bridge would reach the home LAN.",
    ],
  ],
  26: [
    "VLAN-aware vmbr9 · Guest B access tag",
    ["20", "Both ports have PVID 20. ARP resolved. 3 replies."],
    ["30", "A remains on VLAN 20. ARP incomplete. No replies."],
  ],
  27: [
    "VM 930 trunk and firewall",
    ["20 only", "Client gateway reachable. Server gateway unreachable."],
    [
      "20 and 30, default deny",
      "Both local gateways reachable. Routed HTTPS denied.",
    ],
    [
      "20 and 30, allow client HTTPS to server",
      "Both gateways reachable. HTTPS 200. Management traffic denied.",
    ],
  ],
  28: [
    "devnet plan",
    ["Pending", "No attachment point yet."],
    [
      "Reviewed and applied",
      "devnet in sandbox. Test endpoints 10.77.44.2/24 and 10.77.44.3/24 exchange frames.",
    ],
  ],
  29: [
    "IN ACCEPT TCP 22 source",
    ["Any", "Admin ACCEPT · Guest ACCEPT. Guest access violates policy."],
    ["10.77.10.0/24", "Admin ACCEPT · Guest DROP. Host console unaffected."],
    ["10.77.50.0/24", "Admin DROP · Guest ACCEPT. Review the source subnet."],
  ],
  30: [
    "Effective grants",
    [
      "Inherited PVEAdmin plus PVEAuditor",
      "Power operations still permitted. Grants accumulate.",
    ],
    [
      "PVEAuditor on VM 910 only",
      "VM 910 visible. Power controls denied. VM 911 hidden.",
    ],
  ],
  31: [
    "VM backup mode",
    [
      "Stop",
      "The scheduled shutdown would break the availability requirement.",
    ],
    [
      "Snapshot",
      "Guest freeze and thaw succeeded. Backup finished. Validate a restored copy.",
    ],
  ],
  32: [
    "Retention preview",
    ["keep-last=3", "Retain Tue, Wed and Thu. Mon would expire."],
    ["keep-last=4", "Retain Mon through Thu. Check the next backup window."],
  ],
  33: [
    "Source SSD A fails",
    ["Placement A", "The source and datastore are both lost."],
    ["Placement B", "Independent disk B remains available. Test the restore."],
  ],
  35: [
    "Restore plan",
    ["Reuse 910", "Stop. The source is running."],
    ["950 on vmbr0", "Duplicate address risk. Disconnect the adapter first."],
    [
      "950 disconnected",
      "Boot complete. Application checksum matches. Original VM online.",
    ],
  ],
  38: [
    "Update rehearsal",
    ["Remove proxmox-ve", "Stop. Inspect repository suites and dependencies."],
    ["Clean plan without recovery test", "Hold. Recovery remains unproven."],
    [
      "Clean plan, recovery tested and approved",
      "Example after reboot · pve-manager 9.3.1. Check the running kernel, storage and guest health.",
    ],
  ],
  40: [
    "Matcher severity",
    ["info", "Backup error unmatched. Information event routed to mail-ops."],
    [
      "error",
      "Backup error routed to mail-ops. Information event unmatched. No message sent.",
    ],
  ],
  41: [
    "Backup schedule",
    ["Peak", "await 90 ms · wa 62% · six blocked tasks"],
    [
      "Off peak",
      "Same reporting load · await 5 ms · wa 3% · zero blocked tasks",
    ],
  ],
  42: [
    "Guest clock",
    ["12:02 UTC", "480 seconds behind. Login rejected."],
    ["12:10 UTC", "No skew. Test login accepted."],
  ],
  43: [
    "Join candidate",
    [
      "Occupied node",
      "Guest 910 conflicts. Existing node configuration is at risk.",
    ],
    [
      "Empty test node",
      "No VMID collision. Check names, time, addresses and cluster traffic next.",
    ],
  ],
  46: [
    "Owner A fencing",
    ["Pending", "No start on B. A could still write to the disk."],
    [
      "Confirmed",
      "Quorum, shared storage and capacity verified. One instance on B.",
    ],
  ],
  47: [
    "Test CPU",
    ["Host with AVX2", "Destination cannot supply AVX2. Cancel migration."],
    [
      "Shared baseline without AVX2",
      "CPU checks pass. Test application compatibility before migration.",
    ],
  ],
  48: [
    "Placement after loss of one chassis",
    [
      "Three virtual nodes on one host",
      "Zero nodes remain. The service is unavailable.",
    ],
    [
      "Three independent hosts",
      "Two nodes remain. Check monitor quorum, replica placement and minimum pool size.",
    ],
  ],
  50: [
    "Separated token grant on /nodes/lab-a",
    ["None", "Status GET 403. Write denied."],
    [
      "Sys.Audit",
      "Status GET 200. Write denied. User permissions still limit the token.",
    ],
  ],
  51: [
    "Clone source",
    ["Old instance", "First boot complete. Resolver remains 10.77.9.9."],
    [
      "Fresh corrected template",
      "Resolver 10.77.9.2. Compare against manifest v4.",
    ],
  ],
  52: [
    "Node 3",
    ["Available", "B fits on node 3 with 2 GiB left before overhead."],
    [
      "In maintenance",
      "Node 1 already runs A. Node 2 lacks 2 GiB. Hold maintenance.",
    ],
  ],
  53: [
    "Poll replay",
    ["09:00", "Running. Sample fresh."],
    ["09:05", "Unknown. One failure. Last success 09:00."],
    ["09:10", "Unknown. Stale sample. Open one collection incident."],
    ["09:15 timeout", "Incident already open. Suppress duplicate."],
  ],
  54: [
    "Recovery check",
    ["Application first", "Private name resolution failed."],
    ["DNS then application", "DNS answers. HTTP 503. Keep the outage page."],
    [
      "DNS and verified previous copy",
      "HTTP 200. Check data age and access before approving cutover.",
    ],
  ],
};

function experiment(root, id, e) {
  const [title, ...choices] = experiments[id];
  const widget = document.createElement("fieldset");
  widget.innerHTML = `<legend>Compare simulated outcomes</legend><label>${e(title)}<select>${choices.map(([label], i) => `<option value="${i}">${e(label)}</option>`).join("")}</select></label><output aria-live="polite"></output>`;
  const input = widget.querySelector("select");
  input.onchange = () => {
    widget.querySelector("output").textContent = choices[input.value][1];
  };
  input.onchange();
  root.append(widget);
}
