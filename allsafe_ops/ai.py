"""Private AI curriculum. Experiments run on synthetic values at course load."""

import inspect
from pathlib import Path

from .ai_experiments import EXPERIMENTS
from .knowledge import Article, create_article
from .pathway import STAGES, question
from .pathway.author import choice

TOOLS = {"experiment": "Python experiment", "project": "Enterprise project"}
REFERENCES = {
    "ai": "microsoft/AI-For-Beginners",
    "ml": "microsoft/ML-For-Beginners",
    "gen": "microsoft/generative-ai-for-beginners",
    "agents": "microsoft/ai-agents-for-beginners",
    "agentcourse": "huggingface/agents-course",
    "llm": "huggingface/course",
    "torch": "pytorch/tutorials/blob/main/beginner_source/basics/intro.py",
    "optim": "pytorch/tutorials/blob/main/beginner_source/basics/optimization_tutorial.py",
    "pitfalls": "scikit-learn/scikit-learn/blob/main/doc/common_pitfalls.rst",
    "metrics": "scikit-learn/scikit-learn/blob/main/doc/modules/model_evaluation.rst",
    "llama": "ggml-org/llama.cpp/blob/master/tools/server/README.md",
    "pve": "proxmox/pve-docs/blob/master/qm.adoc",
    "mlflow": "mlflow/mlflow",
    "colab": "googlecolab/colabtools",
}
# The four specializations run in parallel after the foundation project.
BLOCKS = (
    ("AI foundations", 1, 20, 61, 1),
    ("Machine learning and research", 21, 30, 62, 2),
    ("Deep learning and perception", 31, 40, 63, 2),
    ("LLM applications and agents", 41, 50, 64, 3),
    ("AI infrastructure and MLOps", 51, 60, 65, 3),
    ("Enterprise capstone", 66, 65, 66, 3),
)
MODULES = (
    "Problem framing and data",
    "Mathematics and validation",
    "Supervised learning",
    "Decisions and responsible AI",
    "Model selection and forecasting",
    "Inference and experiments",
    "Neural network engineering",
    "Vision and sequence models",
    "Language model applications",
    "Retrieval and agent safety",
    "Private inference and capacity",
    "Reliable model operations",
)
ORDER = []
REQUIRES = {}
for _, start, end, project, _stage in BLOCKS:
    for i in range(start, end + 1):
        REQUIRES[i] = (i - 1,) if i > start else (() if i == 1 else (61,))
        ORDER.append(i)
    REQUIRES[project] = (end,) if project != 66 else (62, 63, 64, 65)
    ORDER.append(project)


def ancestors(n):
    return {p for parent in REQUIRES[n] for p in (parent, *ancestors(parent))}


BEFORE = {n: tuple(sorted(ancestors(n), key=ORDER.index)) for n in ORDER}
COURSE = {}
HINTS = {}


def display(value):
    return str(round(value, 6)).removesuffix(".0")


def assessment(line, hint):
    prompt, options, why = line.split("~")
    key, _, wrong = options.partition("|")
    if wrong:
        return choice(prompt, key, wrong, why, hint)
    return question(
        prompt, key, why, hint, kind="decimal" if key[0] in "-0123456789" else "text"
    )


def read(block):
    header, mission, theory, setup, task, *questions = block.splitlines()
    number, ref, title = header.split(" ", 2)
    n = int(number)
    branch, _, _, project, stage = next(
        b for b in BLOCKS if b[1] <= n <= b[2] or b[3] == n
    )
    challenge = n == project
    if challenge:
        ticket, title = title.split(" · ", 1)
    else:
        ticket = f"LAB-AI-{n:03}"
    control, metric, lesson = setup.split("|")
    fn = EXPERIMENTS[n]
    # The downloadable code and the practice table share one reviewed implementation.
    code = inspect.getsource(fn).split("\n", 1)[1].strip()
    data = [display(fn(x)) for x in range(1, 6)]
    worked = f"{control} = 2 → {metric} = {data[1]}. {lesson}"
    quiz = [assessment(q, lesson if j % 2 else theory) for j, q in enumerate(questions)]
    if not challenge:
        value = display(fn(6))
        quiz.insert(
            1,
            question(
                f"Run the supplied function with x = 6. What number does it return for {metric}?",
                value,
                f"At x = 6, {fn.__name__} returns {value}. {lesson}",
                f"Replace the argument of {fn.__name__} with 6. Keep all other inputs fixed.",
                kind="decimal",
            ),
        )
    HINTS[n] = [
        lesson,
        f"Trace {fn.__name__} with x = 1 and x = 5. The results are {data[0]} and {data[4]}. Compare the intermediate values.",
    ]
    steps = [
        f"Set {control.lower()} to 2. Check the result against the worked example.",
        f"Predict the result for 4. Enter your prediction and check it. Trace the expression that produces {metric}.",
        f"Compare 1 and 5. Record the change in {metric} and explain it using the code.",
    ]

    COURSE[n] = {
        "id": n,
        "title": title,
        "stage": stage,
        "difficulty": STAGES[stage - 1],
        "module": branch + " project" if challenge else MODULES[(n - 1) // 5],
        "challenge": challenge,
        "domains": [branch],
        "tool": "project" if challenge else "experiment",
        "objectives": [
            f"Change the input ({control.lower()}). Explain the result ({metric}).",
            task.split(". ")[0].rstrip(".") + ".",
        ],
        "minutes": (180 if n == 66 else 95) if challenge else (25, 40, 45)[stage - 1],
        "ticket": ticket,
        "equipment": "Browser · optional Python 3 on CPU or a cloud notebook",
        "mission": mission,
        "theory": theory,
        "extra": task,
        "control": control,
        "metric": metric,
        "evidence": worked,
        "verify": lesson,
        "results": data,
        "fn": fn.__name__,
        "code": code + "\n\nprint(" + fn.__name__ + "(2))",
        "steps": steps,
        "rollback": "Reset the experiment. Discard modified copies. Stop any optional cloud runtime.",
        "reference": "https://github.com/" + REFERENCES[ref],
        "case": {
            "priority": "P2" if challenge else "P3",
            "impact": mission,
            "escalate": "Stop on a failed verification or an unclear permission. Send the input, expected result and observation to the AI lead.",
        },
        "checklist": [
            f"I reproduced {data[1]} at x = 2.",
            f"I compared {metric} at two more inputs.",
            "I documented the decision, limitations and rollback."
            if challenge
            else "I completed the independent task and recorded a limitation.",
        ],
        "questions": quiz,
    }


def sections(unit):
    return {
        "Assignment": unit["mission"],
        "Concept": unit["theory"],
        "Python experiment": "```python\n" + unit["code"] + "\n```",
        "Result": unit["evidence"],
        "Practice": unit["extra"],
        "Rollback": unit["rollback"],
        "Reference": unit["reference"],
    }


def draft(db, uid, unit):
    return create_article(
        db,
        uid,
        Article(
            title=unit["ticket"] + " · " + unit["title"],
            kind="Runbook" if unit["challenge"] else "Knowledge base article",
            category=f"AI / {unit['id']}",
            tags="AI Python " + unit["ticket"],
            body="\n\n".join("## " + k + "\n" + v for k, v in sections(unit).items())
            + f"\n\n[Review lesson](#ai/{unit['id']})",
        ),
    )


for file in ("ai.lesson", "ai_projects.lesson"):
    for block in (
        Path(__file__).with_name(file).read_text(encoding="utf-8").strip().split("\n\n")
    ):
        read(block)
