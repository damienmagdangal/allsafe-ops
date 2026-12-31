import {
  readFileSync as read,
  writeFileSync as write,
  readdirSync,
} from "node:fs";
import { createHash } from "node:crypto";
import { PGlite } from "@electric-sql/pglite";
import { parse } from "pgsql-ast-parser";
import { tasks } from "../allsafe_ops/static/adops/tasks.js";
import { prepare, execute, check, proofVersion } from "../allsafe_ops/static/adops/engine.js";
const path = "allsafe_ops/sql/",
  dir = "allsafe_ops/static/adops/";
const files = Object.fromEntries(
  ["schema", "seed", "indexes", "variant"].map((k) => [
    k,
    read(dir + k + ".sql", "utf8"),
  ]),
);
const db = new PGlite();
await prepare(db, files, false);
const examples = {},
  targets = {},
  solutions = {};
for (const file of readdirSync(path)
  .filter((f) => f.endsWith(".lesson"))
  .sort()) {
  for (const block of read(path + file, "utf8")
    .trim()
    .split("\n\n")) {
    const [header, , , sql] = block.split("\n"),
      id = header.split("/")[0];
    const result = await execute(db, sql);
    if (!result.rows.length || result.rows.length > 16) throw Error(header);
    examples[id] = {
      cols: result.fields.map((f) => f.name),
      rows: result.rows,
    };
  }
}
for (const task of tasks) {
  const { proof, result } = await check(db, task.sql, task, parse);
  if (!proof) throw Error(task.goal);
  solutions[task.id] = { proof, answer: task.sql };
  targets[task.id] = {
    digests: [createHash("sha256").update(proof).digest("hex")],
    prompt:
      task.goal +
      " Return " +
      result.fields.map((f) => f.name).join(", ") +
      ".",
    hint: task.concept,
    clue: task.clause,
  };
}
if (process.argv.includes("--proofs")) console.log(JSON.stringify(solutions));
else {
  const mobile = new PGlite();
  await prepare(mobile, files, true);
  for (const task of tasks) {
    const { proof } = await check(mobile, task.sql, task, parse);
    const digest = createHash("sha256").update(proof).digest("hex");
    if (!targets[task.id].digests.includes(digest))
      targets[task.id].digests.push(digest);
  }
  await mobile.close();
  write(
    path + "examples.json",
    JSON.stringify({ proofVersion, examples, targets }, null, 2) + "\n",
  );
  console.log(Object.keys(examples).length, "worked queries verified");
}
await db.close();
