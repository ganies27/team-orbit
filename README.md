# Team Orbit

**Orchestrated Reasoning & Building Intelligence Technology**

A desktop app for building a team of AI agents (GPT, Gemini, Claude and others) for any kind
of work: give each agent a role, assign tasks the way you'd assign them to people, and let the
team produce, review and fix its work, with you approving the key steps.

Team Orbit is general-purpose: any kind of work. It works like a chat app you already know:
open a new project, add AI agents, give each a role and responsibilities, assign the task, and
the agents discuss, divide the work, review each other and deliver, the way a human team with a
lead, contributors and a quality checker would.

Field-specific setups come as **templates** (research report, writing, AEC client documents to
brief) and **plugins** (tool packs, e.g. AEC with an IS code library and calculators).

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

## Project documents

Kept as Google Docs in the [Team Orbit folder](https://drive.google.com/drive/folders/1CGoIA181la2EkJGpoA5rHaGZzzx7EjMw)
on Google Drive, and updated with every change:

| Document | What it is for |
| --- | --- |
| [System Architecture & Owner's Guide](https://docs.google.com/document/d/15QlW3ds481AW9-wv3rNz3R-rHlSqa_RYjo7q5vsw1yw/edit) | The design: layers, review loop, roadmap. Source of truth |
| [Developer Study Guide](https://docs.google.com/document/d/1lZ69AB16TbjE9m-mig6t3MFJIpFOdnv8K4RHPNhfGIg/edit) | How everything works behind the screens, explained for learning |
| [Change Log](https://docs.google.com/document/d/1uvsm5QE2D05nGLRroTAeQdeMD9wpSXbK7VqlRJqgM1o/edit) | Every change, by date and type |
| [Existing Tools Study](https://docs.google.com/document/d/1v92LUCJCcTqwE1JSEw0uZRPJU9leSPX5uKkAM_HPH5k/edit) | Ten multi-agent frameworks and builders: what we take from each |
| [Existing AI Team Applications Study](https://docs.google.com/document/d/1Jgs8VzETSQ_Q2DEJquX4SehXXwLz-7rao7bJJXvUAmE/edit) | Ten ready-to-use AI team apps: who built them, how they work, their gaps |

## How we work

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the branch workflow and how to add a new screen,
model or section without touching existing code.
