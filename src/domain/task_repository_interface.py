from abc import ABC, abstractmethod

from .task import Task


class TaskRepository(ABC):
    @abstractmethod
    def add(self, title: str, description: str, date: str) -> Task: ...

    @abstractmethod
    def get_all(self) -> list[Task]: ...
