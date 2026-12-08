"""Data shapes for everything the UI creates.

Pydantic checks every value when an object is built, so bad data is stopped
here instead of reaching the database or, later, an AI model.

Rule for adding a field: always give it a default. Records saved before the
field existed will then still load.
"""

from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

from team_orbit.core import catalog


def new_id() -> str:
    return uuid4().hex[:8]


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class Record(BaseModel):
    """Fields every saved object has."""

    id: str = Field(default_factory=new_id)
    created: str = Field(default_factory=now)


class Project(Record):
    name: str = Field(min_length=1)
    client: str = ""
    description: str = ""


class Agent(Record):
    project_id: str
    name: str = Field(min_length=1)
    model: str
    role: str = ""
    responsibilities: str = ""
    owns: list[str] = []  # project-file sections this agent may write
    tools: list[str] = []
    enabled: bool = True

    @field_validator("owns")
    @classmethod
    def known_sections(cls, v: list[str]) -> list[str]:
        unknown = set(v) - set(catalog.keys(catalog.SECTIONS))
        if unknown:
            raise ValueError(f"unknown sections: {sorted(unknown)}")
        return v


class Contributor(BaseModel):
    agent_id: str
    scope: str = ""  # e.g. "footings and seismic check"


TaskStatus = Literal["not_started", "working", "in_review", "waiting_approval", "done"]


class Task(Record):
    project_id: str
    title: str = Field(min_length=1)
    stage: str = catalog.STAGES[0]
    lead_id: str | None = None
    contributors: list[Contributor] = []
    pattern: str = "review_loop"
    reviewer_id: str | None = None
    inputs: list[str] = []
    output_section: str | None = None
    done_when: str = ""
    needs_approval: bool = False
    status: TaskStatus = "not_started"
    order: int = 0  # position within its stage

    @field_validator("pattern")
    @classmethod
    def known_pattern(cls, v: str) -> str:
        if v not in catalog.keys(catalog.PATTERNS):
            raise ValueError(f"unknown pattern: {v}")
        return v
