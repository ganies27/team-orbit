"""Team: one card per agent, like a team roster."""

import streamlit as st

from team_orbit.core import catalog, templates
from team_orbit.core.models import Agent
from team_orbit.ui.components import get_store, model_badge, require_project, section_list

CARDS_PER_ROW = 3


def render() -> None:
    project = require_project()
    store = get_store()
    agents = store.get_all(Agent, project.id)

    head, add, starter = st.columns([3, 1, 1], vertical_alignment="bottom")
    head.title("Team")
    if add.button("Add agent", icon=":material/person_add:", type="primary", width="stretch"):
        agent_dialog(Agent(project_id=project.id, name="New agent", model=catalog.MODELS[0].key),
                     is_new=True)
    if not agents and starter.button("Add starter team", width="stretch",
                                     help="Two document readers and a reviewer, with the "
                                          "'Extract the brief' task."):
        new_agents, new_tasks = templates.phase1_brief_team(project.id)
        for obj in new_agents + new_tasks:
            store.save(obj)
        st.rerun()

    if not agents:
        st.caption("No agents yet. Add one, or start from the Phase 1 starter team.")
        return

    for row_start in range(0, len(agents), CARDS_PER_ROW):
        cols = st.columns(CARDS_PER_ROW)
        for col, agent in zip(cols, agents[row_start:row_start + CARDS_PER_ROW], strict=False):
            with col:
                _agent_card(agent)


def _agent_card(agent: Agent) -> None:
    store = get_store()
    with st.container(border=True):
        top, toggle = st.columns([3, 1])
        top.markdown(f"#### {agent.name}" if agent.enabled else f"#### ~~{agent.name}~~")
        enabled = toggle.toggle("On", value=agent.enabled, key=f"on_{agent.id}",
                                label_visibility="collapsed")
        if enabled != agent.enabled:
            agent.enabled = enabled
            store.save(agent)
            st.rerun()

        st.markdown(model_badge(agent.model))
        st.markdown(f"**{agent.role}**" if agent.role else ":gray[No role yet]")
        if agent.responsibilities:
            st.caption(agent.responsibilities)
        st.markdown(f":material/edit_document: Owns: {section_list(agent.owns)}")
        tools = ", ".join(catalog.label(catalog.TOOLS, t) for t in agent.tools) or "—"
        st.markdown(f":material/build: Tools: {tools}")

        b1, b2, b3 = st.columns(3)
        if b1.button(":material/edit:", key=f"edit_{agent.id}", help="Edit", width="stretch"):
            agent_dialog(agent)
        if b2.button(":material/content_copy:", key=f"dup_{agent.id}", help="Duplicate",
                     width="stretch"):
            data = agent.model_dump(exclude={"id", "created"})  # fresh id and date
            data["name"] += " (copy)"
            store.save(Agent(**data))
            st.rerun()
        with b3.popover(":material/delete:", help="Remove", width="stretch"):
            st.write(f"Remove **{agent.name}** from the team?")
            if st.button("Yes, remove", key=f"rm_{agent.id}", type="primary"):
                store.delete(Agent, agent.id)
                st.rerun()


@st.dialog("Agent", width="large")
def agent_dialog(agent: Agent, is_new: bool = False) -> None:
    k = f"agent_{agent.id}_"  # unique widget keys per agent
    model_keys = catalog.keys(catalog.MODELS)
    if agent.model not in model_keys:  # a custom model typed earlier stays selectable
        model_keys.append(agent.model)

    name = st.text_input("Name", agent.name, key=k + "name")
    model = st.selectbox("Model", model_keys, index=model_keys.index(agent.model),
                         format_func=lambda m: catalog.label(catalog.MODELS, m),
                         accept_new_options=True, key=k + "model",
                         help="Pick from the list or type any LiteLLM model name.")
    role = st.text_input("Role", agent.role, key=k + "role",
                         placeholder="e.g. Structural Lead")
    resp = st.text_area("Responsibilities (plain words)", agent.responsibilities,
                        key=k + "resp", height=100)
    owns = st.multiselect("Sections it owns (may write)", catalog.keys(catalog.SECTIONS),
                          default=agent.owns,
                          format_func=lambda s: catalog.label(catalog.SECTIONS, s),
                          key=k + "owns")
    tools = st.multiselect("Tools it may use", catalog.keys(catalog.TOOLS), default=agent.tools,
                           format_func=lambda t: catalog.label(catalog.TOOLS, t),
                           key=k + "tools")

    if st.button("Add to team" if is_new else "Save", type="primary"):
        if not name.strip():
            st.error("Give the agent a name.")
            return
        updated = agent.model_copy(update={
            "name": name.strip(), "model": model, "role": role.strip(),
            "responsibilities": resp.strip(), "owns": owns, "tools": tools,
        })
        get_store().save(Agent.model_validate(updated.model_dump()))
        st.rerun()
