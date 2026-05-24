from datetime import datetime

from src.domain.comment import Comment
from src.domain.constants import DATE_FORMAT, PRIORITY_MEDIUM, STATUS_BACKLOG
from src.domain.task import Task
from src.domain.task_repository_interface import TaskRepository


def validate_date(date_str: str) -> str | None:
    if not date_str:
        return None
    try:
        datetime.strptime(date_str, DATE_FORMAT)
        return None
    except ValueError:
        return "Неверная дата. Используйте формат ДД.ММ.ГГГГ."


class TodoService:
    def __init__(self, repo: TaskRepository) -> None:
        self._repo = repo

    def add_task(self, title: str, description: str, date: str, status: str = STATUS_BACKLOG, priority: str = PRIORITY_MEDIUM) -> Task:
        return self._repo.add(title, description, date, status, priority)

    def update_task(self, task_id: str, title: str, description: str, date: str, status: str = ..., priority: str = ...) -> Task:
        return self._repo.update(task_id, title, description, date, status, priority)

    def delete_task(self, task_id: str) -> None:
        self._repo.delete(task_id)

    def get_all_tasks(self) -> list[Task]:
        return self._repo.get_all()

    def add_comment(self, task_id: str, text: str) -> Comment:
        return self._repo.add_comment(task_id, text)

    def get_comments(self, task_id: str) -> list[Comment]:
        return self._repo.get_comments(task_id)

    def update_comment(self, comment_id: str, text: str) -> Comment:
        return self._repo.update_comment(comment_id, text)

    def delete_comment(self, comment_id: str) -> None:
        self._repo.delete_comment(comment_id)
