# How we work on Team Orbit

## Branches

```
main        Stable. Only finished, tested work. Each phase ends with a tag (v0.1.0 = Phase 1).
 └─ develop     Integration. Every finished feature lands here first.
     └─ feature/<phase>-<short-name>    One branch per piece of work.
```

Branch names: `feature/phase1-ui-shell`, `feature/phase1-model-gateway`, `fix/task-form-reviewer`,
`docs/architecture-update`.

### The cycle for every piece of work

1. Start from the latest `develop`:
   ```bash
   git checkout develop
   git pull
   git checkout -b feature/phase1-model-gateway
   ```
2. Commit small, working steps. One idea per commit, message in plain words
   ("Add agent card to Team screen", not "updates").
3. Push the branch and open a **pull request into `develop`**. CI runs the tests.
4. Review the PR, then merge it. Delete the feature branch.
5. When a phase's "done when" is met, open a PR from `develop` into `main` and tag it
   (`v0.1.0`, `v0.2.0`, ...).

Never commit straight to `main`.

## Adding things without disturbing what exists

The app is built so new things are mostly *additions*, not edits.

| To add... | Do this | Files you touch |
| --- | --- | --- |
| A new AI model | Add one line to `MODELS` | `team_orbit/core/catalog.py` |
| A new collaboration pattern | Add one line to `PATTERNS` | `team_orbit/core/catalog.py` |
| A new template (a field of work) | Write a team function, add one `Template` line to `TEMPLATES` | `team_orbit/core/templates.py` |
| A new plugin (tool pack) | One line in `PLUGINS`, its tools in `TOOLS` with `group` = the plugin key | `team_orbit/core/catalog.py` |
| A new screen | Create `team_orbit/ui/screens/<name>.py` with a `render()` function, then add one line to `SCREENS` | new file + `team_orbit/ui/registry.py` |
| A new field on agents or tasks | Add the field **with a default value** to the model | `team_orbit/core/models.py` |

Why the default value matters: records already saved in the database don't have the new
field. A default lets old records load without a migration.

## Rules of the codebase

- Team Orbit is general-purpose. Nothing field-specific (AEC, writing, research) goes in the
  core or the screens: it goes in a template or a plugin.
- `team_orbit/core` never imports Streamlit. Core is the logic; UI only displays it.
  This is what lets us replace Streamlit with React in Phase 4 without rewriting the logic.
- Screens never touch SQLite directly; they go through `store.py`.
- Any change to the architecture is agreed first, then written into `docs/ARCHITECTURE.md`.

## Checks before a pull request

```bash
ruff check .
pytest
```
