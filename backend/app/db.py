import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from .seed import seed_all

DB_PATH = os.environ.get("SWIFTROUTE_DB", "swiftroute.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT NOT NULL DEFAULT '{}'
);

-- The deliveries the office already knows about, for looking up by number.
-- The id is the delivery number as the notes write it, not a row number.
CREATE TABLE IF NOT EXISTS deliveries (
    id             TEXT PRIMARY KEY,
    address        TEXT NOT NULL,
    scheduled_date TEXT NOT NULL
);

-- The office staff, by name and role.
CREATE TABLE IF NOT EXISTS employees (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    designation TEXT NOT NULL
);

-- The fixed runs the office covers, each with the driver who owns it.
CREATE TABLE IF NOT EXISTS routes (
    route_id TEXT PRIMARY KEY,
    city     TEXT NOT NULL,
    driver   TEXT NOT NULL
);

-- Raw reports as drivers send them in, before anyone sorts them out.
CREATE TABLE IF NOT EXISTS field_reports (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_id INTEGER NOT NULL,
    msg       TEXT NOT NULL
);

-- Raw customer enquiries, exactly as they arrive.
CREATE TABLE IF NOT EXISTS customer_enquiries (
    pk  INTEGER PRIMARY KEY AUTOINCREMENT,
    msg TEXT NOT NULL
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
        seed_all(conn)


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
