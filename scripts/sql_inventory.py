"""Run from the repository root after rebuilding SQL example outputs."""

import json
import subprocess
from pathlib import Path

from allsafe_ops.sql.course import COURSE, MODULES, ORDER, TOOLS

js = """
import {tasks} from './allsafe_ops/static/adops/tasks.js';
import {bank,groups} from './allsafe_ops/static/adops/bank.js';
import {cases} from './allsafe_ops/static/adops/diagnostics.js';
import {sessions,minutes} from './allsafe_ops/static/adops/prep.js';
console.log(JSON.stringify({tasks,bank,groups,cases,sessions,minutes}));
"""
practice = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", js], text=True)
)


def count(ids):
    return sum(len(COURSE[i]["questions"]) for i in ids)


lines = [
    "# SQL and Database Support inventory",
    "",
    f"Each of the 54 topics has a guided exercise and an independent exercise. The topics contain {count(range(1, 55))} questions.",
    f"The three practical challenges add {count([55, 56, 57])} questions. Each challenge follows its stage.",
    "Some challenges reuse earlier query drills. Each check uses the same two data variants for the selected seed size.",
    "",
    "Open the links after signing in to the local service. Locked units require the previous pass.",
    "",
    "| Module | Topics | Questions |",
    "|---|---|---:|",
]
for i, title in enumerate(MODULES):
    start = 6 * i + 1
    lines.append(
        f"| {i + 1}. {title} | {start}–{start + 5} | {count(range(start, start + 6))} |"
    )

for n in ORDER:
    u = COURSE[n]
    label = u["ticket"] if u["challenge"] else str(n)
    if n in (1, 19, 37):
        lines += [
            "",
            f"## Stage {u['stage']} · {u['difficulty']}",
            "",
            "| Unit | Tool | Questions | Query drills |",
            "|---|---|---:|---|",
        ]
    ids = ", ".join(str(q["task"]) for q in u["questions"] if "task" in q)
    lines.append(
        f"| [{label}. {u['title']}](http://127.0.0.1:8000/#sql/{n}) | {TOOLS[u['tool']]} | {len(u['questions'])} | {ids or '—'} |"
    )

lines += [
    "",
    "## Query drills",
    "",
    "Use **Query Challenges** or the [PostgreSQL package](../allsafe_ops/static/adops/allsafe-adops.zip).",
    "",
]
for t in practice["tasks"]:
    lines.append(f"{t['id']}. {t['goal']}")
lines += [
    "",
    "## AdOps incidents",
    "",
    "| Service Desk | Incident | Practice table |",
    "|---|---|---|",
]
for i, t in enumerate(practice["cases"]):
    lines.append(
        f"| [{t['id']}](http://127.0.0.1:8000/#sql/tickets/{i}) | {t['title']} | "
        + chr(96)
        + t["table"]
        + chr(96)
        + " |"
    )
lines += [
    "",
    "## Interview practice",
    "",
    "The independent preparation track includes INC-CS-001 and six five-question checks.",
    "",
]
for i, (s, m) in enumerate(
    zip(practice["sessions"], practice["minutes"], strict=True), 1
):
    lines.append(f"{i}. {s} · {m} minutes")
lines += [
    "",
    "## Mock interview question bank",
    "",
    "The [interview bank](../allsafe_ops/static/adops/bank.js) includes model responses and accepted fixed answers.",
    "",
]
for name, group in zip(practice["groups"], practice["bank"], strict=True):
    lines += ["### " + name + " · " + str(len(group)), ""]
    lines.extend(f"{i}. {q['prompt']}" for i, q in enumerate(group, 1))
    lines.append("")
Path("docs/SQL_INVENTORY.md").write_text("\n".join(lines), encoding="utf8")
