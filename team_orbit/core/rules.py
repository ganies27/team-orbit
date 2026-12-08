"""Checks a task against the team rules from the architecture doc.

Returns plain-language warnings for the UI. Nothing here blocks saving:
you can save a half-filled task and finish it later. The orchestrator
(next feature) will refuse to *run* a task that still has warnings.
"""

from team_orbit.core import catalog
from team_orbit.core.models import Agent, Task

NEEDS_REVIEWER = {"review_loop", "independent_check"}
NEEDS_CONTRIBUTORS = {"parallel_merge", "split_scope"}


def check_task(task: Task, agents: dict[str, Agent]) -> list[str]:
    warnings: list[str] = []
    lead = agents.get(task.lead_id) if task.lead_id else None
    reviewer = agents.get(task.reviewer_id) if task.reviewer_id else None

    if lead is None:
        warnings.append("Pick a Lead: every task needs one owner.")
    elif not lead.enabled:
        warnings.append(f"{lead.name} is switched off on the Team screen.")

    if task.output_section is None:
        warnings.append("Pick the output section this task writes.")
    elif lead and task.output_section not in lead.owns:
        section = catalog.label(catalog.SECTIONS, task.output_section)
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
