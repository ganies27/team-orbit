"""Projects: create, open and delete projects; upload client documents."""

import streamlit as st

from team_orbit.core import catalog, templates
from team_orbit.core.models import Agent, Project, Section, Task, slugify
from team_orbit.ui.components import get_store

DOC_TYPES = ["pdf", "docx", "xlsx", "csv", "txt", "md", "png", "jpg"]


def render() -> None:
    store = get_store()
    st.title("Projects")

    with st.expander("New project", expanded=not store.get_all(Project), icon=":material/add:"):
        with st.form("new_project", clear_on_submit=True, border=False):
            name = st.text_input("Project name", placeholder="e.g. Market study for EPS pods")
            client = st.text_input("For (client, audience or yourself)")
            description = st.text_area("Short description", height=80)
            tpl_key = st.radio(
                "Start from", [t.key for t in templates.TEMPLATES],
                format_func=lambda k: templates.get(k).label,
                captions=[t.description for t in templates.TEMPLATES],
            )
            if st.form_submit_button("Create project", type="primary"):
                if not name.strip():
                    st.error("Give the project a name.")
                else:
                    _create(name.strip(), client.strip(), description.strip(), tpl_key)
                    st.rerun()

    projects = store.get_all(Project)
    if not projects:
        st.caption("No projects yet.")
        return

    current = st.session_state.get("project_id")
    for p in reversed(projects):  # newest first
        _project_card(p, is_open=(p.id == current))


def _create(name: str, client: str, description: str, tpl_key: str) -> None:
    store = get_store()
    template = templates.get(tpl_key)
    project = templates.apply(template, Project(name=name, client=client,
                                                description=description))
    store.save(project)
    if template.team:  # the template's team arrives with its tasks assigned
        agents, tasks = template.team(project.id)
        for obj in agents + tasks:
            store.save(obj)
    st.session_state["project_id"] = project.id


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
            _settings(p)


def _documents(p: Project) -> None:
    store = get_store()
    st.markdown("**Files** (documents the agents work from)")
    files = st.file_uploader(
        "Upload files", type=DOC_TYPES, accept_multiple_files=True,
        key=f"upload_{p.id}", label_visibility="collapsed",
    )
    if files and st.button("Save documents", key=f"save_docs_{p.id}"):
        for f in files:
            store.save_document(p.id, f.name, f.getvalue())
        st.toast(f"Saved {len(files)} document(s)")
        st.rerun()
    for path in store.list_documents(p.id):
        st.markdown(f":material/description: {path.name}  ·  {path.stat().st_size / 1024:.0f} KB")


def _settings(p: Project) -> None:
    """Sections, stages and plugins: the project's own structure."""
    with st.expander("Project structure: sections, stages, plugins", icon=":material/tune:"):
        st.caption("Sections are the parts of the shared project file; each agent may write "
                   "only the sections it owns. Issues and Decisions are always included.")
        rows = [{"key": s.key, "Section": s.label, "What goes in it": s.help} for s in p.sections]
        edited = st.data_editor(
            rows, num_rows="dynamic", key=f"sections_{p.id}", width="stretch",
            column_config={"key": None},  # hidden: keys stay fixed once agents use them
        )
        stages = st.text_input("Stages, in order (comma-separated)", ", ".join(p.stages),
                               key=f"stages_{p.id}")
        plugins = st.multiselect("Plugins", catalog.keys(catalog.PLUGINS), default=p.plugins,
                                 format_func=lambda k: catalog.label(catalog.PLUGINS, k),
                                 key=f"plugins_{p.id}",
                                 help="Plugins add tools for one field of work.")
        if st.button("Save structure", key=f"save_struct_{p.id}"):
            sections, seen = [], set()
            for row in edited:
                label = (row.get("Section") or "").strip()
                if not label:
                    continue
                key = row.get("key") or slugify(label)  # new rows get a key from their name
                if key in seen:
                    st.error(f"Two sections would share the key '{key}'. Rename one.")
                    return
                seen.add(key)
                sections.append(Section(key=key, label=label,
                                        help=(row.get("What goes in it") or "").strip()))
            stage_list = [x.strip() for x in stages.split(",") if x.strip()]
            if not stage_list:
                st.error("Keep at least one stage.")
                return
            get_store().save(p.model_copy(update={
                "sections": sections, "stages": stage_list, "plugins": plugins}))
            st.toast("Project structure saved")
            st.rerun()
