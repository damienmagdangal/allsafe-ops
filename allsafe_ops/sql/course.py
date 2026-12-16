"""Topic IDs and question positions also identify saved learning records."""

import json
from pathlib import Path

from ..knowledge import Article, create_article
from ..pathway import ORDER, STAGES, question
from ..pathway.author import choice, multi

BASE = Path(__file__).parent
DATA = json.loads((BASE / "examples.json").read_text())
MODULES = [
    "Relational Database Foundations",
    "Essential SQL Queries",
    "Data Investigation",
    "Intermediate SQL and Data Quality",
    "Database Administration Fundamentals",
    "Application and Database Support",
    "Advanced SQL and Performance",
    "Database Reliability and Enterprise Operations",
    "Cloud, Data Operations and Automation",
]
TOOLS = {
    "query": "Query lab",
    "join": "JOIN visualizer",
    "er": "Database Explorer",
    "monitor": "Diagnostic terminal",
    "locks": "Transaction simulator",
    "plan": "Performance simulator",
    "app": "Application architecture",
}
COURSE = {}
HINTS = {}
REFERENCES = {
    "mysql": "dev.mysql.com/doc/refman/8.4/en/",
    "oracle": "docs.oracle.com/en/database/oracle/oracle-database/19/refrn/",
    "java": "jdbc.postgresql.org/documentation/use/",
    "ubuntu": "documentation.ubuntu.com/server/how-to/databases/install-postgresql/",
    "python": "www.psycopg.org/psycopg3/docs/basic/usage.html",
    "aws": "docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html",
    "metrics": "prometheus.io/docs/practices/alerting/",
    "sre": "sre.google/workbook/implementing-slos/",
}


def parseq(line):
    if line.startswith("@"):
        task = line[1:]
        data = DATA["targets"][task]
        return {
            **question(
                data["prompt"],
                data["digests"],
                "Both result sets match. " + data["hint"],
                data["clue"],
                kind="sql",
            ),
            "task": int(task),
        }
    prompt, key, why, hint = line.split("~")
    if "::" in key:
        a, b = key.split("::")
        return (multi if "|" in a else choice)(prompt, a, b, why, hint)
    return question(prompt, key, why, hint, kind="number" if key.isdigit() else "text")


def read(block):
    header, mission, theory, sql, how, guided, mistake, independent, *questions = (
        block.splitlines()
    )
    meta, title = header.split(" ", 1)
    n, table, tool, ref, case = meta.split("/")
    n = int(n)
    i = (n - 1) // 18 if n < 55 else n - 55
    challenge = n > 54
    independent, *hints = independent.split("~")
    HINTS[n] = hints
    example = DATA["examples"][str(n)]
    ticket = (
        ["INC-DB-001", "INC-DB-002", "PRJ-DB-001"][i]
        if challenge
        else "SR-DB-" + str(200 + n)
    )
    goals = guided.split("|")
    assert (
        len(hints) == 2
        and len(goals) >= 2
        and (8 <= len(questions) <= 12 if challenge else 3 <= len(questions) <= 5)
    )
    COURSE[n] = {
        "id": n,
        "title": title,
        "table": table,
        "tool": tool,
        "case_id": int(case),
        "stage": i + 1,
        "difficulty": STAGES[i],
        "challenge": challenge,
        "module": "Practical challenge" if challenge else MODULES[(n - 1) // 6],
        "ticket": ticket,
        "minutes": ([75, 100, 150] if challenge else [30, 45, 60])[i],
        "equipment": "Browser · isolated PostgreSQL",
        "objectives": goals[:2],
        "mission": mission,
        "theory": theory,
        "command": sql,
        "interpretation": how,
        "steps": goals,
        "example": example,
        "mistake": mistake,
        "independent": independent,
        "verify": goals[-1],
        "rollback": "Discard disposable changes with Reset database. Keep the incident record.",
        "checklist": goals,
        "questions": [parseq(q) for q in questions],
        "reference": "https://"
        + REFERENCES.get(ref, "www.postgresql.org/docs/current/" + ref + ".html"),
        "case": {
            "priority": "P1" if challenge else "P3",
            "impact": mission,
            "symptom": title,
            "details": "Application Support · " + table,
            "timeline": "12:00 UTC · Request received. 12:05 · Evidence collected. Send the next update by 12:30.",
            "escalate": "Escalate customer impact, integrity risks and privileged changes to Engineering or the DBA.",
        },
    }


for file in sorted(BASE.glob("*.lesson")):
    for block in file.read_text(encoding="utf8").strip().split("\n\n"):
        read(block)

if set(COURSE) != set(ORDER):
    raise RuntimeError("Incomplete SQL curriculum")

RELATED = {
    2: ([14], [3, 10]),
    6: ([14, 18], [9, 10, 12]),
    17: ([15], [33]),
    27: ([8, 11], [34]),
    28: ([38], [36]),
    30: ([24, 26], [35]),
    31: ([14, 15], [12, 13, 33]),
    32: ([14], [10]),
    33: ([15], [10, 33]),
    34: ([30, 18], [10, 17, 34]),
    35: ([35], [32, 54]),
    36: ([15, 36], [17, 33]),
    39: ([38], [36]),
    43: ([20, 21, 40], [35]),
    45: ([24, 48], [35]),
    46: ([47], [42, 43]),
    47: ([8, 32], [34, 47]),
    48: ([36, 45], [46, 48]),
    49: ([34], [52]),
    50: ([49], [52]),
    52: ([52], [49, 50]),
    53: ([35, 54], [54]),
    54: ([54], [54]),
    57: ([45, 47, 53], [46, 48, 54]),
}


def sections(u):
    return {
        "Summary": u["mission"],
        "Database engine": "PostgreSQL · Allsafe AdOps. Other systems use simulated evidence.",
        "Concept": u["theory"],
        "SQL syntax": u["interpretation"],
        "Example query": "~~~sql\n" + u["command"] + "\n~~~",
        "Expected result": json.dumps(u["example"]),
        "Query explanation": u["steps"][0],
        "Diagnostic commands": "pg_isready -h db.test\nSELECT 1;",
        "Common errors": u["mistake"],
        "Troubleshooting": "\n".join("- " + x for x in u["steps"]),
        "Escalation criteria": u["case"]["escalate"],
        "Gotchas": u["verify"],
        "Official references": u["reference"],
    }


def draft(db, uid, u):
    body = "\n\n".join("## " + k + "\n\n" + v for k, v in sections(u).items())
    return create_article(
        db,
        uid,
        Article(
            title=u["ticket"] + " · " + u["title"],
            body=body,
            category="SQL pathway / " + str(u["id"]),
            kind="Runbook" if u["challenge"] else "Personal note",
            tags="sql adops " + u["ticket"],
        ),
    )
