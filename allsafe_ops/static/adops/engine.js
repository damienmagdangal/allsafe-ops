export const proofVersion = 2;
// DATE and TIMESTAMP WITHOUT TIME ZONE are calendar values. Passing them
// through a browser Date applies the learner's local offset and loses precision.
const resultOptions = {
  rowMode: "array",
  parsers: { 1082: (value) => value, 1114: (value) => value },
};
const numeric = [20, 21, 23, 700, 701, 1700];
function canonical(value, type) {
  if (value == null) return null;
  if (numeric.includes(type))
    return [
      "number",
      String(value)
        .replace(/(\.\d*?)0+$/, "$1")
        .replace(/\.$/, ""),
    ];
  return [type, String(value instanceof Date ? value.toISOString() : value)];
}
export function keys(result) {
  return result.rows.map((row) =>
    JSON.stringify(
      row.map((v, i) => canonical(v, result.fields[i].dataTypeID)),
    ),
  );
}
export function difference(actual, expected, ordered) {
  if (
    actual.fields.map((c) => c.name).join("\0") !==
    expected.fields.map((c) => c.name).join("\0")
  )
    return "Incorrect column selection. Check names and column order.";
  const a = keys(actual),
    b = keys(expected);
  if (a.length > b.length)
    return new Set(a).size < a.length
      ? "Duplicate records detected. Check join keys."
      : "Unexpected rows. Check filtering.";
  if (a.length < b.length)
    return "Missing rows. Check filters and missing relationships.";
  if (a.join("\n") === b.join("\n")) return "";
  if (a.sort().join("\n") !== b.sort().join("\n"))
    return "Incorrect values. Check filtering, NULL values and aggregation.";
  return ordered ? "Incorrect sorting. Check direction and tie breakers." : "";
}
export async function prepare(db, files, light) {
  await db.exec("SET TIME ZONE 'UTC'; CREATE ROLE trainee;");
  for (const schema of ["practice", "baseline", "alternate"]) {
    await db.exec(
      "CREATE SCHEMA " +
        schema +
        "; SET search_path=" +
        schema +
        ";" +
        files.schema +
        (light ? files.seed.replace("1,10000", "1,400") : files.seed) +
        files.indexes +
        (schema === "alternate" ? files.variant : "") +
        "GRANT USAGE ON SCHEMA " +
        schema +
        " TO trainee; GRANT SELECT ON ALL TABLES IN SCHEMA " +
        schema +
        " TO trainee;",
    );
  }
  await db.exec(
    "GRANT INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA practice TO trainee; SET ROLE trainee; SET search_path=practice; SET work_mem='2MB';",
  );
}
export async function execute(db, source, schema = "practice", write = false) {
  const sql = source.trim().replace(/;\s*$/, "");
  if (sql.length > 5000 || !sql) throw Error("Enter 1–5,000 characters.");
  const edit = /^(insert|update|delete)\b/i.test(sql);
  if (edit && (!write || schema !== "practice"))
    throw Error("Enable disposable edits in Free Practice first.");
  if (!edit && !/^(select|with)\b/i.test(sql))
    throw Error("Start with SELECT or WITH. Run one statement at a time.");
  if (
    /\b(pg_sleep\w*|pg_read\w*|set_config|copy|pg_terminate_backend|pg_cancel_backend|generate_series|repeat|lo_import|lo_export)\b/i.test(
      sql,
    )
  )
    throw Error("This function is outside the training sandbox.");
  if (edit) {
    await db.exec("BEGIN");
    try {
      const result = await db.query(sql, [], resultOptions);
      if (result.rows.length > 600 || result.affectedRows > 600)
        throw Error("Limit edits to 600 rows. No changes saved.");
      await db.exec("COMMIT");
      return result;
    } catch (error) {
      await db.exec("ROLLBACK");
      throw error;
    }
  }
  await db.exec("BEGIN READ ONLY; SET LOCAL search_path=" + schema);
  try {
    const res = await db.query(
      "SELECT * FROM (\n" + sql + "\n) AS practice_result LIMIT 601",
      [],
      resultOptions,
    );
    if (res.rows.length > 600)
      throw Error("More than 600 rows. Add a filter or LIMIT.");
    return res;
  } finally {
    await db.exec("ROLLBACK");
  }
}
export async function check(db, sql, task, parse) {
  let result;
  const evidence = [];
  for (const schema of ["baseline", "alternate"]) {
    const actual = await execute(db, sql, schema),
      expected = await execute(db, task.sql, schema);
    result ??= actual;
    const rows = keys(actual);
    evidence.push([
      actual.fields.map((f) => f.name),
      task.ordered ? rows : rows.sort(),
    ]);
    const problem = difference(actual, expected, task.ordered);
    if (problem)
      return {
        result,
        problem: (schema === "alternate" ? "Second dataset · " : "") + problem,
      };
  }
  if (task.requirement && !parse(sql)[0]?.[task.requirement])
    return { result, problem: "Use GROUP BY in the outer SELECT." };
  return { result, proof: JSON.stringify(evidence), problem: "" };
}
