# Team Orbit

**Orchestrated Reasoning & Building Intelligence Technology**

A desktop app for building a team of AI agents (GPT, Gemini, Claude and others) for any kind
of work: give each agent a role, assign tasks the way you'd assign them to people, and let the
team produce, review and fix its work, with you approving the key steps.

Team Orbit is general-purpose. Field-specific setups come as **templates** (research report,
writing, AEC client documents to brief) and **plugins** (tool packs, e.g. AEC / BIM with
Revit through the sister project **BIM Orbit**).

## Status

Phase 1 — Core team MVP (in progress). See the roadmap in
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

| Layer | Status |
| --- | --- |
| UI (Streamlit) | Projects (with templates and project structure), Team, Tasks working; Run and Approvals are placeholders |
| Project state (SQLite) | Projects, agents and tasks saved locally |
| Model gateway (LiteLLM) | Not started |
| Orchestrator | Not started |

## Screens

| New project from a template | Tasks |
| --- | --- |
| ![New project](docs/screenshots/new-project.png) | ![Tasks](docs/screenshots/tasks.png) |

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
    catalog.py             Lists every project shares: models, patterns, tools, plugins
    models.py              Data shapes (Project, Section, Agent, Task) with validation
    rules.py               Plain-language checks on tasks and agents
    store.py               Saves and loads data (SQLite)
    templates.py           Starting points: sections, stages, plugins, starter team
  ui/
    screens/               One file per screen
    registry.py            The list of screens shown in the sidebar
    components.py          Shared widgets (project picker, badges)
tests/                     Automated checks, run on every push
docs/                      Architecture and how we work
```

## Learn how it works

The **Developer Study Guide** explains what happens behind every screen and every agent call,
and is updated with each change: https://claude.ai/artifact/5VmtKB4ijRUgjnHSCvtWb8

## How we work

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the branch workflow and how to add a new screen,
model or section without touching existing code.
