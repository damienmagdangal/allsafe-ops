import test from "node:test";
import assert from "node:assert/strict";
import {
  sample,
  probability,
  train,
  evaluate,
  release,
} from "../allsafe_ops/static/ai-training.js";

test("Training reduces loss on the same synthetic records", () => {
  const rows = sample(240, 73);
  assert.deepEqual(rows, sample(240, 73));
  const run = train(rows, 60, 0.5);
  assert.equal(run.losses.length, 61);
  assert.ok(Math.abs(run.losses[0] - Math.log(2)) < 1e-10);
  assert.ok(run.losses.at(-1) < run.losses[0]);
  assert.deepEqual(run, train(rows, 60, 0.5));
});

test("Review policy changes costs without refitting weights", () => {
  const rows = sample(80, 81);
  const { weights } = train(sample(240, 73), 60, 0.5);
  function check(threshold) {
    return evaluate(rows, (row) => probability(weights, row) >= threshold);
  }
  const current = check(0.4);
  assert.equal(current.caught, 27);
  assert.equal(current.missed, 1);
  assert.equal(current.falseAlarms, 0);
  assert.equal(current.cost, 4);
  assert.equal(check(0.25).recall, 100);
  assert.equal(check(0.95).recall, 0);
  assert.equal(evaluate([{ urgent: 0 }], () => true).recall, null);
});

test("Release checks both recall and nearest-rank latency", () => {
  const good = [140, ...Array(19).fill(100)];
  assert.deepEqual(release({ recall: 90 }, good), { ready: true, p95: 100 });
  assert.equal(release({ recall: 89.99 }, good).ready, false);
  assert.equal(release({ recall: null }, good).ready, false);
  assert.equal(release({ recall: 100 }, [...good, 140]).ready, false);
});

import { retrieve } from "../allsafe_ops/static/ai-retrieval.js";
test("Filter by permission, freshness and available evidence before drafting", () => {
  const result = retrieve("backup queue worker", 2, false);
  assert.match(result.draft, /OBS-1/);
  assert.match(result.draft, /SOP-2/);
  assert.ok(!result.ranked.find((d) => d.id === "INT-5"));
  assert.equal(retrieve("backup queue", 1, false).draft, null);
  assert.equal(retrieve("backup queue", 2, true).draft, null);
  assert.equal(retrieve("unrelated", 2, false).draft, null);
  assert.match(retrieve("DATABASE REPORT", 2, false).draft, /SOP-3/);
});
