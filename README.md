# Team Orbit

**Orchestrated Reasoning & Building Intelligence Technology**

A desktop app for running a team of AI agents (GPT, Gemini, Claude and others) with roles,
task ownership and review loops. First use: AEC projects, from client documents to a
reviewed design to a Revit model.

Team Orbit is the brain; its sister project **BIM Orbit** (MCP servers for AEC tools) is the hands.

## Status

Phase 1 — Core team MVP (in progress). See the roadmap in
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

| Layer | Status |
| --- | --- |
| UI (Streamlit) | Projects, Team, Tasks screens working; Run and Approvals are placeholders |
| Project state (SQLite) | Projects, agents and tasks saved locally |
| Model gateway (LiteLLM) | Not started |
| Orchestrator | Not started |

## Screens

| Team | Assigning a task |
| --- | --- |
| ![Team screen](docs/screenshots/team.png) | ![Task card](docs/screenshots/task-card.png) |

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Your data is stored in `data/team_orbit.db`
(never committed to git).

## Project layout

```
app.py                     Entry point: page setup + navigation
team_orbit/
  core/                    No UI code here: data and rules only
    catalog.py             Lists the app offers: models, patterns, sections, roles
    models.py              Data shapes (Project, Agent, Task) with validation
    store.py               Saves and loads data (SQLite)
  ui/
    screens/               One file per screen
    registry.py            The list of screens shown in the sidebar
    components.py          Shared widgets (project picker, badges)
tests/                     Automated checks, run on every push
docs/                      Architecture and how we work
```

## How we work

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the branch workflow and how to add a new screen,
model or section without touching existing code.
