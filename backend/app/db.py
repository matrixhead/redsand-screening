import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from .seed import backfill_stop_coordinates, seed_all

DB_PATH = os.environ.get("SWIFTROUTE_DB", "swiftroute.db")

SCHEMA = """
-- A draft is a quick-captured note: it can still be opened and completed.
-- Anything else has been through the form and is read-only.
CREATE TABLE IF NOT EXISTS entries (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    data  TEXT NOT NULL DEFAULT '{}',
    draft INTEGER NOT NULL DEFAULT 0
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

-- One planned stop on a run: where a delivery sits on its route and when it
-- should get there. The delivery and the route are named by their own ids.
-- `lat`/`lng` place the stop on the map, so a run can be drawn and the driver
-- pinned where they last reported.
CREATE TABLE IF NOT EXISTS delivery_stops (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    delivery_id TEXT NOT NULL,
    route_id    TEXT NOT NULL,
    location    TEXT NOT NULL,
    eta         TEXT NOT NULL,
    position    INTEGER NOT NULL,
    lat         REAL,
    lng         REAL
);

-- Where each run is right now: one row per route, so the office can see the
-- current stop without walking the whole plan. `current_position` matches the
-- `position` of a row in delivery_stops; `status` is scheduled, en_route,
-- delayed or complete. `updated_at` is the server's stamp on each write.
CREATE TABLE IF NOT EXISTS route_status (
    route_id         TEXT PRIMARY KEY,
    status           TEXT NOT NULL,
    current_position INTEGER NOT NULL,
    updated_at       TEXT NOT NULL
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
        if _add_draft_column(conn):
            _mark_quick_notes(conn)
        _add_stop_columns(conn)
        seed_all(conn)
        backfill_stop_coordinates(conn)


def _has_note_column(conn: sqlite3.Connection) -> bool:
    return any(row["name"] == "note" for row in conn.execute("PRAGMA table_info(entries)"))


def _add_draft_column(conn: sqlite3.Connection) -> bool:
    """Add the draft flag to a table created before it existed."""
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(entries)")]
    if "draft" in columns:
        return False
    conn.execute("ALTER TABLE entries ADD COLUMN draft INTEGER NOT NULL DEFAULT 0")
    return True


def _add_stop_columns(conn: sqlite3.Connection) -> None:
    """Add map coordinates to a stop table created before the map existed."""
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(delivery_stops)")]
    for name in ("lat", "lng"):
        if name not in columns:
            conn.execute(f"ALTER TABLE delivery_stops ADD COLUMN {name} REAL")


def _mark_quick_notes(conn: sqlite3.Connection) -> None:
    """Upgrade rows captured as bare notes: a kind and a note, nothing sorted out."""
    for row in conn.execute("SELECT id, data FROM entries").fetchall():
        try:
            data = json.loads(row["data"] or "{}")
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and set(data) <= {"kind", "note", "created_at"}:
            conn.execute("UPDATE entries SET draft = 1 WHERE id = ?", (row["id"],))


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
