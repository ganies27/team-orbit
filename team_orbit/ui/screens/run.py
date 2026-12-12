"""Run: the live board. For now it shows readiness; running arrives with the orchestrator."""

import streamlit as st

from team_orbit.core.models import Agent, Task
from team_orbit.core.rules import check_task
from team_orbit.ui.components import get_store, model_badge, require_project

LANES = ["Waiting", "Working", "Fixing", "Done"]


def render() -> None:
    project = require_project()
    store = get_store()
    agents = {a.id: a for a in store.get_all(Agent, project.id)}
    tasks = store.get_all(Task, project.id)

    head, btn = st.columns([4, 1], vertical_alignment="bottom")
    head.title("Run")
    btn.button("Start run", icon=":material/play_arrow:", type="primary", disabled=True,
               width="stretch", help="Arrives with the model gateway and orchestrator.")

    m = st.columns(3)
    m[0].metric("Round", "0 / 3")
    m[1].metric("Open issues", 0)
    m[2].metric("Cost so far", "$0.00")

    st.subheader("Agents")
    lanes = st.columns(len(LANES))
    for lane, col in zip(LANES, lanes, strict=True):
        col.markdown(f"**{lane}**")
    with lanes[0]:  # before a run, every active agent is waiting
        for a in agents.values():
            if a.enabled:
                with st.container(border=True):
                    st.markdown(f"**{a.name}**  \n{model_badge(a.model)}")

    st.subheader("Ready to run?")
    if not tasks:
        st.caption("No tasks yet.")
    for t in tasks:
        problems = check_task(t, agents, project)
        if problems:
            st.markdown(f":orange[:material/error:] **{t.title}** — {len(problems)} thing(s) "
                        "to fix on the Tasks screen")
        else:
            st.markdown(f":green[:material/check_circle:] **{t.title}** — ready")
