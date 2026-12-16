import { PGlite, parse } from "../vendor/postgres.js";
import { prepare, execute, check } from "./engine.js";
import { tasks } from "./tasks.js";
const db = new PGlite();
async function load({ light, writes }) {
  const files = {};
  for (const name of ["schema", "seed", "indexes", "variant"])
    files[name] = await (await fetch("./" + name + ".sql")).text();
  await prepare(db, files, light);
  for (const sql of writes) await execute(db, sql, "practice", true);
}
let loading;
onmessage = async ({ data }) => {
  try {
    await (loading ??= load(data));
    postMessage({ ready: true });
    const start = performance.now();
    const answer = data.task
      ? await check(db, data.sql, tasks[data.task - 1], parse)
      : { result: await execute(db, data.sql, "practice", data.edit) };
    const { rows, fields, affectedRows } = answer.result;
    postMessage({
      ms: Math.round(performance.now() - start),
      problem: answer.problem,
      proof: answer.proof,
      rows,
      fields,
      affectedRows,
    });
  } catch (e) {
    postMessage({ error: e.message });
  }
};
