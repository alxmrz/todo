from dataclasses import dataclass


@dataclass
class Comment:
    comment_id: str
    task_id: str
    text: str
    created_at: str
    edited_at: str | None = None
