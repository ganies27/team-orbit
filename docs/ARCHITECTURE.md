# Team Orbit — Architecture (summary for the code)

**Scope:** Team Orbit is a general-purpose AI team builder with a simple, chat-app-like UI:
new project, add agents, assign roles and a task, and the team discusses, works, reviews and
delivers. It is modelled on a human team: a lead, contributors with a share of the work, a
quality checker, and decisions made together. AEC is one use case, delivered as a template and a
plugin. BIM Orbit (MCP servers for Revit and other AEC tools) is a separate project and is out
of scope for now; a link to it may come much later.

The full source of truth is the architecture doc on Google Drive:
https://docs.google.com/document/d/15QlW3ds481AW9-wv3rNz3R-rHlSqa_RYjo7q5vsw1yw/edit
This file keeps only what the code depends on, so it can be read next to the code.
When the architecture changes, update the full doc first, then this summary.

## Six layers

| Layer | Job | Technology | Phase |
| --- | --- | --- | --- |
| UI | Team setup, task assignment, live run, approvals | Streamlit now; React + desktop shell later | 1, 4 |
| Orchestrator | Who works next, review rounds (max 3), pauses for approval | Plain Python, LangGraph later | 1 |
| Model gateway | One function that calls any model; keys, retries, cost | LiteLLM | 1 |
| Project state | Shared project file, versioned | JSON sections in SQLite | 1 |
| Knowledge | IS codes and project docs, searchable | RAG + ChromaDB | 2 |
| Tools | File readers, calculators, plugin tools | Python functions; MCP | 2 |

## Five screens

1. **Projects** — list, new project, upload client documents
2. **Team** — one card per agent: name, model, role, responsibilities, owned sections, tools, on/off
3. **Tasks** — task list grouped by stage; each task is a card like assigning work to a person
4. **Run** — live board: agent status, outputs, issues, round counter, cost
5. **Approvals & history** — approve / send back; all versions and decisions

## Task card fields

Task · Lead (owner) · Contributors + scope · Pattern · Reviewer · Inputs · Output section ·
Done when · Needs my approval

## Collaboration patterns

Solo · Parallel + merge · Split by scope · Independent check · Review loop

## Project-file sections, stages, templates, plugins

Each project has its **own** sections (parts of the shared project file) and stages, set by the
template it starts from and editable afterwards. `issues` and `decisions` are in every project.
An agent may write only the sections it owns.

Templates today: Blank · Research report · Writing · AEC: client documents to brief.
Plugins today: AEC (IS code library, calculators).

## Roadmap

1. **Core team (MVP)** — gateway, state, orchestrator, Streamlit Team + Tasks. Done when a client
   document becomes a reviewed, structured brief with issue history.
2. **Knowledge and tools** — IS code RAG, calculation functions, structural agents.
3. **Control** — approval gates, version compare, cost and budget, templates, parallel branches.
4. **Polished app** — React canvas, desktop installer.
5. **Team behaviour** — kickoff discussion, work shares (60/40), QC role, team decisions, chat-style project UI.

## Decisions made while building

| Date | Decision | Why |
| --- | --- | --- |
| 2026-12-08 | Projects, agents and tasks stored as JSON rows in SQLite (`data/team_orbit.db`), same database the project state will use | One local file, matches the "JSON in SQLite" plan; new fields need no migration |
| 2026-12-08 | `core/` has no Streamlit imports | The Phase 4 React UI can reuse all logic |
| 2026-12-12 | BIM Orbit removed from Team Orbit's scope and roadmap; Phase 5 becomes team behaviour (kickoff discussion, work shares, QC, decisions) | Team Orbit is general-purpose; BIM Orbit is a separate project |
| 2026-12-09 | Project documents (architecture, study guide, change log) live as Google Docs in the Team Orbit Drive folder | One editable place for the owner and for Claude |
| 2026-12-09 | General-purpose: sections and stages move from the global catalog to each project; field-specific setups become templates and plugins | Team Orbit is for any kind of work; AEC is the first use case, not the scope |
