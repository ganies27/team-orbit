import pytest
from pydantic import ValidationError

from team_orbit.core import templates
from team_orbit.core.models import Agent, Project, Task
from team_orbit.core.rules import check_agent, check_task
from team_orbit.core.store import Store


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
    agents, tasks = templates.aec_brief_team(p.id)
    for obj in agents + tasks:
        store.save(obj)
    store.save_document(p.id, "brief.pdf", b"%PDF")

    store.delete(Project, p.id)

    assert store.get_all(Agent, project_id=p.id) == []
    assert store.get_all(Task, project_id=p.id) == []
    assert store.list_documents(p.id) == []


def test_duplicate_section_keys_are_rejected():
    with pytest.raises(ValidationError):
        Project(name="X", sections=[{"key": "a", "label": "A"}, {"key": "a", "label": "B"}])


@pytest.mark.parametrize("template", templates.TEMPLATES, ids=lambda t: t.key)
def test_every_template_team_passes_all_rules(template):
    project = templates.apply(template, Project(name="T"))
    if template.team is None:
        return
    agents, tasks = template.team(project.id)
    by_id = {a.id: a for a in agents}
    for agent in agents:
        assert check_agent(agent, project) == []
    for task in tasks:
        assert check_task(task, by_id, project) == [], task.title


def test_issues_and_decisions_are_in_every_project():
    keys = Project(name="X", sections=[]).section_keys()
    assert "issues" in keys and "decisions" in keys


def test_removed_section_is_flagged():
    project = Project(name="X")
    agent = Agent(project_id=project.id, name="A", model="gpt-5", owns=["gone"])
    assert check_agent(agent, project)


def test_rules_catch_reviewer_problems():
    project = Project(name="P")
    lead = Agent(project_id="p", name="Lead", model="gpt-5", owns=["brief"])
    twin = Agent(project_id="p", name="Twin", model="gpt-5")
    task = Task(project_id="p", title="T", stage="Plan", lead_id=lead.id,
                reviewer_id=lead.id, output_section="brief")
    agents = {lead.id: lead, twin.id: twin}

    assert any("can't be the Lead" in w for w in check_task(task, agents, project))
    task.reviewer_id = twin.id
    assert any("same model family" in w for w in check_task(task, agents, project))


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


def test_projects_saved_before_templates_still_load(store):
    # A project row from before sections/stages existed gets the defaults.
    with store._connect() as db:
        db.execute("INSERT INTO projects VALUES (?, ?, ?)",
                   ("p0", None, '{"id": "p0", "created": "2026-12-08T10:00:00", "name": "Old"}'))
    p = store.get(Project, "p0")
    assert p.template == "blank" and p.stages == ["Plan", "Do", "Review"]
