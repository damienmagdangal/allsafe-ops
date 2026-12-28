// All inputs refer to disposable fixtures. No network requests or commands run here.
const drills = {
  55: {
    controls: [
      [
        "Clone attachment",
        "Disconnected",
        "vmbr0 · Management",
        "vmbr9 · Isolated",
      ],
      ["Access VLAN", "20", "30", "10"],
      ["Trusted ingress", "Block all", "Allow TCP 443", "Allow all"],
    ],
    test([bridge, vlan, policy]) {
      if (bridge === "Disconnected")
        return ["Link down. Inspect the clone NIC before connecting."];
      if (!bridge.startsWith("vmbr9"))
        return [
          "Safety stop. Management carries live traffic. Use the isolated bridge.",
        ];
      if (vlan !== "30")
        return [
          "ip neigh → 10.77.30.1 INCOMPLETE",
          "Gateway ARP requests stay on VLAN " +
            vlan +
            ". Check the server gateway VLAN.",
        ];
      return [
        "ip neigh → 10.77.30.1 REACHABLE",
        policy === "Block all"
          ? "HTTPS timed out · Rule 1 blocked TCP 443"
          : "HTTPS → 200 OK",
        policy === "Allow all"
          ? "TCP 22 reachable · Management exposed"
          : "TCP 22 blocked · Policy log confirmed",
        policy === "Allow TCP 443"
          ? "Checks passed. Record both connection tests."
          : "Review the source interface policy.",
      ];
    },
  },
  56: {
    controls: [
      ["JDBC target", "db:5433", "localhost:5432", "db:5432"],
      ["Application role", "Missing login", "Report reader", "Database owner"],
      ["Verification", "Process check", "Report request"],
    ],
    test([target, role, probe]) {
      const events = ["GET /health → HTTP 200 · Process running"];
      if (probe === "Process check")
        return [...events, "The dependency is untested. Check a report."];
      if (target !== "db:5432")
        return [
          ...events,
          "JDBC → " + target + " refused · HTTP 500",
          "Inspect the Compose service name and internal listener.",
        ];
      if (role === "Missing login")
        return [
          ...events,
          "pg_isready → accepting",
          "SQLSTATE 28000 · Role cannot log in",
          "Ask the database owner to verify the application identity.",
        ];
      return [
        ...events,
        "SELECT 1 → 1",
        "GET /reports → HTTP 200 · 20 rows",
        role === "Database owner"
          ? "Excess access. Use the approved reader role."
          : "Checks passed. Record the endpoint, role and report result.",
      ];
    },
  },
  57: {
    controls: [
      ["Restore set", "09:45 files + 09:00 database", "09:45 matched pair"],
      ["Management access", "Any VLAN", "VLAN 10 only", "None"],
      ["Private DNS", "Outage page", "Restored clone"],
    ],
    test([copy, access, route]) {
      const intact = copy.endsWith("matched pair"),
        restricted = access === "VLAN 10 only";
      const events = [
        intact
          ? "File checksum and metadata match · Test login successful"
          : "Metadata gap · Missing file entries",
        restricted
          ? "Admin SSH available · Guest SSH denied"
          : access === "None"
            ? "Admin locked out"
            : "Guest SSH exposed",
      ];
      if (!intact || !restricted)
        return [
          ...events,
          route === "Restored clone"
            ? "Unsafe cutover. Restore the outage page."
            : "Keep the outage page until both checks pass.",
        ];
      return [
        ...events,
        route === "Restored clone"
          ? "Checks passed. Trusted HTTPS → 200. Record recovery time and hand over."
          : "Ready for approved DNS change. Clients still reach the outage page.",
      ];
    },
  },
};

export function drill(root, id, e, scenarios = drills) {
  const { controls, test } = scenarios[id];
  root.innerHTML =
    '<h3>Recovery drill · Simulation</h3><p>Change the isolated configuration. Run the checks again until the service and access tests pass.</p><form class="drill">' +
    controls
      .map(
        ([label, ...options]) =>
          "<label>" +
          e(label) +
          "<select>" +
          options.map((v) => "<option>" + e(v) + "</option>").join("") +
          "</select></label>",
      )
      .join("") +
    '<div class="actions"><button type="submit">Run checks</button><button type="reset">Reset drill</button></div><output aria-live="polite"></output></form>';
  const form = root.querySelector("form"),
    out = form.querySelector("output");
  form.onsubmit = (ev) => {
    ev.preventDefault();
    const report = test(
      [...form.querySelectorAll("select")].map((s) => s.value),
    );
    out.innerHTML = report.map((s) => "<p>" + e(s) + "</p>").join("");
  };
  form.onreset = form.onchange = () => out.replaceChildren();
}
