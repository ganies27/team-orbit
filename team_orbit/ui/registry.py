"""The screens shown in the sidebar, in order.

To add a screen: create team_orbit/ui/screens/<name>.py with a render()
function, import it here and add one Screen line.
"""

from collections.abc import Callable
from dataclasses import dataclass

import streamlit as st

from team_orbit.ui.screens import approvals, projects, run, tasks, team


@dataclass(frozen=True)
class Screen:
    title: str
    icon: str  # Material icon name: https://fonts.google.com/icons
    render: Callable[[], None]
    url: str


SCREENS = [
    Screen("Projects", "folder_open", projects.render, "projects"),
    Screen("Team", "groups", team.render, "team"),
    Screen("Tasks", "assignment", tasks.render, "tasks"),
    Screen("Run", "play_circle", run.render, "run"),
    Screen("Approvals", "fact_check", approvals.render, "approvals"),
]


def pages() -> list:
    built = [
        st.Page(s.render, title=s.title, icon=f":material/{s.icon}:", url_path=s.url,
                default=(i == 0))
        for i, s in enumerate(SCREENS)
    ]
    st.session_state["_projects_page"] = built[0]  # lets screens link back to Projects
    return built
