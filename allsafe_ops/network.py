"""Network Administration assessments. Only server results grant access."""

import ipaddress
import json
import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, StrictBool

from .db import audit, now, rows, transaction
from .pathway import COURSE, ORDER
from .pathway.hints import HINTS
from .pathway.previous import TOPICS as PREVIOUS
from .security import Input, authenticate

router = APIRouter(prefix="/api/network")
Learner = Annotated[dict, Depends(authenticate)]
TOOLS = {
    "terminal": "Troubleshooting terminal",
    "packets": "Packet inspection",
    "subnet": "CIDR trainer",
    "vlan": "VLAN simulator",
    "firewall": "Firewall simulator",
    "route": "Routing simulator",
}


class Answer(Input):
    answer: str | list[str]


class Check(Input):
    checked: StrictBool


class Time(Input):
    seconds: int = Field(strict=True, ge=1, le=30)


def evaluate(q, raw):
    kind = q["kind"]
    if kind in ("order", "multi", "match"):
        if (
            not isinstance(raw, list)
            or not raw
            or len(raw) > len(q["choices"])
            or len(set(raw)) != len(raw)
            or not set(raw) <= set(q["choices"])
            or (kind != "multi" and len(raw) != len(q["key"]))
        ):
            raise HTTPException(422, "Choose distinct listed values for each entry.")
        return raw, (set(raw) == set(q["key"]) if kind == "multi" else raw == q["key"])
    if not isinstance(raw, str) or not raw.strip() or len(raw) > 160:
        raise HTTPException(422, "Enter a short answer.")
    value = raw.strip()
    if kind == "choice" and value not in q["choices"]:
        raise HTTPException(422, "Select a listed option.")

    def normalized(s):
        if kind == "ip":
            if "%" in s:
                raise ValueError
            return ipaddress.ip_address(s)
        if kind == "cidr":
            if not re.fullmatch(r"[^/]+/[0-9]{1,3}", s):
                raise ValueError
            return ipaddress.ip_network(s, strict=True)
        if kind == "number":
            if not re.fullmatch("[0-9]+", s):
                raise ValueError
            return int(s)
        if kind in ("exact", "choice"):
            return s
        return " ".join(s.casefold().split())

    accepted = [normalized(key) for key in q["key"].split("|")]
    try:
        return value, normalized(value) in accepted
    except ValueError:
        return value, False


def label(n):
    return "Topic " + str(n) if n <= 54 else COURSE[n]["ticket"]


def results(unit, row):
    answers = json.loads(row.get("answers", "{}"))
    total = len(unit["questions"])
    first = sum(a["first"] for a in answers.values())
    correct = sum(a["correct"] for a in answers.values())
    return {
        "score": 100 * correct // total,
        "attempted": len(answers),
        "total": total,
        "first": first,
        "first_score": 100 * first // total if len(answers) == total else None,
        "retries": sum(a["retries"] for a in answers.values()),
        "hints": len(json.loads(row.get("hints", "[]"))),
        "completed": row.get("completed"),
        "passed": bool(row.get("completed")),
        "seconds": row.get("seconds", 0),
    }


def progress(db, uid):
    saved = {
        r["unit"]: r for r in rows(db, "SELECT * FROM pathway WHERE uid=?", (uid,))
    }
    records = {
        r["unit"]: r
        for r in rows(db, "SELECT unit,status FROM network_tickets WHERE uid=?", (uid,))
    }
    units = []
    unlocked = True
    for i, n in enumerate(ORDER):
        unit = COURSE[n]
        row = saved.get(n, {})
        r = results(unit, row)
        status = "Available"
        if not unlocked:
            status = "Locked"
        elif r["passed"]:
            status = "Completed"
        elif r["attempted"] == r["total"]:
            status = "Needs Review"
        elif r["attempted"] or row.get("ready"):
            status = "Assessment Pending"
        elif row:
            status = "In Progress"
        info = {
            k: unit[k]
            for k in (
                "id",
                "title",
                "difficulty",
                "module",
                "stage",
                "challenge",
                "objectives",
                "equipment",
                "minutes",
                "ticket",
            )
        }
        units.append(
            dict(
                **info,
                **r,
                status=status,
                unlocked=unlocked,
                type=TOOLS[unit["tool"]],
                requires=label(ORDER[i - 1]) if i else "Basic Linux skills",
                record=records.get(n, {}).get("status"),
            )
        )
        unlocked = unlocked and r["passed"]
    return units


def load(db, uid, n, write=False):
    if n not in COURSE:
        raise HTTPException(404, "Topic not found.")
    before = ORDER[: ORDER.index(n)]
    done = {
        r[0]
        for r in db.execute(
            "SELECT unit FROM pathway WHERE uid=? AND completed IS NOT NULL", (uid,)
        )
    }
    if not set(before) <= done:
        raise HTTPException(
            403, "Pass " + label(next(i for i in before if i not in done)) + " first."
        )
    if write:
        db.execute(
            "INSERT INTO pathway(uid,unit) VALUES(?,?) ON CONFLICT DO NOTHING", (uid, n)
        )
    row = db.execute(
        "SELECT * FROM pathway WHERE uid=? AND unit=?", (uid, n)
    ).fetchone()
    return COURSE[n], dict(row or {})


def feedback(q, a):
    if a:
        return {
            "answer": a["answer"],
            "correct": a["correct"],
            "explanation": q["explanation"] if a["correct"] else None,
        }


@router.get("/archive")
def previous(user: Learner):
    with transaction() as db:
        saved = rows(
            db,
            "SELECT * FROM network_progress WHERE uid=? ORDER BY topic",
            (user["id"],),
        )
    output = []
    for r in saved:
        d = PREVIOUS[r["topic"] - 1]
        answers = json.loads(r["answers"])
        checks = json.loads(r["checks"])
        output.append(
            {
                "title": d["title"],
                "score": r["score"],
                "passed": bool(r["passed"]),
                "answers": [
                    dict(prompt=q["prompt"], **answers[str(i)])
                    for i, q in enumerate(d["questions"], 1)
                    if str(i) in answers
                ],
                "checks": [d["checklist"][i - 1] for i in checks],
                "steps": d["steps"],
                "evidence": d["evidence"],
            }
        )
    return output


@router.get("/{topic}")
def lesson(topic: int, user: Learner):
    uid = user["id"]
    with transaction() as db:
        unit, row = load(db, uid, topic)
        record = db.execute(
            "SELECT * FROM network_tickets WHERE uid=? AND unit=?", (uid, topic)
        ).fetchone()
        attempts = rows(
            db,
            "SELECT question,answer,correct,at FROM network_attempts WHERE uid=? AND unit=? ORDER BY id",
            (uid, topic),
        )
    answers = json.loads(row.get("answers", "{}"))
    hints = json.loads(row.get("hints", "[]"))
    questions = [
        {
            "prompt": q["prompt"],
            "choices": q["choices"],
            "kind": q["kind"],
            "labels": q["labels"],
            "result": feedback(q, answers.get(str(i))),
        }
        for i, q in enumerate(unit["questions"], 1)
    ]
    index = ORDER.index(topic)
    return {
        **unit,
        **results(unit, row),
        "questions": questions,
        "ready": bool(row.get("ready")),
        "checks": json.loads(row.get("checks", "[]")),
        "record": dict(record or {}),
        "history": attempts,
        "revealed": [HINTS[topic][-h - 1] for h in hints if h < 0],
        "next": ORDER[index + 1] if index + 1 < len(ORDER) else None,
    }


@router.post("/{topic}/answers/{number}")
def grade(topic: int, number: int, data: Answer, user: Learner):
    uid = user["id"]
    with transaction() as db:
        unit, row = load(db, uid, topic, True)
        total = len(unit["questions"])
        if not 1 <= number <= total:
            raise HTTPException(404, "Question not found.")
        q = unit["questions"][number - 1]
        value, correct = evaluate(q, data.answer)
        answers = json.loads(row["answers"])
        key = str(number)
        old = answers.get(key, {})
        if not old.get("correct"):
            answers[key] = {
                "answer": value,
                "correct": correct,
                "first": old.get("first", correct),
                "retries": old.get("retries", -1) + 1,
            }
            row["answers"] = json.dumps(answers)
            if (
                not row["completed"]
                and len(answers) == total
                and sum(a["correct"] for a in answers.values()) * 5 >= total * 4
            ):
                row["completed"] = now()
            db.execute(
                "UPDATE pathway SET answers=?,completed=? WHERE uid=? AND unit=?",
                (row["answers"], row["completed"], uid, topic),
            )
            db.execute(
                "INSERT INTO network_attempts(uid,unit,question,answer,correct,at) VALUES(?,?,?,?,?,?)",
                (uid, topic, number, json.dumps(value), correct, now()),
            )
        return {**results(unit, row), "result": feedback(q, answers[key])}


@router.post("/{topic}/hints/{number}")
def hint(topic: int, number: int, user: Learner):
    uid = user["id"]
    with transaction() as db:
        unit, row = load(db, uid, topic, True)
        answers = json.loads(row["answers"])
        hints = json.loads(row["hints"])
        if number == -1:
            text = HINTS[topic][0]
        elif number == -2 and -1 in hints:
            text = HINTS[topic][1]
        elif str(number) in answers and not answers[str(number)]["correct"]:
            text = unit["questions"][number - 1]["hint"]
        else:
            raise HTTPException(422, "Try the exercise or answer first.")
        if number not in hints:
            db.execute(
                "UPDATE pathway SET hints=? WHERE uid=? AND unit=?",
                (json.dumps(hints + [number]), uid, topic),
            )
        return {"hint": text}


@router.post("/{topic}/ready")
def ready(topic: int, user: Learner):
    with transaction() as db:
        load(db, user["id"], topic, True)
        db.execute(
            "UPDATE pathway SET ready=1 WHERE uid=? AND unit=?", (user["id"], topic)
        )
    return {"ready": True}


@router.post("/{topic}/time")
def study(topic: int, data: Time, user: Learner):
    with transaction() as db:
        load(db, user["id"], topic, True)
        db.execute(
            "UPDATE pathway SET seconds=seconds+? WHERE uid=? AND unit=?",
            (data.seconds, user["id"], topic),
        )
    return {"saved": True}


@router.put("/{topic}/checks/{number}")
def self_check(topic: int, number: int, data: Check, user: Learner):
    with transaction() as db:
        unit, row = load(db, user["id"], topic, True)
        if not 1 <= number <= len(unit["checklist"]):
            raise HTTPException(404, "Unknown check.")
        checks = set(json.loads(row["checks"]))
        if data.checked:
            checks.add(number)
        else:
            checks.discard(number)
        db.execute(
            "UPDATE pathway SET checks=? WHERE uid=? AND unit=?",
            (json.dumps(sorted(checks)), user["id"], topic),
        )
    return {"checked": data.checked}


class Ticket(Input):
    status: str
    notes: str = Field(max_length=8000)


@router.put("/{topic}/ticket")
def update_ticket(topic: int, data: Ticket, user: Learner):
    uid = user["id"]
    with transaction() as db:
        unit, _ = load(db, uid, topic, True)
        if not unit["ticket"]:
            raise HTTPException(404, "No practice ticket.")
        if data.status not in ("Investigating", "Escalated", "Resolved") or (
            data.status != "Investigating" and not data.notes.strip()
        ):
            raise HTTPException(
                422,
                "Select a ticket status and enter evidence before escalation or resolution.",
            )
        db.execute(
            """INSERT INTO network_tickets VALUES(?,?,?,?,?)
                    ON CONFLICT(uid,unit) DO UPDATE SET status=excluded.status,
                    notes=excluded.notes,updated=excluded.updated""",
            (uid, topic, data.status, data.notes, now()),
        )
        audit(db, "network.ticket", uid, detail=unit["ticket"] + " " + data.status)
    return {"status": data.status}
