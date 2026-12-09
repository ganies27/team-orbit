"""Checks a task against the team rules from the architecture doc.

Returns plain-language warnings for the UI. Nothing here blocks saving:
you can save a half-filled task and finish it later. The orchestrator
(next feature) will refuse to *run* a task that still has warnings.
"""

from team_orbit.core import catalog
from team_orbit.core.models import Agent, Project, Task

NEEDS_REVIEWER = {"review_loop", "independent_check"}
NEEDS_CONTRIBUTORS = {"parallel_merge", "split_scope"}


def check_task(task: Task, agents: dict[str, Agent], project: Project) -> list[str]:
    warnings: list[str] = []
    lead = agents.get(task.lead_id) if task.lead_id else None
    reviewer = agents.get(task.reviewer_id) if task.reviewer_id else None

    if lead is None:
        warnings.append("Pick a Lead: every task needs one owner.")
    elif not lead.enabled:
        warnings.append(f"{lead.name} is switched off on the Team screen.")

    if task.stage not in project.stages:
        warnings.append(f"Stage '{task.stage}' isn't one of this project's stages.")

    if task.output_section is None:
        warnings.append("Pick the output section this task writes.")
    elif task.output_section not in project.section_keys():
        warnings.append(f"Section '{task.output_section}' no longer exists in this project.")
    elif lead and task.output_section not in lead.owns:
        section = project.section_label(task.output_section)
        warnings.append(
            f"{lead.name} doesn't own '{section}'. Add it to their sections on the Team screen."
        )

    if task.pattern in NEEDS_REVIEWER and reviewer is None:
        warnings.append("This pattern needs a Reviewer.")
    if reviewer and lead:
        if reviewer.id == lead.id:
            warnings.append("The Reviewer can't be the Lead.")
        elif catalog.provider(reviewer.model) == catalog.provider(lead.model):
            warnings.append(
                "Reviewer and Lead use the same model family; "
                "a different family catches more mistakes."
            )

    if task.pattern in NEEDS_CONTRIBUTORS and not task.contributors:
        warnings.append("This pattern needs at least one contributor.")
    if task.pattern == "split_scope":
        for c in task.contributors:
            if not c.scope.strip():
                name = agents[c.agent_id].name if c.agent_id in agents else "A contributor"
                warnings.append(f"Write down {name}'s scope, so nothing is done twice or missed.")

    return warnings


def check_agent(agent: Agent, project: Project) -> list[str]:
    """Problems with an agent's setup, e.g. it owns a section that was removed."""
    gone = [k for k in agent.owns if k not in project.section_keys()]
    if gone:
        return [f"Owns sections that no longer exist: {', '.join(gone)}."]
    return []
