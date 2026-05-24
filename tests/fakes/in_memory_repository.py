import uuid
from datetime import datetime, timezone

from src.domain.comment import Comment
from src.domain.constants import PRIORITY_MEDIUM, STATUS_BACKLOG
from src.domain.task import Task
from src.domain.task_repository_interface import TaskRepository


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class InMemoryTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}
        self._comments: dict[str, Comment] = {}

    def add(self, title: str, description: str, date: str, status: str = STATUS_BACKLOG, priority: str = PRIORITY_MEDIUM) -> Task:
        task_id = str(uuid.uuid4())
        task = Task(task_id=task_id, title=title, description=description, date=date, status=status, priority=priority)
        self._tasks[task_id] = task
        return task

    def update(self, task_id: str, title: str, description: str, date: str, status: str = ..., priority: str = ...) -> Task:
        task = Task(task_id=task_id, title=title, description=description, date=date, status=status, priority=priority)
        self._tasks[task_id] = task
        return task

    def delete(self, task_id: str) -> None:
        self._tasks.pop(task_id, None)
        # cascade delete comments
        ids_to_remove = [cid for cid, c in self._comments.items() if c.task_id == task_id]
        for cid in ids_to_remove:
            self._comments.pop(cid, None)

    def get_all(self) -> list[Task]:
        return list(self._tasks.values())

    def add_comment(self, task_id: str, text: str) -> Comment:
        comment_id = str(uuid.uuid4())
        created_at = _now_iso()
        comment = Comment(comment_id=comment_id, task_id=task_id, text=text, created_at=created_at)
        self._comments[comment_id] = comment
        return comment

    def get_comments(self, task_id: str) -> list[Comment]:
        return sorted(
            (c for c in self._comments.values() if c.task_id == task_id),
            key=lambda c: c.created_at,
        )

    def update_comment(self, comment_id: str, text: str) -> Comment:
        comment = self._comments[comment_id]
        comment.text = text
        comment.edited_at = _now_iso()
        return comment

    def delete_comment(self, comment_id: str) -> None:
        self._comments.pop(comment_id, None)
