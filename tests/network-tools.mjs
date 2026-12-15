import test from "node:test";
import assert from "node:assert/strict";
import {
  subnet,
  route,
  firewall,
  switchTest,
} from "../allsafe_ops/static/practice.js";

test("CIDR boundaries and bad input", () => {
  const s = subnet("192.168.40.77/26");
  assert.equal(s.last - s.first, 62);
  assert.equal(s.network % 256, 64);
  assert.equal(s.mask, 4294967232);
  assert.equal(subnet("0.0.0.0/0").last, 4294967295);
  assert.equal(subnet("255.255.255.255/32").first, 4294967295);
  assert.equal(subnet("10.0.0.1/31").end - subnet("10.0.0.1/31").first, 1);
  for (const input of [
    "1.2.3.4/33",
    "1.2.3.999/24",
    "1.2.3/0",
    "1.2.3.4/-1",
    "01.2.3.4/4",
  ])
    assert.throws(() => subnet(input));
});
test("Longest prefix before metric and no matching route", () => {
  const table =
    "10.0.0.0/8 direct 1\n10.60.2.0/24 10.0.0.2 55\n10.60.2.0/24 10.0.0.3 22";
  assert.equal(route(table, "10.60.2.7").hop, "10.0.0.3");
  assert.equal(route(table, "10.60.3.9").hop, "direct");
  assert.equal(route(table, "192.168.0.1"), undefined);
  assert.throws(() => route("10.0.0.5/24 direct 1", "10.0.0.5"));
});
test("Firewall first match, default deny and packet fields", () => {
  const allow = "allow 10.10.20.0/24 10.10.30.10 TCP 443",
    block = "block any any any any";
  const pkt = ["10.10.20.8", "10.10.30.10", "TCP", "443"];
  assert.match(firewall(allow + "\n" + block, ...pkt), /^ALLOW/);
  assert.match(firewall(block + "\n" + allow, ...pkt), /^BLOCK/);
  for (const [i, v] of ["10.10.50.8", "10.10.30.11", "UDP", "22"].entries())
    assert.match(firewall(allow, ...pkt.with(i, v)), /Default deny/);
  assert.throws(() => firewall(allow, ...pkt.with(3, "65536")));
});
test("Access PVID, tag membership and egress", () => {
  const ports = [
    { access: 20, pvid: 20, tags: [] },
    { access: null, pvid: 1, tags: [20, 30] },
    { access: 30, pvid: 30, tags: [] },
  ];
  assert.match(switchTest(ports, 0, 1, ""), /PASS · Tagged/);
  assert.match(switchTest(ports, 1, 0, "20"), /PASS · Untagged/);
  assert.match(switchTest(ports, 1, 0, "50"), /BLOCK/);
  assert.match(switchTest(ports, 0, 2, ""), /BLOCK/);
  ports[0].pvid = 30;
  assert.match(switchTest(ports, 0, 1, ""), /BLOCK/);
});
