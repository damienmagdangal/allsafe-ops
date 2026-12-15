import test from "node:test";
import assert from "node:assert/strict";
import {
  octal,
  symbolic,
  serviceModel,
  storage,
  script,
  validateConfig,
} from "../allsafe_ops/static/linux-tools.js";

test("All permission patterns including special bits round-trip", () => {
  for (let n = 0; n <= 4095; n++) {
    const x = n.toString(8).padStart(4, "0");
    assert.equal(octal(symbolic(x)), x);
  }
  assert.equal(symbolic("4750"), "rwsr-x---");
  assert.equal(symbolic("1777"), "rwxrwxrwt");
  assert.throws(() => symbolic("888"));
  assert.throws(() => octal("rwxrwxrws"));
});
test("RAID and logical allocation enforce physical limits", () => {
  assert.deepEqual(storage(4, 32, "6", 2, 60, 50, 43, 40), {
    capacity: 64,
    down: false,
    free: 7,
    group: 10,
    full: false,
  });
  assert.equal(storage(4, 32, "5", 2, 24, 20, 18, 10).down, true);
  assert.equal(storage(2, 32, "1", 1, 24, 20, 18, 100).full, true);
  assert.equal(storage(4, 32, "10", 0, 64, 50, 50, 70).full, true);
  assert.throws(() => storage(3, 32, "10", 0, 10, 8, 1, 80));
  assert.throws(() => storage(2, 32, "1", 0, 24, 25, 10, 20));
});
test("Simulated process dependencies and worker lifecycle", () => {
  const m = serviceModel();
  assert.match(m.act(2, "Restart"), /Failed/);
  m.act(1, "Restart");
  m.act(2, "Restart");
  m.act(2, "Fork");
  assert.equal(m.jobs.at(-1).parent, m.jobs[2].pid);
  m.act(1, "Stop");
  assert.ok(m.jobs.slice(1).every((j) => !j.active));
});
test("Bash subset has data, control flow, filtering and bounded execution", () => {
  assert.equal(
    script(
      "show() {\necho $i\n}\nfor i in a b; do\nshow\ndone\nif [ 9 -gt 4 ]; then\nexit 5\nfi",
    ),
    "a\nb\nExit status 5",
  );
  assert.equal(script("echo bad | grep ok"), "\nExit status 1");
  assert.throws(() => script("rm /tmp/sample"));
  assert.throws(() => script("loop() {\nloop\n}\nloop"));
});
test("Configuration matching does not accept extra directives", () => {
  const valid = "PermitRootLogin no\nPubkeyAuthentication yes";
  assert.ok(validateConfig("SSH", valid));
  assert.ok(
    validateConfig(
      "Kubernetes",
      "readinessProbe:\n  httpGet:\n    path: /health\n    port: 8080",
    ),
  );
  assert.ok(
    !validateConfig("UFW", "ufw allow from any to any port 443 proto tcp"),
  );
  assert.ok(
    validateConfig("TLS", "ssl_certificate /etc/nginx/photos-fullchain.pem;"),
  );
  assert.ok(!validateConfig("SSH", valid + "\nPermitRootLogin yes"));
});
