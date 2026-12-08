"""Team Orbit — start here:  streamlit run app.py"""

import streamlit as st

from team_orbit.ui import components, registry

st.set_page_config(page_title="Team Orbit", page_icon="🪐", layout="wide")

st.logo("assets/logo.svg", size="large")
nav = st.navigation(registry.pages())
components.project_picker()
st.sidebar.caption("Phase 1 · Core team MVP")
nav.run()
