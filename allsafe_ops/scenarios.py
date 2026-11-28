import json
from typing import Annotated, Literal
from pydantic import Field, StringConstraints
from .db import ROOT
from .security import Input

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9-]{1,59}$")]
Line = Annotated[str, StringConstraints(min_length=1, max_length=2000)]
Lines = Annotated[list[Line], Field(max_length=60)]


class Resources(Input):
    cpus: int = Field(ge=1, le=4)
    memory_mb: int = Field(ge=64, le=4096)
    disk_mb: int = Field(ge=16, le=65536)


class Environment(Input):
    hostname: str = Field(pattern=r"^allsafe-[a-z0-9-]{1,48}$")
    service: Line


class Provenance(Input):
    source: Line
    license: Line
    version: Line


class Scenario(Input):
    id: Slug
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    title: str = Field(min_length=1, max_length=160)
    description: Line
    mode: Literal[
        "Guided practice",
        "Service request",
        "Incident troubleshooting",
        "Change request",
        "Practical assessment",
        "Free practice",
    ]
    difficulty: Literal["Beginner", "Intermediate"]
    competencies: Lines
    prerequisites: list[Slug] = Field(max_length=32)
    distributions: Lines
    providers: list[Literal["docker", "virtualbox"]] = Field(min_length=1, max_length=2)
    resources: Resources
    environment: Environment
    initial_state: Line
    preconditions: Line
    symptoms: Lines
    objectives: Lines
    instructions: Lines
    expected_evidence: Lines
    scoring: Line
    estimated_minutes: int = Field(ge=1, le=480)
    provenance: Provenance
    handler: Slug
    reset: Line


def _read(name):
    return json.loads((ROOT / "catalog" / name).read_text(encoding="utf-8"))


def originals():
    return {
        s.id: s.model_dump()
        for item in _read("scenarios.json")
        if (s := Scenario.model_validate(item))
    }


def handlers():
    return _read("handlers.json")


def catalog(db):
    items = originals()
    for row in db.execute("SELECT manifest FROM imports WHERE enabled=1"):
        item = Scenario.model_validate_json(row[0]).model_dump()
        items[item["id"]] = item
    return items


def reviewable(spec):
    base = originals().get(spec["handler"])
    if not base or spec["id"] in originals() or spec["handler"] not in handlers():
        raise ValueError("Select a reviewed handler and a unique import ID.")
    for k in (
        "mode",
        "competencies",
        "providers",
        "prerequisites",
        "resources",
        "distributions",
        "environment",
    ):
        if spec[k] != base[k]:
            raise ValueError(f"Imported {k} must match the reviewed handler.")
