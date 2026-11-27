import os
import sqlite3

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


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()
