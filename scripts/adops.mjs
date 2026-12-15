import { PGlite } from "@electric-sql/pglite";
import { parse } from "pgsql-ast-parser";
import {
  readFileSync as read,
  writeFileSync as write,
  mkdtempSync,
  mkdirSync,
  copyFileSync,
} from "node:fs";
import { execFileSync } from "node:child_process";
import { tasks, samples } from "../allsafe_ops/static/adops/tasks.js";
import { prepare, check, execute } from "../allsafe_ops/static/adops/engine.js";
import assert from "node:assert/strict";
const dir = "allsafe_ops/static/adops/",
  tmp = mkdtempSync("/tmp/adops-") + "/";
mkdirSync(tmp + "csv");
const files = {};
for (const name of ["schema", "seed", "indexes", "variant"]) {
  files[name] = read(dir + name + ".sql", "utf8");
  if (name !== "variant") write(tmp + name + ".sql", files[name]);
}
for (const file of ["README.md", "reset.sql"])
  copyFileSync("lab/adops/" + file, tmp + file);
const db = new PGlite();
await prepare(db, files, false);
const descriptions = [
  "Advertising customers",
  "Operator accounts",
  "Daily budget and delivery",
  "Creative assets",
  "Recorded views",
  "Visits after a view",
  "Customer actions",
  "Payment attempts",
  "Billing statements",
  "Java service events",
  "HTTP access history",
  "Database health samples",
  "Background schedules",
  "Job execution history",
  "Customer incidents",
  "Release history",
  "Daily campaign snapshots",
];
const schema = {};
let total = 0;
for (const [, name] of files.schema.matchAll(/CREATE TABLE ([a-z_]+)/g)) {
  const columns = (
    await db.query(
      "select column_name as name,data_type as type,is_nullable as nullable from information_schema.columns where table_schema='practice' and table_name=$1 order by ordinal_position",
      [name],
    )
  ).rows;
  const ddl = files.schema.split("CREATE TABLE " + name + "(")[1].split(";")[0];
  for (const c of columns)
    c.fk = ddl.match(
      new RegExp("\\b" + c.name + " integer[^,]*? REFERENCES (\\w+)"),
    )?.[1];
  const r = await execute(db, "select * from " + name + " order by id limit 4");
  const csv = (
    await db.query("select * from " + name + " order by id", [], {
      rowMode: "array",
    })
  ).rows;
  const val = (x) =>
    x == null
      ? ""
      : x instanceof Date
        ? x.toISOString().slice(0, 19).replace("T", " ")
        : '"' + String(x).replaceAll('"', '""') + '"';
  write(
    tmp + "csv/" + name + ".csv",
    columns.map((c) => c.name).join(",") +
      "\n" +
      csv.map((row) => row.map(val).join(",")).join("\n") +
      "\n",
  );
  total += csv.length;
  schema[name] = {
    description: descriptions.shift(),
    columns,
    rows: r.rows,
    count: csv.length,
  };
}
assert.equal(Object.keys(schema).length, 17);
assert.equal(schema.campaigns.columns[1].fk, "advertisers");
write(dir + "schema.json", JSON.stringify(schema, null, 2) + "\n");
write(
  tmp + "dictionary.md",
  "# AdOps · timestamps use UTC and amounts use PHP\n" +
    Object.entries(schema)
      .map(
        ([name, t]) =>
          "\n## " +
          name +
          " · " +
          t.description +
          " · " +
          t.count +
          " rows\n\n" +
          t.columns
            .map(
              (c) =>
                "- " +
                c.name +
                " · " +
                c.type +
                (c.name === "id" ? " · PK" : "") +
                (c.fk ? " · FK → " + c.fk + ".id" : "") +
                (c.nullable === "YES" ? " · optional" : ""),
            )
            .join("\n"),
      )
      .join("\n"),
);
write(
  tmp + "relationships.mmd",
  "erDiagram\n" +
    Object.entries(schema)
      .flatMap(([name, t]) =>
        t.columns
          .filter((c) => c.fk)
          .map(
            (c) =>
              "  " +
              c.fk +
              " " +
              (c.nullable === "YES" ? "|o" : "||") +
              "--o" +
              (name === "conversions" ? "|" : "{") +
              " " +
              name +
              " : " +
              c.name,
          ),
      )
      .join("\n") +
    "\n",
);
write(tmp + "sample_queries.sql", samples.join(";\n") + ";\n");
for (const t of tasks) {
  const { result, problem } = await check(db, t.sql, t, parse);
  assert.equal(problem, "", t.goal);
  t.cols = result.fields.map((c) => c.name).join(", ");
  t.count = result.rows.length;
}
write(
  dir + "targets.json",
  JSON.stringify(
    tasks.map((t) => ({ cols: t.cols, count: t.count })),
    null,
    2,
  ) + "\n",
);
write(
  tmp + "exercises.sql",
  tasks
    .map((t) => "-- " + t.id + ". " + t.goal + " Return " + t.cols + ".")
    .join("\n") + "\n",
);
write(
  tmp + "solutions.sql",
  tasks
    .map((t) => "-- " + t.id + ". " + t.goal + "\n" + t.sql + ";")
    .join("\n\n") + "\n",
);
execFileSync("python3", [
  "-c",
  'import shutil,sys;shutil.make_archive(sys.argv[1],"zip",sys.argv[2])',
  dir + "allsafe-adops",
  tmp,
]);
console.log({ total, exercises: tasks.length });
await db.close();
