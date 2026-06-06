from dataclasses import dataclass

from src.domain.task import Task


@dataclass
class Event:
    pass


@dataclass
class AddTaskRequested(Event):
    pass


@dataclass
class TaskAdded(Event):
    task: Task


@dataclass
class TaskUpdated(Event):
    task: Task


@dataclass
class TaskDeleted(Event):
    task_id: str
