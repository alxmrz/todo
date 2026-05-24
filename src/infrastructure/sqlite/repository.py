import sqlite3
import uuid

from src.domain.constants import STATUS_BACKLOG
from src.domain.task_repository_interface import TaskRepository
from src.domain.task import Task


class SqliteTaskRepository(TaskRepository):
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def add(self, title: str, description: str, date: str, status: str = STATUS_BACKLOG) -> Task:
        task_id = str(uuid.uuid4())
        self._conn.execute(
            "INSERT INTO tasks (task_id, title, description, date, status) VALUES (?, ?, ?, ?, ?)",
            (task_id, title, description, date, status),
        )
        self._conn.commit()
        return Task(task_id=task_id, title=title, description=description, date=date, status=status)

    def update(self, task_id: str, title: str, description: str, date: str, status: str = ...) -> Task:
        self._conn.execute(
            "UPDATE tasks SET title = ?, description = ?, date = ?, status = ? WHERE task_id = ?",
            (title, description, date, status, task_id),
        )
        self._conn.commit()
        return Task(task_id=task_id, title=title, description=description, date=date, status=status)

    def delete(self, task_id: str) -> None:
        self._conn.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
        self._conn.commit()

    def get_all(self) -> list[Task]:
        rows = self._conn.execute(
            "SELECT task_id, title, description, date, status FROM tasks ORDER BY rowid"
        ).fetchall()
        return [Task(task_id=r["task_id"], title=r["title"], description=r["description"], date=r["date"], status=r["status"]) for r in rows]
