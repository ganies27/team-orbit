"""Ready-made teams and task lists.

Phase 1 needs one: two document readers and a reviewer turning client
documents into a reviewed brief. Phase 3 will let you save your own.
"""

from team_orbit.core.models import Agent, Contributor, Task


def phase1_brief_team(project_id: str) -> tuple[list[Agent], list[Task]]:
    reader_a = Agent(
        project_id=project_id,
        name="Doc Reader A",
        model="gemini/gemini-2.5-pro",
        role="Reads client documents and extracts the brief",
        responsibilities="Extract requirements, site data, areas and constraints. "
        "Quote the page for every item. Merge Reader B's findings and list differences.",
        owns=["brief"],
        tools=["file_reader"],
    )
    reader_b = Agent(
        project_id=project_id,
        name="Doc Reader B",
        model="anthropic/claude-sonnet-5-5",
        role="Second, independent reader of the client documents",
        responsibilities="Read the same documents on your own and extract the brief, "
        "so anything Reader A misses is caught.",
        owns=["brief"],
        tools=["file_reader"],
    )
    reviewer = Agent(
        project_id=project_id,
        name="Reviewer",
        model="gpt-5",
        role="Checks every stage before it is accepted",
        responsibilities="Raise issues with ID, location, severity (Critical / Major / Minor), "
        "description and suggested fix. Re-check only changed items.",
        owns=["issues"],
        tools=["file_reader"],
    )
    task = Task(
        project_id=project_id,
        title="Extract the project brief",
        stage="Brief",
        lead_id=reader_a.id,
        contributors=[Contributor(agent_id=reader_b.id, scope="Full independent read")],
        pattern="parallel_merge",
        reviewer_id=reviewer.id,
        inputs=["client documents"],
        output_section="brief",
        done_when="Every requirement has a page reference; differences between readers "
        "are listed; no open Critical or Major issues.",
        needs_approval=True,
    )
    return [reader_a, reader_b, reviewer], [task]
