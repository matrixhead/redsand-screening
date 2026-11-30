import contextvars
import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from .seed import (
    backfill_delivery_contacts,
    backfill_employee_contacts,
    backfill_stop_coordinates,
    seed_all,
)

DB_PATH = os.environ.get("SWIFTROUTE_DB", "swiftroute.db")

# One request, one database: the middleware points this at the browser's own
# copy before any store call runs. Outside a request -- startup, the index
# builder -- it stays on the shared file, which is the template's source.
_path: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "db_path", default=None
)


def db_path() -> str:
    return _path.get() or DB_PATH


@contextmanager
def use_path(path: str) -> Iterator[None]:
    """Run the body against another database file, then go back."""
    token = _path.set(str(path))
    try:
        yield
    finally:
        _path.reset(token)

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
    scheduled_date TEXT NOT NULL,
    contact        TEXT NOT NULL
);

-- Outbound messages name their delivery and its contact number, so a draft
-- text can always be traced back to who it is for.
CREATE UNIQUE INDEX IF NOT EXISTS deliveries_contact ON deliveries (contact);

-- The office staff, by name and role, with a number to reach them on.
CREATE TABLE IF NOT EXISTS employees (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    designation TEXT NOT NULL,
    contact     TEXT NOT NULL DEFAULT ''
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
    lng         REAL,
    delivered_at TEXT,
    failed_at    TEXT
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
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_id  INTEGER NOT NULL,
    msg        TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now'))
);

-- Raw customer enquiries, exactly as they arrive.
CREATE TABLE IF NOT EXISTS customer_enquiries (
    pk         INTEGER PRIMARY KEY AUTOINCREMENT,
    msg        TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now'))
);

-- Messages going out to customers. `sent` is 0 while a message is still a draft.
-- Each one is tied to a delivery, by number and by that delivery's contact.
CREATE TABLE IF NOT EXISTS outbound_messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    msg         TEXT NOT NULL,
    sent        INTEGER NOT NULL DEFAULT 0,
    delivery_id TEXT NOT NULL REFERENCES deliveries (id),
    contact     TEXT NOT NULL REFERENCES deliveries (contact),
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now'))
);

-- Messages going out to the driver on a run, shaped like the customer ones.
-- The contact is the driver's work number from the staff list.
CREATE TABLE IF NOT EXISTS route_messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    msg        TEXT NOT NULL,
    sent       INTEGER NOT NULL DEFAULT 0,
    route_id   TEXT NOT NULL REFERENCES routes (route_id),
    contact    TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now'))
);

-- Documents the office keeps for reference: a name to find one by, and its text.
CREATE TABLE IF NOT EXISTS internal_corpus (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name   TEXT NOT NULL,
    corpus TEXT NOT NULL DEFAULT ''
);

-- Search-facing notes for a reference document: a short summary, the words
-- people use for it, and the questions it answers. Generated once; a finding
-- aid only, never treated as policy.
CREATE TABLE IF NOT EXISTS corpus_enrichment (
    corpus_id INTEGER PRIMARY KEY REFERENCES internal_corpus (id) ON DELETE CASCADE,
    summary   TEXT NOT NULL DEFAULT '',
    keywords  TEXT NOT NULL DEFAULT '[]',
    questions TEXT NOT NULL DEFAULT '[]'
);

-- One embedding per chunk of a document, normalised and packed as float32.
-- `text` is the exact chunk that produced the vector, so a hit can quote it.
-- `hash` covers the whole chunk set, so an unchanged document is not re-embedded.
CREATE TABLE IF NOT EXISTS corpus_vectors (
    corpus_id INTEGER NOT NULL REFERENCES internal_corpus (id) ON DELETE CASCADE,
    model     TEXT NOT NULL,
    hash      TEXT NOT NULL,
    chunk     INTEGER NOT NULL,
    dim       INTEGER NOT NULL,
    text      TEXT NOT NULL,
    vector    BLOB NOT NULL,
    PRIMARY KEY (corpus_id, model, chunk)
);

-- Keyword search beside the vectors. Porter stemming lets "delivering" find
-- "delivery"; the body holds the document and its enrichment.
CREATE VIRTUAL TABLE IF NOT EXISTS corpus_fts USING fts5(
    corpus_id UNINDEXED,
    name,
    body,
    tokenize = 'porter'
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    # Two processes share the file: the workbench and the index builder. Wait
    # for a writer instead of failing the request that met it.
    conn.execute("PRAGMA busy_timeout = 5000")
    conn.execute("PRAGMA foreign_keys = ON")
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
        if _upgrade_corpus_vectors(conn):
            conn.executescript(SCHEMA)
        if _add_draft_column(conn):
            _mark_quick_notes(conn)
        _add_stop_columns(conn)
        _add_delivery_contact(conn)
        _add_employee_contact(conn)
        _add_outbound_columns(conn)
        _add_created_at(conn, "field_reports", "id, driver_id, msg")
        _add_created_at(conn, "customer_enquiries", "pk, msg")
        seed_all(conn)
        backfill_delivery_contacts(conn)
        backfill_employee_contacts(conn)
        backfill_stop_coordinates(conn)


def _has_note_column(conn: sqlite3.Connection) -> bool:
    return any(row["name"] == "note" for row in conn.execute("PRAGMA table_info(entries)"))


def _upgrade_corpus_vectors(conn: sqlite3.Connection) -> bool:
    """Rebuild the vector table if it predates the chunk text it quotes."""
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(corpus_vectors)")}
    if "text" in columns:
        return False
    conn.execute("DROP TABLE corpus_vectors")
    return True


def _add_draft_column(conn: sqlite3.Connection) -> bool:
    """Add the draft flag to a table created before it existed."""
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(entries)")]
    if "draft" in columns:
        return False
    conn.execute("ALTER TABLE entries ADD COLUMN draft INTEGER NOT NULL DEFAULT 0")
    return True


def _add_stop_columns(conn: sqlite3.Connection) -> None:
    """Add map coordinates and the outcome stamps to a stop table created
    before they existed."""
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(delivery_stops)")]
    for name in ("lat", "lng"):
        if name not in columns:
            conn.execute(f"ALTER TABLE delivery_stops ADD COLUMN {name} REAL")
    for name in ("delivered_at", "failed_at"):
        if name not in columns:
            conn.execute(f"ALTER TABLE delivery_stops ADD COLUMN {name} TEXT")


def _add_delivery_contact(conn: sqlite3.Connection) -> None:
    """Add the contact column, or tighten an older nullable one."""
    info = {row["name"]: row for row in conn.execute("PRAGMA table_info(deliveries)")}
    if "contact" not in info:
        conn.execute(
            "ALTER TABLE deliveries ADD COLUMN contact TEXT NOT NULL DEFAULT ''"
        )
    elif not info["contact"]["notnull"]:
        _rebuild_deliveries(conn)


def _add_employee_contact(conn: sqlite3.Connection) -> None:
    """Add the phone column to a staff table created before it existed."""
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(employees)")}
    if "contact" in columns:
        return
    conn.execute(
        "ALTER TABLE employees ADD COLUMN contact TEXT NOT NULL DEFAULT ''"
    )


def _add_created_at(conn: sqlite3.Connection, table: str, columns: str) -> None:
    """Stamp rows that arrived before the table kept an arrival time."""
    names = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
    if "created_at" in names:
        return
    conn.execute(f"ALTER TABLE {table} RENAME TO {table}_legacy")
    conn.executescript(SCHEMA)
    conn.execute(
        f"INSERT INTO {table} ({columns}, created_at)"
        f" SELECT {columns}, strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now')"
        f" FROM {table}_legacy"
    )
    conn.execute(f"DROP TABLE {table}_legacy")


def _add_outbound_columns(conn: sqlite3.Connection) -> None:
    """Bring the young messages table up to date: rebuild it while it is empty."""
    columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(outbound_messages)")
    }
    wanted = {"delivery_id", "contact", "created_at"}
    if wanted <= columns:
        return
    if conn.execute("SELECT 1 FROM outbound_messages LIMIT 1").fetchone() is None:
        conn.execute("DROP TABLE outbound_messages")
        conn.executescript(SCHEMA)
        return
    parents = {"delivery_id": "id", "contact": "contact"}
    for name in sorted(wanted - columns):
        reference = f" REFERENCES deliveries ({parents[name]})" if name in parents else ""
        conn.execute(f"ALTER TABLE outbound_messages ADD COLUMN {name} TEXT{reference}")


def _rebuild_deliveries(conn: sqlite3.Connection) -> None:
    """Rebuild the table so an existing contact column becomes required."""
    conn.executescript(
        """
        CREATE TABLE deliveries_new (
            id             TEXT PRIMARY KEY,
            address        TEXT NOT NULL,
            scheduled_date TEXT NOT NULL,
            contact        TEXT NOT NULL
        );
        INSERT INTO deliveries_new (id, address, scheduled_date, contact)
            SELECT id, address, scheduled_date, COALESCE(contact, '')
            FROM deliveries;
        DROP TABLE deliveries;
        ALTER TABLE deliveries_new RENAME TO deliveries;
        """
    )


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
