"""Shared server-side placement contract."""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Probe:
    output: str
    checks: dict[str, bool]
    safe: bool
    measurement: str


@dataclass(frozen=True)
class Case:
    asset: str
    brief: str
    evidence: str
    syntax: str
    diagnosis: str
    verification: str
    rollback: str
    hints: tuple[str, str]
    finding: str
    fallback: str
    reference: str
    explanation: str
    run: Callable[[str], Probe]

    def public(self):
        return {
            key: getattr(self, key)
            for key in (
                "asset",
                "brief",
                "evidence",
                "syntax",
                "diagnosis",
                "verification",
                "rollback",
            )
        }


@dataclass(frozen=True)
class Module:
    title: str
    skill: str
    lessons: tuple[str, ...]
    minutes: int
    difficulty: str
    prerequisite: str
    objective: str
    use: str
    mechanism: str
    flow: str
    example: str
    interpretation: str
    guided: str
    mistake: str
    reference: str
    deliverable: str
