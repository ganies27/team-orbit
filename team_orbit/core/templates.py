"""Templates: a ready-made starting point for a new project.

A template gives a project its sections, stages and plugins, and can add a
starter team with tasks already assigned. Team Orbit itself knows nothing
about any field of work: everything field-specific lives in a template.

To add a template: write a team function (or none) and add one Template line
to TEMPLATES.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

from team_orbit.core.models import (
    DEFAULT_SECTIONS,
    DEFAULT_STAGES,
    Agent,
    Contributor,
    Project,
    Section,
    Task,
)

Team = tuple[list[Agent], list[Task]]


@dataclass(frozen=True)
class Template:
    key: str
    label: str
    description: str
    sections: list[Section]
    stages: list[str]
    plugins: list[str] = field(default_factory=list)
    team: Callable[[str], Team] | None = None  # builds agents + tasks for a project id


def apply(template: Template, project: Project) -> Project:
    """Give a project the template's structure (sections, stages, plugins)."""
    return project.model_copy(update={
        "template": template.key,
        "sections": [s.model_copy() for s in template.sections],
        "stages": list(template.stages),
        "plugins": list(template.plugins),
    })


def _agent(pid: str, name: str, model: str, role: str, resp: str, owns: list[str]) -> Agent:
    return Agent(project_id=pid, name=name, model=model, role=role, responsibilities=resp,
                 owns=owns, tools=["file_reader"])


def _reviewer(pid: str) -> Agent:
    return _agent(pid, "Reviewer", "gpt-5", "Checks every stage before it is accepted",
                  "Raise issues with ID, location, severity (Critical / Major / Minor), "
                  "description and suggested fix. Re-check only changed items.", ["issues"])


# ---------- Research report ----------

def research_team(pid: str) -> Team:
    a = _agent(pid, "Researcher A", "gemini/gemini-2.5-pro", "Finds the facts",
               "Answer the question from the uploaded files. Give a source for every fact. "
               "Merge Researcher B's findings and list where you disagree.", ["findings"])
    b = _agent(pid, "Researcher B", "anthropic/claude-sonnet-5-5", "Second, independent researcher",
               "Research the same question on your own, so nothing A misses is lost.", ["findings"])
    w = _agent(pid, "Writer", "anthropic/claude-opus-5-5", "Turns findings into the report",
               "Write a clear report from the findings only. No new facts.", ["report"])
    r = _reviewer(pid)
    research = Task(project_id=pid, title="Research the question", stage="Research",
                    lead_id=a.id,
                    contributors=[Contributor(agent_id=b.id, scope="Full independent pass")],
                    pattern="parallel_merge", reviewer_id=r.id, inputs=["question"],
                    output_section="findings",
                    done_when="Every fact has a source; disagreements are listed.")
    write = Task(project_id=pid, title="Write the report", stage="Write", lead_id=w.id,
                 pattern="review_loop", reviewer_id=r.id, inputs=["findings"],
                 output_section="report", needs_approval=True,
                 done_when="Report covers every finding; no open Critical or Major issues.")
    return [a, b, w, r], [research, write]


# ---------- Writing ----------

def writing_team(pid: str) -> Team:
    w = _agent(pid, "Writer", "anthropic/claude-opus-5-5", "Writes the piece",
               "Follow the brief: audience, tone, length. Outline first, then draft.",
               ["outline", "draft"])
    e = _agent(pid, "Editor", "gpt-5", "Reviews structure, clarity and facts",
               "Raise issues with location, severity and a suggested fix.", ["issues"])
    outline = Task(project_id=pid, title="Outline the piece", stage="Outline", lead_id=w.id,
                   pattern="review_loop", reviewer_id=e.id, inputs=["brief"],
                   output_section="outline", done_when="Every point in the brief has a place.")
    draft = Task(project_id=pid, title="Write the draft", stage="Draft", lead_id=w.id,
                 pattern="review_loop", reviewer_id=e.id, inputs=["brief", "outline"],
                 output_section="draft", needs_approval=True,
                 done_when="Follows the outline; no open Critical or Major issues.")
    return [w, e], [outline, draft]


# ---------- AEC: client documents to a reviewed brief ----------

def aec_brief_team(pid: str) -> Team:
    lead = _agent(pid, "Brief Lead", "anthropic/claude-opus-5-5",
                  "Team lead: assembles the project brief",
                  "Give each reader their discipline, merge their findings into one brief, "
                  "and list every conflict between disciplines instead of choosing silently.",
                  ["brief"])
    st = _agent(pid, "Structural Reader", "gemini/gemini-2.5-pro",
                "Reads the structural documents",
                "Extract loads, grid, materials and member information. Quote the page "
                "for every item.", ["brief"])
    ar = _agent(pid, "Architectural Reader", "anthropic/claude-sonnet-5-5",
                "Reads the architectural drawings",
                "Extract areas, levels, room data and finishes. Quote the sheet for every item.",
                ["brief"])
    mep = _agent(pid, "MEP Reader", "gemini/gemini-2.5-pro", "Reads the MEP drawings",
                 "Extract services, equipment and routing requirements. Quote the sheet for "
                 "every item.", ["brief"])
    r = _reviewer(pid)
    task = Task(project_id=pid, title="Extract the project brief", stage="Brief", lead_id=lead.id,
                contributors=[Contributor(agent_id=st.id, scope="Structural documents"),
                              Contributor(agent_id=ar.id, scope="Architectural drawings"),
                              Contributor(agent_id=mep.id, scope="MEP drawings")],
                pattern="split_scope", reviewer_id=r.id, inputs=["uploaded files"],
                output_section="brief", needs_approval=True,
                done_when="Every requirement has a sheet or page reference; conflicts between "
                          "disciplines are listed; no open Critical or Major issues.")
    return [lead, st, ar, mep, r], [task]


TEMPLATES = [
    Template("blank", "Blank project", "Empty team; you define everything.",
             list(DEFAULT_SECTIONS), list(DEFAULT_STAGES)),
    Template("research", "Research report",
             "Two researchers work in parallel, a writer turns findings into a report, "
             "a reviewer checks both.",
             [Section(key="question", label="Question", help="What we want to find out."),
              Section(key="findings", label="Findings", help="Facts found, each with a source."),
              Section(key="report", label="Report", help="The finished report.")],
             ["Research", "Write"], team=research_team),
    Template("writing", "Writing", "A writer outlines and drafts; an editor reviews each step.",
             [Section(key="brief", label="Brief", help="Audience, tone, length, key points."),
              Section(key="outline", label="Outline"),
              Section(key="draft", label="Draft")],
             ["Outline", "Draft"], team=writing_team),
    Template("aec_brief", "AEC: client documents to brief",
             "Structural, architectural and MEP readers each read their discipline; a lead "
             "merges them into one brief and a reviewer checks it. Switches on the AEC plugin.",
             [Section(key="brief", label="Brief", help="What the client wants."),
              Section(key="structural_basis", label="Structural basis",
                      help="Loads, materials, exposure, seismic zone."),
              Section(key="structural_design", label="Structural design",
                      help="Member sizes and reinforcement."),
              Section(key="arch_mep_design", label="Arch / MEP design")],
             ["Brief", "Structural", "Arch / MEP"], plugins=["aec"],
             team=aec_brief_team),
]


def get(key: str) -> Template:
    return next((t for t in TEMPLATES if t.key == key), TEMPLATES[0])
