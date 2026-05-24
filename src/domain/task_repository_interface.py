from abc import ABC, abstractmethod

from .comment import Comment
from .constants import PRIORITY_MEDIUM, STATUS_BACKLOG
from .task import Task


class TaskRepository(ABC):
    @abstractmethod
    def add(self, title: str, description: str, date: str, status: str = STATUS_BACKLOG, priority: str = PRIORITY_MEDIUM) -> Task: pass

    @abstractmethod
    def get_all(self) -> list[Task]: pass

    @abstractmethod
    def update(self, task_id: str, title: str, description: str, date: str, status: str = ..., priority: str = ...) -> Task: pass

    @abstractmethod
    def delete(self, task_id: str) -> None: pass

    @abstractmethod
    def add_comment(self, task_id: str, text: str) -> Comment: pass

    @abstractmethod
    def get_comments(self, task_id: str) -> list[Comment]: pass

    @abstractmethod
    def update_comment(self, comment_id: str, text: str) -> Comment: pass

    @abstractmethod
    def delete_comment(self, comment_id: str) -> None: pass
