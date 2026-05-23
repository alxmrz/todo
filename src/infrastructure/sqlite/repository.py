import sqlite3
import uuid

from src.domain.task_repository_interface import TaskRepository
from src.domain.task import Task


class SqliteTaskRepository(TaskRepository):
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def add(self, title: str, description: str, date: str) -> Task:
        task_id = str(uuid.uuid4())
        self._conn.execute(
            "INSERT INTO tasks (id, title, description, date) VALUES (?, ?, ?, ?)",
            (task_id, title, description, date),
        )
        self._conn.commit()
        return Task(id=task_id, title=title, description=description, date=date)

    def get_all(self) -> list[Task]:
        rows = self._conn.execute(
            "SELECT id, title, description, date FROM tasks ORDER BY rowid"
        ).fetchall()
        return [Task(**dict(r)) for r in rows]
