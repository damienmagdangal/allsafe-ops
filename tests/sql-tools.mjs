import test from "node:test";
import assert from "node:assert/strict";
import { PGlite } from "@electric-sql/pglite";
import { parse } from "pgsql-ast-parser";
import { readFileSync } from "node:fs";
import { tasks } from "../allsafe_ops/static/adops/tasks.js";
import { bank } from "../allsafe_ops/static/adops/bank.js";
import { minutes, quizzes } from "../allsafe_ops/static/adops/prep.js";
import {
  prepare,
  proofVersion,
  check,
  execute,
  difference,
} from "../allsafe_ops/static/adops/engine.js";
test("Interview scope and unique prompts", () => {
  assert.equal(
    minutes.reduce((a, b) => a + b),
    360,
  );
  assert.deepEqual(
    quizzes.map((a) => a.length),
    [5, 5, 5, 5, 5, 5],
  );
  assert.deepEqual(
    bank.map((g) => g.length),
    [30, 20, 15, 15, 15, 20, 15, 10, 10],
  );
  assert.equal(new Set(bank.flat().map((q) => q.prompt)).size, 150);
});
test("PostgreSQL validation, alternative queries, errors, isolation and mobile fixtures", async () => {
  const files = Object.fromEntries(
    ["schema", "seed", "indexes", "variant"].map((k) => [
      k,
      readFileSync(
        new URL("../allsafe_ops/static/adops/" + k + ".sql", import.meta.url),
        "utf8",
      ),
    ]),
  );
  for (const light of [true, false]) {
    const db = new PGlite();
    try {
      await prepare(db, files, light);
      assert.equal(
        (await execute(db, "SELECT count(*) FROM impressions")).rows[0][0],
        light ? 400 : 10000,
      );
      const [wallTime, day, instant, empty] = (
        await execute(
          db,
          `SELECT timestamp '2024-03-10 02:30:00.123456', date '2024-03-10',
                  timestamptz '2024-03-10 09:30+08', null::timestamp`,
        )
      ).rows[0];
      assert.equal(wallTime, "2024-03-10 02:30:00.123456");
      assert.equal(day, "2024-03-10");
      assert.equal(instant.toISOString(), "2024-03-10T01:30:00.000Z");
      assert.equal(empty, null);
      const { targets, proofVersion: generated } = JSON.parse(
        readFileSync("allsafe_ops/sql/examples.json"),
      );
      assert.equal(generated, proofVersion);
      for (const task of tasks) {
        const { problem, proof } = await check(db, task.sql, task, parse);
        assert.equal(problem, "", task.goal);
        assert.ok(
          targets[task.id].digests.includes(
            createHash("sha256").update(proof).digest("hex"),
          ),
          task.goal,
        );
      }
      if (!light) {
        await assert.rejects(
          execute(
            db,
            "delete from impressions where id%4<>0",
            "practice",
            true,
          ),
          /600 rows/,
        );
        assert.equal(
          (await execute(db, "select count(*) from impressions")).rows[0][0],
          10000,
        );
      }
      const grade = async (n, sql) =>
        (await check(db, sql, tasks[n - 1], parse)).problem;
      assert.equal(
        await grade(
          1,
          "select id,name from campaigns where status in ('active') order by name desc",
        ),
        "",
      );
      assert.match(await grade(1, "select id from campaigns"), /column/);
      assert.match(
        await grade(3, "select id from advertisers where id in (4,8,12,16)"),
        /Second dataset/,
      );
      assert.match(
        await grade(3, "select id from advertisers where email is not null"),
        /Unexpected/,
      );
      assert.match(
        await grade(
          3,
          "select id from advertisers where email is null limit 1",
        ),
        /Missing/,
      );
      assert.match(
        await grade(
          3,
          "select id from advertisers where email is null union all select 4",
        ),
        /Duplicate/,
      );
      assert.match(
        await grade(4, "select * from (" + tasks[3].sql + ") q order by id"),
        /sorting/,
      );
      assert.match(
        await grade(
          12,
          "select sum(spent_today)+0.001 as total from campaigns",
        ),
        /values/,
      );
      assert.match(
        await grade(
          18,
          "select distinct status,count(*) over(partition by status) as attempts from transactions",
        ),
        /GROUP BY/,
      );
      await assert.rejects(
        execute(
          db,
          "select i.id from impressions i cross join campaigns c limit 601",
        ),
      );
      await assert.rejects(execute(db, "delete from campaigns"));
      await assert.rejects(execute(db, "select 1; drop table campaigns"));
      await assert.rejects(execute(db, "select * from sql_practice"));
      await assert.rejects(
        execute(
          db,
          "update baseline.campaigns set status='paused'",
          "practice",
          true,
        ),
      );
      await execute(
        db,
        "update campaigns set status='paused'",
        "practice",
        true,
      );
      assert.equal(await grade(1, tasks[0].sql), "");
      for (const [a, b] of [
        ["NULL::integer", "0"],
        ["date '2024-01-01'", "date '2024-01-02'"],
      ])
        assert.ok(
          difference(
            ...(await Promise.all(
              [a, b].map((v) => execute(db, "select " + v + " as x")),
            )),
          ),
        );
    } finally {
      await db.close();
    }
  }
});

import { transactionModel } from "../allsafe_ops/static/adops/tools.js";
import { createHash } from "node:crypto";
import { cases } from "../allsafe_ops/static/adops/diagnostics.js";
test("AdOps incident fixtures and database links", () => {
  const schema = JSON.parse(
    readFileSync("allsafe_ops/static/adops/schema.json"),
  );
  assert.equal(cases.length, 20);
  for (const [index, entry] of cases.entries()) {
    assert.equal(entry.id, "INC-SQL-" + (101 + index));
    assert.ok(schema[entry.table]);
    assert.ok(Object.values(entry).every(Boolean));
  }
});
test("Lock waits, deadlock, rollback and transaction visibility", () => {
  for (const level of ["Read Committed", "Repeatable Read"]) {
    const { act, committed } = transactionModel(level);
    act(0, "BEGIN");
    act(1, "BEGIN");
    act(0, "UPDATE");
    assert.equal(act(1, "READ"), "Row 1 = 100");
    act(0, "COMMIT");
    assert.equal(
      act(1, "READ"),
      "Row 1 = " + (level === "Read Committed" ? 110 : 100),
    );
    if (level === "Repeatable Read") {
      assert.match(act(1, "UPDATE"), /40001/);
      act(1, "BEGIN");
    }
    act(0, "BEGIN");
    act(0, "UPDATE", 0);
    act(1, "UPDATE", 1);
    assert.match(act(0, "UPDATE", 1), /Waiting/);
    assert.match(act(1, "UPDATE", 0), /40P01/);
    act(0, "UPDATE", 1);
    act(0, "ROLLBACK");
    assert.deepEqual(committed, [110, 200]);
  }
});
