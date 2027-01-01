"""Rebuild the public unit inventory from the lessons and editorial decisions."""

import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path

from allsafe_ops.curriculum import (
    LESSONS,
    MEMBERS,
    PATHS,
    PATHWAYS,
    PLACEMENTS,
    PREFIX,
    REVIEWS,
    SKILLS,
    UNITS,
    uses_browser_proof,
)
from allsafe_ops.skills import GUEST_CHECKS, ROLES

OUTPUT = Path(__file__).resolve().parents[1] / "docs/learning/unit-audit.md"


def cell(value):
    return " ".join(str(value).split()).replace("|", r"\|").replace("<", "&lt;")


def render():
    inventory = OUTPUT.with_name("module-inventory.md").read_text(encoding="utf8")
    sources = dict(re.findall(r"\| \[([LNSHPA][0-9]+)\]\(([^)]+)\)", inventory))
    if sources.keys() != UNITS.keys():
        raise ValueError("Update the module inventory source links.")
    lines = [
        "# Phase 9 unit review",
        "",
        "Run `python -m scripts.curriculum_audit` to refresh this file. Use `--check` to detect drift.",
        "Edit the [review decisions](../../allsafe_ops/curriculum.lesson) and [pathways](../../allsafe_ops/curriculum.py) at the source.",
        "See the [findings and priorities](../roadmap/curriculum-review.md) and [module analysis](module-inventory.md).",
        "",
        "## Pathway coverage",
        "",
        "Shared units retain their original grade. Do not add the shared counts to the course total.",
        "",
        "| Pathway | Primary units | Additional references |",
        "|---|---:|---|",
    ]
    for k, path in PATHWAYS.items():
        shared = [c for c in MEMBERS[k] if REVIEWS[c].path != k]
        lines.append(
            f"| {k} {path.title} | {len(MEMBERS[k]) - len(shared)} | {', '.join(shared) or '—'} |"
        )
    lines.extend(
        [
            "",
            "## Course checks",
            "",
            "Selection counts include single and multiple choice. Browser counts include any unit with a client SQL check.",
            "The case count covers the course case field. A unit can also have a mission or an exercise.",
            "",
            "| Track | Units | Minutes | Cases | Questions | Selection | Browser units |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    prompts = defaultdict(list)
    for p in PATHS:
        units = [p.course[n] for n in p.order]
        questions = [q for u in units for q in u["questions"]]
        for u in units:
            for q in u["questions"]:
                prompts[" ".join(q["prompt"].casefold().split())].append(
                    f"{PREFIX[p.track]}{u['id']}"
                )
        lines.append(
            f"| {p.track} | {len(units)} | {sum(u['minutes'] for u in units)} | {sum(bool(u.get('case')) for u in units)} | {len(questions)} | {sum(q['kind'] in ('choice', 'multi') for q in questions)} | {sum(uses_browser_proof(u['questions']) for u in units)} |"
        )
    lines.extend(
        [
            "",
            "Repeated prompts after case and space normalization appear in these groups.",
            "",
        ]
    )
    for group in prompts.values():
        if len(group) > 1:
            lines.append("- " + ", ".join(group))
    lines.extend(
        [
            "",
            "## Skill and role crosswalk",
            "",
            "Each row shows the current role targets and possible sources of separate practical evidence.",
            "A shared skill does not prove that a guest exercise covers the full unit.",
            "A dash means no mapping in that registry. See [market evidence](job-market-gap-analysis.md) for the research limits.",
            "",
            "| Skill | Role and target level | Placement | Guest manifest |",
            "|---|---|---|---|",
        ]
    )
    for skill, meta in SKILLS.items():
        roles = [
            f"{name} L{role.targets[skill]}"
            for name, role in ROLES.items()
            if skill in role.targets
        ]
        guests = [
            slug for slug, checks in GUEST_CHECKS.items() if skill in checks.values()
        ]
        lines.append(
            f"| {skill} · {cell(meta.title)} | {', '.join(roles) or '—'} | {PLACEMENTS[skill][0] if skill in PLACEMENTS else '—'} | {', '.join(guests) or '—'} |"
        )
    lines.extend(
        [
            "",
            "## Individual decisions",
            "",
            "The gate is the immediate prerequisite. Earlier prerequisites still apply. The first objective sets the focus.",
            "Depth shows the difficulty, planned minutes and word count of the theory field alone.",
            "Check types describe the assessment format. Course evidence stops at level 1. Browser units give practice evidence only.",
            "The final column suggests an ungraded task for a synthetic fixture. Use the related project for a portfolio brief.",
            "",
            " · ".join(
                f"{n} {label.lower()}"
                for label, n in sorted(
                    Counter(r.action for r in REVIEWS.values()).items()
                )
            ),
        ]
    )
    for p in PATHS:
        prefix = PREFIX[p.track]
        lines.extend(
            [
                "",
                f"### {p.track.capitalize() if prefix not in ('S', 'A') else p.track.upper()}",
                "",
                "| Unit and first objective | Gate | Depth | Tool and checks | Path and skill | Decision and practice |",
                "|---|---|---|---|---|---|",
            ]
        )
        for i, n in enumerate(p.order):
            code = f"{prefix}{n}"
            u = p.course[n]
            review = REVIEWS[code]
            parents = (
                p.material.REQUIRES[n] if prefix == "A" else p.order[max(0, i - 1) : i]
            )
            gate = ", ".join(f"{prefix}{j}" for j in parents) or "Start"
            counts = Counter(q["kind"] for q in u["questions"])
            checks = ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))
            lines.append(
                f"| [{code}]({sources[code]}) {cell(u['title'])} · {cell(u['objectives'][0])} "
                f"| {gate} | {u['difficulty']} · {u['minutes']} min · {len(u['theory'].split())} words "
                f"| {cell(p.tools[u['tool']])} · {checks} | {review.path} · {LESSONS[p.track][n]} "
                f"| **{review.action}** · {cell(review.task)} |"
            )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = render()
    if args.check:
        if OUTPUT.read_text(encoding="utf8") != report:
            raise SystemExit(
                "Refresh docs/learning/unit-audit.md with python -m scripts.curriculum_audit"
            )
    else:
        OUTPUT.write_text(report, encoding="utf8")
