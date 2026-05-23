import uuid

from src.domain.task import Task
from src.domain.task_repository_interface import TaskRepository


class InMemoryTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}

    def add(self, title: str, description: str, date: str) -> Task:
        task_id = str(uuid.uuid4())
        task = Task(task_id=task_id, title=title, description=description, date=date)
        self._tasks[task_id] = task
        return task

    def update(self, task_id: str, title: str, description: str, date: str) -> Task:
        task = Task(task_id=task_id, title=title, description=description, date=date)
        self._tasks[task_id] = task
        return task

    def get_all(self) -> list[Task]:
        return list(self._tasks.values())
