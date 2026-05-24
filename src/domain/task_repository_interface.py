from abc import ABC, abstractmethod

from .constants import STATUS_BACKLOG
from .task import Task


class TaskRepository(ABC):
    @abstractmethod
    def add(self, title: str, description: str, date: str, status: str = STATUS_BACKLOG) -> Task: pass

    @abstractmethod
    def get_all(self) -> list[Task]: pass

    @abstractmethod
    def update(self, task_id: str, title: str, description: str, date: str, status: str = ...) -> Task: pass

    @abstractmethod
    def delete(self, task_id: str) -> None: pass
