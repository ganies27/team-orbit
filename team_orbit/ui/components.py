"""Small pieces shared by several screens."""

import streamlit as st

from team_orbit.core import catalog
from team_orbit.core.models import Agent, Project
from team_orbit.core.store import Store

DB_PATH = "data/team_orbit.db"
FAMILY_COLOURS = {"gpt": "green", "gemini": "blue", "claude": "orange"}


def get_store() -> Store:
    """One Store per database file, kept across reruns."""
    return _cached_store(DB_PATH)


@st.cache_resource
def _cached_store(db_path: str) -> Store:
    return Store(db_path)


def current_project() -> Project | None:
    pid = st.session_state.get("project_id")
    return get_store().get(Project, pid) if pid else None


def require_project() -> Project:
    """Use at the top of screens that work inside one project."""
    project = current_project()
    if project is None:
        st.info("Open or create a project first, on the **Projects** screen.")
        st.page_link(st.session_state["_projects_page"], label="Go to Projects", icon="➡️")
        st.stop()
    return project


def project_picker() -> None:
    """Sidebar dropdown to switch the open project."""
    projects = get_store().get_all(Project)
    if not projects:
        return
    ids = [p.id for p in projects]
    names = {p.id: p.name for p in projects}
    # Screens change "project_id" directly (Open, Create), so the dropdown keeps its
    # own key and is re-synced from "project_id" on every run.
    current = st.session_state.get("project_id")
    if current not in ids:  # fresh browser tab: reopen the newest project
        current = st.session_state["project_id"] = ids[-1]
    st.session_state["_picker"] = current

    def _picked():
        st.session_state["project_id"] = st.session_state["_picker"]

    st.sidebar.selectbox(
        "Open project", ids, format_func=names.get, placeholder="Choose a project",
        key="_picker", on_change=_picked,
    )


def model_badge(model_key: str) -> str:
    """Coloured markdown badge for a model, e.g. a green 'GPT-5 (OpenAI)'."""
    colour = FAMILY_COLOURS.get(catalog.provider(model_key), "gray")
    return f":{colour}-badge[{catalog.label(catalog.MODELS, model_key)}]"


def agent_name(agents: dict[str, Agent], agent_id: str | None) -> str:
    if not agent_id:
        return "—"
    agent = agents.get(agent_id)
    return agent.name if agent else "(removed agent)"


def section_list(keys: list[str], project: Project) -> str:
    return ", ".join(project.section_label(k) for k in keys) or "—"
