"""Projects: create, open and delete projects; upload client documents."""

import streamlit as st

from team_orbit.core.models import Agent, Project, Task
from team_orbit.ui.components import get_store

DOC_TYPES = ["pdf", "docx", "xlsx", "csv", "txt", "md", "png", "jpg"]


def render() -> None:
    store = get_store()
    st.title("Projects")

    with st.expander("New project", expanded=not store.get_all(Project), icon=":material/add:"):
        with st.form("new_project", clear_on_submit=True, border=False):
            name = st.text_input("Project name", placeholder="e.g. L&T OPS Building")
            client = st.text_input("Client")
            description = st.text_area("Short description", height=80)
            if st.form_submit_button("Create project", type="primary"):
                if not name.strip():
                    st.error("Give the project a name.")
                else:
                    p = Project(name=name.strip(), client=client.strip(),
                                description=description.strip())
                    store.save(p)
                    st.session_state["project_id"] = p.id
                    st.rerun()

    projects = store.get_all(Project)
    if not projects:
        st.caption("No projects yet.")
        return

    current = st.session_state.get("project_id")
    for p in reversed(projects):  # newest first
        _project_card(p, is_open=(p.id == current))


def _project_card(p: Project, is_open: bool) -> None:
    store = get_store()
    with st.container(border=True):
        left, right = st.columns([4, 1], vertical_alignment="center")
        with left:
            st.markdown(f"### {p.name}" + ("  :violet-badge[Open]" if is_open else ""))
            details = [x for x in (p.client, p.description) if x]
            if details:
                st.caption(" · ".join(details))
            agents = len(store.get_all(Agent, p.id))
            tasks = len(store.get_all(Task, p.id))
            docs = len(store.list_documents(p.id))
            st.markdown(f"{agents} agents · {tasks} tasks · {docs} documents")
        with right:
            if not is_open and st.button("Open", key=f"open_{p.id}", width="stretch"):
                st.session_state["project_id"] = p.id
                st.rerun()
            with st.popover("Delete", width="stretch"):
                st.write(f"Delete **{p.name}** with its team, tasks and documents?")
                if st.button("Yes, delete", key=f"del_{p.id}", type="primary"):
                    store.delete(Project, p.id)
                    if is_open:
                        st.session_state.pop("project_id", None)
                    st.rerun()

        if is_open:
            _documents(p)


def _documents(p: Project) -> None:
    store = get_store()
    st.markdown("**Client documents**")
    files = st.file_uploader(
        "Upload client documents", type=DOC_TYPES, accept_multiple_files=True,
        key=f"upload_{p.id}", label_visibility="collapsed",
    )
    if files and st.button("Save documents", key=f"save_docs_{p.id}"):
        for f in files:
            store.save_document(p.id, f.name, f.getvalue())
        st.toast(f"Saved {len(files)} document(s)")
        st.rerun()
    for path in store.list_documents(p.id):
        st.markdown(f":material/description: {path.name}  ·  {path.stat().st_size / 1024:.0f} KB")
