from dataclasses import dataclass

from src.domain.task import Task


@dataclass
class AddTaskRequested:
    pass


@dataclass
class TaskAdded:
    task: Task


@dataclass
class TaskUpdated:
    task: Task


@dataclass
class TaskDeleted:
    task_id: str
