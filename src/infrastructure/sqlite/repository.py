import sqlite3
import uuid
from datetime import datetime, timezone

from src.domain.comment import Comment
from src.domain.constants import PRIORITY_MEDIUM, STATUS_BACKLOG
from src.domain.task_repository_interface import TaskRepository
from src.domain.task import Task


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class SqliteTaskRepository(TaskRepository):
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._conn.execute("PRAGMA foreign_keys = ON")

    def add(self, title: str, description: str, date: str, status: str = STATUS_BACKLOG, priority: str = PRIORITY_MEDIUM) -> Task:
        task_id = str(uuid.uuid4())
        self._conn.execute(
            "INSERT INTO tasks (task_id, title, description, date, status, priority) VALUES (?, ?, ?, ?, ?, ?)",
            (task_id, title, description, date, status, priority),
        )
        self._conn.commit()
        return Task(task_id=task_id, title=title, description=description, date=date, status=status, priority=priority)

    def update(self, task_id: str, title: str, description: str, date: str, status: str = ..., priority: str = ...) -> Task:
        self._conn.execute(
            "UPDATE tasks SET title = ?, description = ?, date = ?, status = ?, priority = ? WHERE task_id = ?",
            (title, description, date, status, priority, task_id),
        )
        self._conn.commit()
        return Task(task_id=task_id, title=title, description=description, date=date, status=status, priority=priority)

    def delete(self, task_id: str) -> None:
        self._conn.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
        self._conn.commit()

    def get_all(self) -> list[Task]:
        rows = self._conn.execute(
            "SELECT task_id, title, description, date, status, priority FROM tasks ORDER BY rowid"
        ).fetchall()
        return [Task(task_id=r["task_id"], title=r["title"], description=r["description"], date=r["date"], status=r["status"], priority=r["priority"]) for r in rows]

    def add_comment(self, task_id: str, text: str) -> Comment:
        comment_id = str(uuid.uuid4())
        created_at = _now_iso()
        self._conn.execute(
            "INSERT INTO comments (comment_id, task_id, text, created_at) VALUES (?, ?, ?, ?)",
            (comment_id, task_id, text, created_at),
        )
        self._conn.commit()
        return Comment(comment_id=comment_id, task_id=task_id, text=text, created_at=created_at)

    def get_comments(self, task_id: str) -> list[Comment]:
        rows = self._conn.execute(
            "SELECT comment_id, task_id, text, created_at, edited_at FROM comments WHERE task_id = ? ORDER BY created_at",
            (task_id,),
        ).fetchall()
        return [
            Comment(
                comment_id=r["comment_id"],
                task_id=r["task_id"],
                text=r["text"],
                created_at=r["created_at"],
                edited_at=r["edited_at"],
            )
            for r in rows
        ]

    def update_comment(self, comment_id: str, text: str) -> Comment:
        edited_at = _now_iso()
        self._conn.execute(
            "UPDATE comments SET text = ?, edited_at = ? WHERE comment_id = ?",
            (text, edited_at, comment_id),
        )
        self._conn.commit()
        row = self._conn.execute(
            "SELECT comment_id, task_id, text, created_at, edited_at FROM comments WHERE comment_id = ?",
            (comment_id,),
        ).fetchone()
        return Comment(
            comment_id=row["comment_id"],
            task_id=row["task_id"],
            text=row["text"],
            created_at=row["created_at"],
            edited_at=row["edited_at"],
        )

    def delete_comment(self, comment_id: str) -> None:
        self._conn.execute("DELETE FROM comments WHERE comment_id = ?", (comment_id,))
        self._conn.commit()
