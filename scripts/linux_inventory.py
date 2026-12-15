"""Generate the public inventory without the assessment keys."""

from pathlib import Path

from allsafe_ops.linux import COURSE, MODULES, ORDER, TOOLS


def inventory():
    units = [COURSE[n] for n in ORDER]
    lines = [
        "# Linux System Administration inventory",
        "",
        "Run `python -m scripts.linux_inventory` to update this file. The order below is the prerequisite order.",
        "Each topic contains a guided exercise and an independent exercise. Every unit has one practice record.",
        "",
        "## Curriculum",
        "",
        "| Module | Topics | Lessons | Questions |",
        "|---|---|---:|---:|",
    ]
    for i, m in enumerate(MODULES):
        group = [u for u in units if u["module"] == m]
        lines.append(
            f"| {i + 1}. {m} | {group[0]['id']}–{group[-1]['id']} | {len(group)} | {sum(len(u['questions']) for u in group)} |"
        )
    for challenge in [False, True]:
        group = [u for u in units if u["challenge"] == challenge]
        lines.extend(
            [
                "",
                f"{len(group)} {'challenges' if challenge else 'topics'} · {sum(len(u['questions']) for u in group)} questions · {sum(u['minutes'] for u in group)} minutes",
            ]
        )
    lines += [
        "",
        "## Service Desk inventory",
        "",
        "| Ticket | Topic | Assignment | Priority | Configuration item |",
        "|---|---|---|---|---|",
    ]
    for u in sorted(units, key=lambda u: u["ticket"]):
        c = u["case"]
        lines.append(
            f"| {u['ticket']} | {u['id']} | {c['symptom']} | {c['priority']} | {u['ci']} |"
        )
    lines += ["", "## Lesson and question inventory"]
    for u in units:
        label = u["ticket"] if u["challenge"] else str(u["id"])
        lines += [
            "",
            f"### {label} · {u['title']}",
            "",
            f"{u['difficulty']} · {u['module']} · {u['minutes']} min · {TOOLS[u['tool']]} · [Official reference]({u['reference']})",
            "",
            " · ".join(u["objectives"]),
            "",
            u["independent"],
            "",
        ]
        lines += [
            f"{i}. **{q['kind']}** · {q['prompt']}"
            for i, q in enumerate(u["questions"], 1)
        ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (Path(__file__).resolve().parents[1] / "docs" / "LINUX_INVENTORY.md").write_text(
        inventory(), encoding="utf-8"
    )
