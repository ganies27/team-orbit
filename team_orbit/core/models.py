"""Data shapes for everything the UI creates.

Pydantic checks every value when an object is built, so bad data is stopped
here instead of reaching the database or, later, an AI model.

Rule for adding a field: always give it a default. Records saved before the
field existed will then still load.
"""

import re
from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

from team_orbit.core import catalog


def new_id() -> str:
    return uuid4().hex[:8]


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def slugify(text: str) -> str:
    """'Structural basis' -> 'structural_basis' (a safe key for the database)."""
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "section"


class Record(BaseModel):
    """Fields every saved object has."""

    id: str = Field(default_factory=new_id)
    created: str = Field(default_factory=now)


class Section(BaseModel):
    """One part of the shared project file, e.g. 'brief' or 'draft'."""

    key: str  # stored; never changes once agents own it
    label: str  # shown; safe to rename
    help: str = ""


# Every project has these: the review loop writes issues, approvals write decisions.
SYSTEM_SECTIONS = [
    Section(key="issues", label="Issues", help="Review comments and their status."),
    Section(key="decisions", label="Decisions", help="Your approvals and the run's records."),
]
DEFAULT_SECTIONS = [
    Section(key="brief", label="Brief", help="What the team is asked to do."),
    Section(key="output", label="Output", help="The main result."),
]
DEFAULT_STAGES = ["Plan", "Do", "Review"]


class Project(Record):
    name: str = Field(min_length=1)
    client: str = ""  # who the work is for: a client, an audience, yourself
    description: str = ""
    template: str = "blank"
    sections: list[Section] = Field(default_factory=lambda: list(DEFAULT_SECTIONS))
    stages: list[str] = Field(default_factory=lambda: list(DEFAULT_STAGES))
    plugins: list[str] = []  # tool packs switched on, e.g. "aec"

    @field_validator("sections")
    @classmethod
    def unique_keys(cls, v: list[Section]) -> list[Section]:
        keys = [s.key for s in v]
        if len(keys) != len(set(keys)):
            raise ValueError("two sections have the same key")
        return v

    def all_sections(self) -> list[Section]:
        own = {s.key for s in self.sections}
        return self.sections + [s for s in SYSTEM_SECTIONS if s.key not in own]

    def section_keys(self) -> list[str]:
        return [s.key for s in self.all_sections()]

    def section_label(self, key: str | None) -> str:
        if key is None:
            return "—"
        return next((s.label for s in self.all_sections() if s.key == key), key)

    def tools(self) -> list[catalog.Option]:
        """Tools available in this project: core tools + those of its plugins."""
        return [t for t in catalog.TOOLS if t.group in ("core", *self.plugins)]


class Agent(Record):
    project_id: str
    name: str = Field(min_length=1)
    model: str
    role: str = ""
    responsibilities: str = ""
    owns: list[str] = []  # keys of the project-file sections this agent may write
    tools: list[str] = []
    enabled: bool = True


class Contributor(BaseModel):
    agent_id: str
    scope: str = ""  # e.g. "second, independent read"


TaskStatus = Literal["not_started", "working", "in_review", "waiting_approval", "done"]


class Task(Record):
    project_id: str
    title: str = Field(min_length=1)
    stage: str = ""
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
