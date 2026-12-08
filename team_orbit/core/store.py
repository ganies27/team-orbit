"""Saves and loads everything in one local SQLite file.

Each object is stored as one row: its id, its project, and the whole object
as JSON. Storing JSON (instead of one column per field) means adding a field
to a model never needs a database change.

Usage:
    store = Store("data/team_orbit.db")
    store.save(agent)
    agents = store.get_all(Agent, project_id=p.id)
"""

import shutil
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import TypeVar

from team_orbit.core.models import Agent, Project, Record, Task

# One table per model. To store a new kind of object, add it here.
TABLES: dict[type[Record], str] = {
    Project: "projects",
    Agent: "agents",
    Task: "tasks",
}

R = TypeVar("R", bound=Record)


class Store:
    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.docs_root = self.db_path.parent / "projects"
        with self._connect() as db:
            for table in TABLES.values():
                db.execute(
                    f"CREATE TABLE IF NOT EXISTS {table} ("
                    " id TEXT PRIMARY KEY, project_id TEXT, data TEXT NOT NULL)"
                )

    @contextmanager
    def _connect(self):
        # A short-lived connection per operation: safe with Streamlit's reruns.
        db = sqlite3.connect(self.db_path)
        try:
            yield db
            db.commit()
        finally:
            db.close()

    # ---- generic operations, work for every model in TABLES ----

    def save(self, obj: Record) -> None:
        table = TABLES[type(obj)]
        project_id = getattr(obj, "project_id", None)
        with self._connect() as db:
            db.execute(
                f"INSERT OR REPLACE INTO {table} (id, project_id, data) VALUES (?, ?, ?)",
                (obj.id, project_id, obj.model_dump_json()),
            )

    def get(self, model: type[R], obj_id: str) -> R | None:
        with self._connect() as db:
            row = db.execute(
                f"SELECT data FROM {TABLES[model]} WHERE id = ?", (obj_id,)
            ).fetchone()
        return model.model_validate_json(row[0]) if row else None

    def get_all(self, model: type[R], project_id: str | None = None) -> list[R]:
        sql = f"SELECT data FROM {TABLES[model]}"
        args: tuple = ()
        if project_id is not None:
            sql += " WHERE project_id = ?"
            args = (project_id,)
        with self._connect() as db:
            rows = db.execute(sql, args).fetchall()
        items = [model.model_validate_json(r[0]) for r in rows]
        return sorted(items, key=lambda o: o.created)

    def delete(self, model: type[Record], obj_id: str) -> None:
        with self._connect() as db:
            db.execute(f"DELETE FROM {TABLES[model]} WHERE id = ?", (obj_id,))
            if model is Project:  # a project takes its team, tasks and files with it
                for table in TABLES.values():
                    db.execute(f"DELETE FROM {table} WHERE project_id = ?", (obj_id,))
        if model is Project:
            shutil.rmtree(self.docs_root / obj_id, ignore_errors=True)

    # ---- client documents (files on disk, next to the database) ----

    def docs_dir(self, project_id: str) -> Path:
        return self.docs_root / project_id / "docs"

    def save_document(self, project_id: str, name: str, content: bytes) -> Path:
        folder = self.docs_dir(project_id)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / Path(name).name  # keep only the file name, never a path
        path.write_bytes(content)
        return path

    def list_documents(self, project_id: str) -> list[Path]:
        folder = self.docs_dir(project_id)
        return sorted(folder.iterdir()) if folder.exists() else []
