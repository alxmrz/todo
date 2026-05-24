from dataclasses import dataclass

from .constants import PRIORITY_MEDIUM, STATUS_BACKLOG


@dataclass
class Task:
    task_id: str
    title: str
    description: str
    date: str
    status: str = STATUS_BACKLOG
    priority: str = PRIORITY_MEDIUM
