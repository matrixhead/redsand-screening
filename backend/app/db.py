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
"""

# A demo list, written once into an empty table so the workbench has something
# to look up on first run. Operators never edit it here.
SEED_DELIVERIES = (
    ("3310", "41 Beech Avenue, York", "2026-11-30"),
    ("4412", "14 Mill Road, Leeds", "2026-11-28"),
    ("4413", "8 Chapel Street, Leeds", "2026-11-28"),
    ("5521", "27 Harbour Way, Hull", "2026-11-29"),
    ("6677", "3 Station Approach, Hull", "2026-11-29"),
    ("7788", "12 Queen Street, York", "2026-11-30"),
)

# Fifteen staff, five of them drivers. Written once into an empty table.
SEED_EMPLOYEES = (
    ("Daniel Okafor", "Driver"),
    ("Priya Nair", "Driver"),
    ("Tomasz Kowalski", "Driver"),
    ("Aisha Rahman", "Driver"),
    ("Liam Brennan", "Driver"),
    ("Grace Whitfield", "Dispatcher"),
    ("Marcus Ellery", "Dispatcher"),
    ("Sofia Romano", "Customer Service"),
    ("Ben Alderley", "Customer Service"),
    ("Hana Suzuki", "Operations Manager"),
    ("Owen Prichard", "Warehouse Operative"),
    ("Nadia Farouk", "Warehouse Operative"),
    ("Callum Reidy", "Fleet Coordinator"),
    ("Elena Petrova", "Billing Clerk"),
    ("Jonah Mensah", "Depot Supervisor"),
)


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
        if conn.execute("SELECT 1 FROM deliveries LIMIT 1").fetchone() is None:
            conn.executemany(
                "INSERT INTO deliveries (id, address, scheduled_date) VALUES (?, ?, ?)",
                SEED_DELIVERIES,
            )
        if conn.execute("SELECT 1 FROM employees LIMIT 1").fetchone() is None:
            conn.executemany(
                "INSERT INTO employees (name, designation) VALUES (?, ?)",
                SEED_EMPLOYEES,
            )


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
