from dataclasses import dataclass


@dataclass
class Task:
    task_id: str
    title: str
    description: str
    date: str
