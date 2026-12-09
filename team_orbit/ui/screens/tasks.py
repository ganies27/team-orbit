"""Tasks: the main screen. Assign each task like assigning work to people."""

import streamlit as st

from team_orbit.core import catalog
from team_orbit.core.models import Agent, Contributor, Project, Task
from team_orbit.core.rules import check_task
from team_orbit.ui.components import agent_name, get_store, require_project

EXTRA_INPUTS = ["uploaded files"]
STATUS_BADGE = {
    "not_started": ":gray-badge[Not started]",
    "working": ":blue-badge[Working]",
    "in_review": ":orange-badge[In review]",
    "waiting_approval": ":violet-badge[Waiting for you]",
    "done": ":green-badge[Done]",
}


def render() -> None:
    project = require_project()
    store = get_store()
    agents = {a.id: a for a in store.get_all(Agent, project.id)}
    tasks = store.get_all(Task, project.id)

    head, add = st.columns([4, 1], vertical_alignment="bottom")
    head.title("Tasks")
    if add.button("New task", icon=":material/add_task:", type="primary", width="stretch"):
        if not agents:
            st.warning("Add agents on the Team screen first.")
        else:
            task_dialog(Task(project_id=project.id, title="New task", stage=project.stages[0]),
                        agents, project, is_new=True)

    if not tasks:
        st.caption("No tasks yet.")
        return

    # the project's stages in order, then any stage a task still uses after a rename
    for stage in project.stages + sorted({t.stage for t in tasks} - set(project.stages)):
        in_stage = sorted((t for t in tasks if t.stage == stage), key=lambda t: t.order)
        if in_stage:
            st.subheader(stage)
            for task in in_stage:
                _task_row(task, agents, project)


def _task_row(task: Task, agents: dict[str, Agent], project: Project) -> None:
    warnings = check_task(task, agents, project)
    with st.container(border=True):
        c = st.columns([3, 2, 2, 2, 2, 1.3], vertical_alignment="center")
        c[0].markdown(f"**{task.title}**  \n{STATUS_BADGE[task.status]}"
                      + ("  :violet-badge[:material/verified_user: Approval]"
                         if task.needs_approval else ""))
        lead = agent_name(agents, task.lead_id)
        helpers = len(task.contributors)
        c[1].markdown(f":gray[Lead]  \n{lead}" + (f" +{helpers}" if helpers else ""))
        c[2].markdown(f":gray[Pattern]  \n{catalog.label(catalog.PATTERNS, task.pattern)}")
        c[3].markdown(f":gray[Reviewer]  \n{agent_name(agents, task.reviewer_id)}")
        c[4].markdown(f":gray[Writes]  \n`{project.section_label(task.output_section)}`")
        with c[5]:
            if st.button("Edit", key=f"edit_{task.id}", width="stretch"):
                task_dialog(task, agents, project)
            with st.popover("Delete", width="stretch"):
                if st.button("Yes, delete", key=f"del_{task.id}", type="primary"):
                    get_store().delete(Task, task.id)
                    st.rerun()
        if warnings:
            st.warning("  \n".join(warnings), icon=":material/error:")


@st.dialog("Task", width="large")
def task_dialog(task: Task, agents: dict[str, Agent], project: Project,
                is_new: bool = False) -> None:
    k = f"task_{task.id}_"
    ids = list(agents)
    name = lambda i: agents[i].name  # noqa: E731
    sections = project.section_keys()
    section_label = project.section_label

    title = st.text_input("Task", task.title, key=k + "title")
    a, b = st.columns(2)
    stages = project.stages
    stage = a.selectbox("Stage", stages,
                        index=stages.index(task.stage) if task.stage in stages else 0,
                        key=k + "stage")
    pattern = b.selectbox("Pattern", catalog.keys(catalog.PATTERNS),
                          index=catalog.keys(catalog.PATTERNS).index(task.pattern),
                          format_func=lambda p: catalog.label(catalog.PATTERNS, p),
                          key=k + "pattern")
    st.caption(next(p.help for p in catalog.PATTERNS if p.key == pattern))

    a, b = st.columns(2)
    lead_id = a.selectbox("Lead (owner)", ids, format_func=name, key=k + "lead",
                          index=ids.index(task.lead_id) if task.lead_id in ids else None,
                          placeholder="Who owns this task?")
    reviewer_id = b.selectbox("Reviewer", ids, format_func=name, key=k + "reviewer",
                              index=ids.index(task.reviewer_id)
                              if task.reviewer_id in ids else None,
                              placeholder="No reviewer")

    scopes = {c.agent_id: c.scope for c in task.contributors}
    helper_ids = st.multiselect("Contributors", [i for i in ids if i != lead_id],
                                default=[i for i in scopes if i in ids and i != lead_id],
                                format_func=name, key=k + "helpers")
    contributors = [
        Contributor(agent_id=i, scope=st.text_input(
            f"{name(i)}'s scope", scopes.get(i, ""), key=k + f"scope_{i}",
            placeholder="e.g. footings and seismic check"))
        for i in helper_ids
    ]

    a, b = st.columns(2)
    input_options = EXTRA_INPUTS + sections
    inputs = a.multiselect("Inputs", input_options,
                           default=[i for i in task.inputs if i in input_options],
                           format_func=lambda s: s if s in EXTRA_INPUTS else section_label(s),
                           key=k + "inputs")
    output = b.selectbox("Output section", sections, format_func=section_label,
                         index=sections.index(task.output_section)
                         if task.output_section in sections else None,
                         placeholder="Which section does it write?", key=k + "output")
    done_when = st.text_area("Done when", task.done_when, height=80, key=k + "done",
                             placeholder="e.g. every fact has a source; no open "
                                         "Critical/Major issues")
    approval = st.checkbox("Needs my approval", task.needs_approval, key=k + "approval")

    draft = task.model_copy(update={
        "title": title.strip(), "stage": stage, "pattern": pattern, "lead_id": lead_id,
        "reviewer_id": reviewer_id, "contributors": contributors, "inputs": inputs,
        "output_section": output, "done_when": done_when.strip(), "needs_approval": approval,
    })
    for w in check_task(draft, agents, project):  # live feedback while filling in
        st.caption(f":orange[:material/error: {w}]")

    if st.button("Create task" if is_new else "Save", type="primary"):
        if not draft.title:
            st.error("Give the task a name.")
            return
        get_store().save(Task.model_validate(draft.model_dump()))
        st.rerun()
