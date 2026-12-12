"""Smoke tests: every screen renders without an error, with and without data.

Streamlit's AppTest runs a screen headlessly, the same way the browser would.
"""

import pytest
from streamlit.testing.v1 import AppTest

SCREENS = ["projects", "team", "tasks", "run", "approvals"]


def _screen_app(screen: str, db_path: str, with_project: bool) -> AppTest:
    def app(screen, db_path, with_project):
        import importlib

        import streamlit as st

        from team_orbit.core import templates
        from team_orbit.core.models import Project
        from team_orbit.core.store import Store
        from team_orbit.ui import components, registry

        components.DB_PATH = db_path
        registry.pages()  # sets the link back to Projects
        if with_project and "project_id" not in st.session_state:
            store = components.get_store()
            tpl = templates.get("aec_brief")
            p = templates.apply(tpl, Project(name="Smoke test"))
            store.save(p)
            agents, tasks = tpl.team(p.id)
            for obj in agents + tasks:
                store.save(obj)
            st.session_state["project_id"] = p.id
        assert isinstance(components.get_store(), Store)
        importlib.import_module(f"team_orbit.ui.screens.{screen}").render()

    return AppTest.from_function(app, args=(screen, db_path, with_project))


@pytest.mark.parametrize("screen", SCREENS)
@pytest.mark.parametrize("with_project", [False, True])
def test_screen_renders(screen, with_project, tmp_path):
    at = _screen_app(screen, str(tmp_path / "ui.db"), with_project)
    at.run(timeout=15)
    assert not at.exception
