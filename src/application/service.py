from datetime import datetime

from src.domain.task_repository_interface import TaskRepository


class TodoService:
    def __init__(self, repo: TaskRepository) -> None:
        self._repo = repo

    def add_task(self, title: str, description: str, date: str):
        return self._repo.add(title, description, date)

    def get_all_tasks(self):
        return self._repo.get_all()

    @staticmethod
    def validate_date(date_str: str) -> str | None:
        if not date_str:
            return None
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
            return None
        except ValueError:
            return "Неверная дата. Используйте формат ДД.ММ.ГГГГ."
