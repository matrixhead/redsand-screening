import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

DB_PATH = os.environ.get("SWIFTROUTE_DB", "swiftroute.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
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
        if _has_note_column(conn):
            _fold_note_into_data(conn)
        conn.executescript(SCHEMA)


def _has_note_column(conn: sqlite3.Connection) -> bool:
    return any(row["name"] == "note" for row in conn.execute("PRAGMA table_info(entries)"))


def _fold_note_into_data(conn: sqlite3.Connection) -> None:
    """One-off upgrade from the old two-column shape: rows now own their note."""
    rows = conn.execute("SELECT id, note, data FROM entries").fetchall()
    records = []
    for row in rows:
        try:
            data = json.loads(row["data"] or "{}")
        except json.JSONDecodeError:
            data = {}
        if row["note"] is not None:
            data.setdefault("note", row["note"])
        records.append((row["id"], json.dumps(data)))

    conn.execute("ALTER TABLE entries RENAME TO entries_legacy")
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO entries (id, data) VALUES (?, ?)", records)
    conn.execute("DROP TABLE entries_legacy")
