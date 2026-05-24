import sqlite3
from contextlib import closing
from pathlib import Path

from src.infrastructure.db import DB_PATH, init_db
from src.infrastructure.sqlite.repository import SqliteTaskRepository
from src.application.todo_service import TodoService
from src.presentation.app import TodoApp


def main() -> None:
    with closing(sqlite3.connect(str(DB_PATH))) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        init_db(conn)
        repo = SqliteTaskRepository(conn)
        service = TodoService(repo)
        app = TodoApp(service)
        app.run()


if __name__ == "__main__":
    main()
