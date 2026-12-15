"""Generate the public curriculum inventory. Run python -m scripts.network_inventory."""

from pathlib import Path

from allsafe_ops.pathway import COURSE, ORDER


def inventory():
    count = sum(len(COURSE[n]["questions"]) for n in ORDER if n <= 54)
    challenge = sum(len(COURSE[n]["questions"]) for n in ORDER if n > 54)
    lines = [
        "# Network Administration curriculum and question inventory",
        "",
        f"54 topics with {count} questions. Three practical challenges add {challenge} questions.",
        "The sequence below includes each prerequisite. Pass the previous assessment before you open the next unit.",
        "Run `python -m scripts.network_inventory` after editing the curriculum.",
        "",
        "| Unit | Stage | Topic or practical challenge | Minutes | Questions | Practice ticket |",
        "|---|---|---|---:|---:|---|",
    ]
    for n in ORDER:
        t = COURSE[n]
        label = f"{n:02}" if n <= 54 else f"Challenge {n - 54}"
        lines.append(
            f"| {label} | {t['difficulty']} | {t['title']} | {t['minutes']} "
            f"| {len(t['questions'])} | {t['ticket'] or '—'} |"
        )
    for n in ORDER:
        t = COURSE[n]
        label = f"Topic {n}" if n <= 54 else t["ticket"]
        lines += [
            "",
            f"## {label} · {t['title']}",
            "",
            f"{t['module']} · [Official reference]({t['reference']})",
            "",
            " · ".join(t["objectives"]),
            "",
        ]
        for i, q in enumerate(t["questions"], 1):
            lines.append(f"{i}. **{q['kind']}** · {q['prompt']}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "docs" / "NETWORK_INVENTORY.md"
    target.write_text(inventory(), encoding="utf-8")
