import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "tasks.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                date TEXT DEFAULT ''
            )
            """
        )
        conn.commit()


def add_task(title: str, description: str, date: str) -> dict:
    task_id = str(uuid.uuid4())
    with _connect() as conn:
        conn.execute(
            "INSERT INTO tasks (id, title, description, date) VALUES (?, ?, ?, ?)",
            (task_id, title, description, date),
        )
        conn.commit()
    return {"id": task_id, "title": title, "description": description, "date": date}


def get_all_tasks() -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, title, description, date FROM tasks ORDER BY rowid"
        ).fetchall()
    return [dict(r) for r in rows]
