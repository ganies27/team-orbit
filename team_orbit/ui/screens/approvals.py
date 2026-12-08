"""Approvals and history. Shows where the run will stop for you."""

import streamlit as st

from team_orbit.core.models import Task
from team_orbit.ui.components import get_store, require_project


def render() -> None:
    project = require_project()
    tasks = get_store().get_all(Task, project.id)

    st.title("Approvals")
    st.caption("The run pauses here for your decision: Approve, or Send back with a comment. "
               "Every decision is kept in the project history.")

    gates = [t for t in tasks if t.needs_approval]
    st.subheader("Approval points")
    if not gates:
        st.caption("No task asks for your approval yet. Tick 'Needs my approval' on a task.")
    for t in gates:
        with st.container(border=True):
            left, right = st.columns([4, 2], vertical_alignment="center")
            left.markdown(f"**{t.title}**  \n:gray[{t.stage} · waiting for the run to reach it]")
            b1, b2 = right.columns(2)
            b1.button("Approve", key=f"ok_{t.id}", disabled=True, width="stretch")
            b2.button("Send back", key=f"back_{t.id}", disabled=True, width="stretch")

    st.subheader("History")
    st.caption("Versions and decisions will appear here once runs start.")
