"""Shared pathway assessments. Only server results grant access."""

import hashlib
import ipaddress
import json
import re
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, StrictBool

from . import ai, homelab, linux, proxmox
from .db import audit, now, rows, transaction
from .evidence import record_lesson
from .linux.sandbox import Entry, Schedule, preview, session
from .pathway import COURSE, ORDER
from .pathway.hints import HINTS
from .pathway.previous import TOPICS as PREVIOUS
from .security import Input, authenticate
from .sql import course as database

router = APIRouter()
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
    direct: StrictBool = False
    elapsed: int = Field(default=0, strict=True, ge=0, le=30)
    answer: str | list[str]
    proof: str = Field(default="", max_length=100000)


class Check(Input):
    checked: StrictBool


class Time(Input):
    assessing: StrictBool = False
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
        if kind == "mode":
            if not re.fullmatch("[0-7]{3,4}", s):
                raise ValueError
            return int(s, 8)
        if kind == "command":
            return " ".join(s.split())
        if kind == "decimal":
            if not re.fullmatch(r"[+-]?(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)", s):
                raise ValueError
            return Decimal(s)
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


def results(unit, row):
    answers = json.loads(row.get("answers", "{}"))
    total = len(unit["questions"])
    first = sum(a["first"] for a in answers.values())
    correct = sum(a["correct"] for a in answers.values())
    return {
        "best": 100 * correct // total,
        "assessment_seconds": row.get("assessment_seconds", 0),
        "method": row.get("method") if row.get("completed") else None,
        "draft": row.get("draft"),
        "hands_on": len(json.loads(row.get("checks", "[]"))) == len(unit["checklist"]),
        "missed": [
            unit["questions"][int(i) - 1]["prompt"]
            for i, a in answers.items()
            if not a["first"]
        ],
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


def feedback(q, a):
    if a:
        return {
            "answer": a["answer"],
            "correct": a["correct"],
            "explanation": q["explanation"] if a["correct"] else None,
        }


@router.get("/api/network/archive")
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


class Ticket(Input):
    status: str
    notes: str = Field(max_length=8000)


class Pathway:
    """Keep public topic numbers stable across tracks."""

    def __init__(self, track, course, hints, tools, offset):
        self.track = track
        self.course = course
        self.hints = hints
        self.tools = tools
        self.offset = offset
        self.order = {"homelab": homelab.ORDER, "ai": ai.ORDER}.get(track, ORDER)
        self.material = {
            "sql": database,
            "homelab": homelab,
            "proxmox": proxmox,
            "ai": ai,
            "linux": linux,
        }.get(track)
        sub = APIRouter(prefix="/api/" + track)
        sub.get("/{topic}")(self.lesson)
        sub.post("/{topic}/answers/{number}")(self.grade)
        sub.post("/{topic}/hints/{number}")(self.hint)
        sub.post("/{topic}/ready")(self.ready)
        sub.post("/{topic}/time")(self.study)
        sub.put("/{topic}/checks/{number}")(self.self_check)
        sub.put("/{topic}/ticket")(self.update_ticket)
        router.include_router(sub)

    def label(self, n):
        return (
            self.course[n]["ticket"]
            if self.course[n]["challenge"]
            else "Topic " + str(n)
        )

    def prerequisites(self, n):
        if self.track == "ai":
            return ai.BEFORE[n]
        return self.order[: self.order.index(n)]

    def requirement_label(self, n, i):
        if self.track == "ai":
            return ", ".join(self.label(p) for p in ai.REQUIRES[n]) or "No prerequisite"
        if i:
            return self.label(self.order[i - 1])
        return (
            "No prerequisite"
            if self.track in ("sql", "homelab", "proxmox")
            else "Basic Linux skills"
        )

    def progress(self, db, uid):
        saved = {
            r["unit"] - self.offset: r
            for r in rows(db, "SELECT * FROM pathway WHERE uid=?", (uid,))
        }
        records = {
            r["unit"] - self.offset: r
            for r in rows(
                db, "SELECT unit,status FROM network_tickets WHERE uid=?", (uid,)
            )
        }
        units = []
        completed = {n for n, row in saved.items() if row.get("completed")}
        for i, n in enumerate(self.order):
            unlocked = completed.issuperset(self.prerequisites(n))
            unit = self.course[n]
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
                    type=self.tools[unit["tool"]],
                    requires=self.requirement_label(n, i),
                    domains=unit.get("domains", []),
                    record=records.get(n, {}).get("status"),
                )
            )
        return units

    def load(self, db, uid, n, write=False):
        if n not in self.course:
            raise HTTPException(404, "Topic not found.")
        before = self.prerequisites(n)
        done = {
            r[0] - self.offset
            for r in db.execute(
                "SELECT unit FROM pathway WHERE uid=? AND completed IS NOT NULL", (uid,)
            )
        }
        if not set(before) <= done:
            raise HTTPException(
                403,
                "Pass "
                + self.label(next(i for i in before if i not in done))
                + " first.",
            )
        if write:
            db.execute(
                "INSERT INTO pathway(uid,unit) VALUES(?,?) ON CONFLICT DO NOTHING",
                (uid, n + self.offset),
            )
        row = db.execute(
            "SELECT * FROM pathway WHERE uid=? AND unit=?", (uid, n + self.offset)
        ).fetchone()
        return self.course[n], dict(row or {})

    def lesson(self, topic: int, user: Learner):
        uid = user["id"]
        with transaction() as db:
            unit, row = self.load(db, uid, topic)
            record = db.execute(
                "SELECT * FROM network_tickets WHERE uid=? AND unit=?",
                (uid, topic + self.offset),
            ).fetchone()
            attempts = rows(
                db,
                "SELECT question,answer,correct,at FROM network_attempts WHERE uid=? AND unit=? ORDER BY id",
                (uid, topic + self.offset),
            )
        if self.track == "linux":
            # Stable handoff windows vary by account without changing the graded evidence.
            minute = (uid * 17 + topic * 11) % 45
            timeline = f"Dispatch log · 08:{minute:02} received · 08:{minute + 5:02} assigned · 08:{minute + 10:02} evidence attached. See F for the recorded system timeline."
            unit = {**unit, "case": {**unit["case"], "timeline": timeline}}
        answers = json.loads(row.get("answers", "{}"))
        hints = json.loads(row.get("hints", "[]"))
        questions = [
            {
                "prompt": q["prompt"],
                "choices": q["choices"],
                "kind": q["kind"],
                "labels": q["labels"],
                **({"task": q["task"]} if q["kind"] == "sql" else {}),
                "result": feedback(q, answers.get(str(i))),
            }
            for i, q in enumerate(unit["questions"], 1)
        ]
        index = self.order.index(topic)
        following = self.order[index + 1] if index + 1 < len(self.order) else None
        if self.track == "ai" and unit["challenge"] and following:
            following = "path"
        return {
            **unit,
            **results(unit, row),
            "questions": questions,
            "sections": self.material.sections(unit) if self.offset else {},
            "ready": bool(row.get("ready")),
            "checks": json.loads(row.get("checks", "[]")),
            "record": dict(record or {}),
            "history": attempts,
            "revealed": [self.hints[topic][-h - 1] for h in hints if h < 0],
            "next": following,
        }

    def grade(self, topic: int, number: int, data: Answer, user: Learner):
        uid = user["id"]
        with transaction() as db:
            unit, row = self.load(db, uid, topic, True)
            total = len(unit["questions"])
            if not 1 <= number <= total:
                raise HTTPException(404, "Question not found.")
            q = unit["questions"][number - 1]
            if q["kind"] == "sql":
                if (
                    not isinstance(data.answer, str)
                    or not data.answer.strip()
                    or len(data.answer) > 5000
                ):
                    raise HTTPException(422, "Enter a SQL query.")
                value = data.answer.strip()
                # Only compare a normalized result from the browser. Never execute learner SQL here.
                correct = hashlib.sha256(data.proof.encode()).hexdigest() in q["key"]
            else:
                value, correct = evaluate(q, data.answer)
            answers = json.loads(row["answers"])
            key = str(number)
            old = answers.get(key, {})
            if not old.get("correct"):
                previously_completed = bool(row["completed"])
                answers[key] = {
                    "answer": value,
                    "correct": correct,
                    "first": old.get("first", correct),
                    "retries": old.get("retries", -1) + 1,
                }
                row["answers"] = json.dumps(answers)
                if self.offset and not row["completed"]:
                    row["method"] = (
                        "Practical challenge"
                        if unit["challenge"]
                        else ("Direct assessment" if data.direct else "Guided learning")
                    )
                    row["assessment_seconds"] += data.elapsed
                if (
                    not row["completed"]
                    and len(answers) == total
                    and sum(a["correct"] for a in answers.values()) * 5 >= total * 4
                ):
                    row["completed"] = now()
                    if self.offset:
                        row["draft"] = self.material.draft(db, uid, unit)
                db.execute(
                    "UPDATE pathway SET answers=?,completed=?,method=?,assessment_seconds=?,draft=? WHERE uid=? AND unit=?",
                    (
                        row["answers"],
                        row["completed"],
                        row["method"],
                        row["assessment_seconds"],
                        row["draft"],
                        uid,
                        topic + self.offset,
                    ),
                )
                attempt = db.execute(
                    "INSERT INTO network_attempts(uid,unit,question,answer,correct,at) VALUES(?,?,?,?,?,?)",
                    (
                        uid,
                        topic + self.offset,
                        number,
                        json.dumps(value),
                        correct,
                        now(),
                    ),
                ).lastrowid
                if not previously_completed:
                    record_lesson(
                        db,
                        attempt,
                        self.track,
                        topic,
                        unit["questions"],
                        answers,
                        len(json.loads(row["hints"])),
                    )
            return {**results(unit, row), "result": feedback(q, answers[key])}

    def hint(self, topic: int, number: int, user: Learner):
        uid = user["id"]
        with transaction() as db:
            unit, row = self.load(db, uid, topic, True)
            answers = json.loads(row["answers"])
            hints = json.loads(row["hints"])
            if number == -1:
                text = self.hints[topic][0]
            elif number == -2 and -1 in hints:
                text = self.hints[topic][1]
            elif str(number) in answers and not answers[str(number)]["correct"]:
                text = unit["questions"][number - 1]["hint"]
            else:
                raise HTTPException(422, "Try the exercise or answer first.")
            if number not in hints:
                db.execute(
                    "UPDATE pathway SET hints=? WHERE uid=? AND unit=?",
                    (json.dumps(hints + [number]), uid, topic + self.offset),
                )
            return {"hint": text}

    def ready(self, topic: int, user: Learner):
        with transaction() as db:
            self.load(db, user["id"], topic, True)
            db.execute(
                "UPDATE pathway SET ready=1 WHERE uid=? AND unit=?",
                (user["id"], topic + self.offset),
            )
        return {"ready": True}

    def study(self, topic: int, data: Time, user: Learner):
        with transaction() as db:
            self.load(db, user["id"], topic, True)
            db.execute(
                "UPDATE pathway SET seconds=seconds+?,assessment_seconds=assessment_seconds+CASE WHEN completed IS NULL THEN ? ELSE 0 END WHERE uid=? AND unit=?",
                (
                    data.seconds,
                    data.seconds if data.assessing else 0,
                    user["id"],
                    topic + self.offset,
                ),
            )
        return {"saved": True}

    def self_check(self, topic: int, number: int, data: Check, user: Learner):
        with transaction() as db:
            unit, row = self.load(db, user["id"], topic, True)
            if not 1 <= number <= len(unit["checklist"]):
                raise HTTPException(404, "Unknown check.")
            checks = set(json.loads(row["checks"]))
            if data.checked:
                checks.add(number)
            else:
                checks.discard(number)
            db.execute(
                "UPDATE pathway SET checks=? WHERE uid=? AND unit=?",
                (json.dumps(sorted(checks)), user["id"], topic + self.offset),
            )
        return {"checked": data.checked}

    def update_ticket(self, topic: int, data: Ticket, user: Learner):
        uid = user["id"]
        with transaction() as db:
            unit, _ = self.load(db, uid, topic, True)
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
                (uid, topic + self.offset, data.status, data.notes, now()),
            )
            audit(
                db,
                self.track + ".ticket",
                uid,
                detail=unit["ticket"] + " " + data.status,
            )
        return {"status": data.status}


network = Pathway("network", COURSE, HINTS, TOOLS, 0)
systems = Pathway("linux", linux.COURSE, linux.HINTS, linux.TOOLS, 1000)
sql_path = Pathway("sql", database.COURSE, database.HINTS, database.TOOLS, 2000)
home_path = Pathway("homelab", homelab.COURSE, homelab.HINTS, homelab.TOOLS, 3000)
pve_path = Pathway("proxmox", proxmox.COURSE, proxmox.HINTS, proxmox.TOOLS, 4000)
ai_path = Pathway("ai", ai.COURSE, ai.HINTS, ai.TOOLS, 5000)
progress = network.progress


@router.post("/api/linux/{topic}/terminal")
def playground(topic: int, data: Entry, user: Learner):
    with transaction() as db:
        unit = systems.load(db, user["id"], topic)[0] if topic else None
        return session(db, user["id"], topic, data, unit)


@router.post("/api/linux/schedule")
def cron(data: Schedule, user: Learner):
    return preview(data)


@router.get("/api/reference/{track}/{topic}")
def reference(track: str, topic: int, user: Learner):
    # Only the linked concepts and diagrams are public to signed-in learners.
    units = {"linux": linux.COURSE, "network": COURSE, "sql": database.COURSE}.get(
        track, {}
    )
    if topic not in units or not 1 <= topic <= 54:
        raise HTTPException(404, "No reference.")
    unit = units[topic]
    if track == "sql":
        return {k: unit[k] for k in ("title", "theory", "reference", "command")}
    return {k: unit[k] for k in ("title", "theory", "diagram", "edges", "reference")}


@router.get("/api/linux/library/commands")
def commands(user: Learner):
    with transaction() as db:
        return [
            {
                "id": t["id"],
                "title": t["title"],
                "command": t["command"],
                "description": t["interpretation"],
                "files": t["files"],
                "risk": t["risk"],
            }
            for state in systems.progress(db, user["id"])
            if state["unlocked"]
            for t in [linux.COURSE[state["id"]]]
        ]


@router.get("/api/linux/project/combined")
def combined(user: Learner):
    with transaction() as db:
        if not all(
            t["passed"]
            for path in (network, systems)
            for t in path.progress(db, user["id"])
        ):
            raise HTTPException(403, "Finish both pathways first.")
    return {
        "title": "Allsafe Infrastructure · Dual-site service recovery",
        "steps": [
            "Map two isolated Ubuntu nodes to Servers VLAN 30 through vmbr9. Keep the private VIP behind pfSense.",
            "Allow Trusted VLAN 20 to the VIP on TCP 443. Deny Guest VLAN 50. Limit PostgreSQL to the application identity.",
            "Run the Linux deployment and restore checks from PRJ-LNX-001. Verify the network probes from CHG-NET-001.",
            "Take one simulated backend offline. Remove the branch return route. Distinguish a backend failure from a missing return path.",
            "Restore the approved route and service. Verify Trusted HTTP 200, Guest block and a matching database checksum. Save the change record, RCA, diagram and rollback in KMS.",
        ],
    }
