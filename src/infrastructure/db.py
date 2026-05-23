import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "tasks.db"


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            date TEXT DEFAULT ''
        )
        """
    )
    conn.commit()
