import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

DB_PATH = os.environ.get("SWIFTROUTE_DB", "swiftroute.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    note TEXT,
    data TEXT NOT NULL DEFAULT '{}'
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connection() as conn:
        conn.executescript(SCHEMA)
