import pytest
from pydantic import ValidationError

from team_orbit.core.models import Agent, Project, Task
from team_orbit.core.rules import check_task
from team_orbit.core.store import Store
from team_orbit.core.templates import phase1_brief_team


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "test.db")


def test_save_and_load_roundtrip(store):
    p = Project(name="L&T OPS Building")
    store.save(p)
    a = Agent(project_id=p.id, name="Reviewer", model="gpt-5", owns=["issues"])
    store.save(a)

    assert store.get(Project, p.id) == p
    assert store.get_all(Agent, project_id=p.id) == [a]


def test_deleting_project_removes_its_team_tasks_and_files(store):
    p = Project(name="Demo")
    store.save(p)
    agents, tasks = phase1_brief_team(p.id)
    for obj in agents + tasks:
        store.save(obj)
    store.save_document(p.id, "brief.pdf", b"%PDF")

    store.delete(Project, p.id)

    assert store.get_all(Agent, project_id=p.id) == []
    assert store.get_all(Task, project_id=p.id) == []
    assert store.list_documents(p.id) == []


def test_unknown_section_is_rejected():
    with pytest.raises(ValidationError):
        Agent(project_id="x", name="A", model="gpt-5", owns=["not_a_section"])


def test_starter_team_passes_all_rules():
    agents, tasks = phase1_brief_team("p1")
    by_id = {a.id: a for a in agents}
    assert check_task(tasks[0], by_id) == []


def test_rules_catch_reviewer_problems():
    lead = Agent(project_id="p", name="Lead", model="gpt-5", owns=["brief"])
    twin = Agent(project_id="p", name="Twin", model="gpt-5")
    task = Task(project_id="p", title="T", lead_id=lead.id, reviewer_id=lead.id,
                output_section="brief")
    agents = {lead.id: lead, twin.id: twin}

    assert any("can't be the Lead" in w for w in check_task(task, agents))
    task.reviewer_id = twin.id
    assert any("same model family" in w for w in check_task(task, agents))


def test_old_records_load_when_fields_are_added(store):
    # A row saved before 'order' and 'status' existed must still load.
    with store._connect() as db:
        db.execute(
            "INSERT INTO tasks VALUES (?, ?, ?)",
            ("t1", "p1", '{"id": "t1", "created": "2026-12-08T10:00:00", '
                         '"project_id": "p1", "title": "Old task"}'),
        )
    task = store.get(Task, "t1")
    assert task.status == "not_started" and task.order == 0
