"""One database per browser.

The workbench is shown to several people at once, so each browser gets its own
copy of the seeded data. A copy is cheap -- the reference tables, the corpus
vectors and the seed set together are one small file -- and it means nothing a
visitor does can land in the middle of someone else's walkthrough: no shared
form state, and a reset only ever rolls back the person who asked for it.

The shared database is the source. On startup it is snapshotted into a
template and the working tables on that copy are put back to the seed set;
every session is then a plain file copy of the template. A restart clears all
sessions, so the first visit always meets the same starting point.
"""

import os
import re
import secrets
import shutil
import sqlite3
import threading
from pathlib import Path

from .db import connection, db_path, use_path
from .seed import seed_all

SESSION_COOKIE = "swiftroute-session"
# The UI names its session explicitly, so a page that fires several calls at
# once still lands in one copy instead of minting one per call.
SESSION_HEADER = "x-session"

# How many copies to keep in a long-running container. One is 2-3 MB.
CAP = 30

_SHARED = Path(db_path())
SESSION_DIR = _SHARED.parent / "sessions"
TEMPLATE = SESSION_DIR / "_template.db"

_ID = re.compile(r"^[0-9a-f]{32}$")

# One copy at a time: two first-load calls must not write the same file at once.
_creating = threading.Lock()

# The tables the operator writes through the app. Reference data is not here.
_WORKING_TABLES = (
    "entries",
    "outbound_messages",
    "route_messages",
    "field_reports",
    "customer_enquiries",
    "delivery_stops",
    "route_status",
)

# The tables whose ids the demo script relies on, so they start from one again.
_COUNTED_TABLES = (
    "entries",
    "outbound_messages",
    "route_messages",
    "field_reports",
    "customer_enquiries",
)


def path_for(session_id: str) -> Path:
    return SESSION_DIR / f"{session_id}.db"


def normalise(session_id: str | None) -> str | None:
    """The id if it is one of ours, so a stray value never becomes a path."""
    return session_id if session_id and _ID.fullmatch(session_id) else None


def build_template() -> None:
    """Snapshot the shared database, then put the working rows back to seed.

    `VACUUM INTO` gives a clean, compact copy with no WAL beside it, and the
    reseed on the copy keeps the reference data and the corpus vectors.
    """
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    staged = TEMPLATE.with_name("_template.tmp")
    for path in (staged, TEMPLATE):
        path.unlink(missing_ok=True)

    source = sqlite3.connect(db_path())
    try:
        source.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        source.execute("VACUUM INTO ?", (str(staged),))
    finally:
        source.close()

    with use_path(str(staged)), connection() as conn:
        reseed(conn)

    os.replace(staged, TEMPLATE)


def ensure(session_id: str | None) -> str:
    """The copy for this browser, created from the template if it is new."""
    if session_id is None:
        session_id = secrets.token_hex(16)
    target = path_for(session_id)
    if target.is_file():
        return session_id
    with _creating:
        # A page fires several calls at once; only the first one copies.
        if not target.is_file():
            SESSION_DIR.mkdir(parents=True, exist_ok=True)
            _prune()
            _install(target)
    return session_id


def reset(session_id: str) -> dict[str, int]:
    """Put one browser's copy back to the seed set, and nobody else's."""
    with _creating:
        _install(path_for(session_id))
    with use_path(str(path_for(session_id))), connection() as conn:
        return {
            table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            for table in _WORKING_TABLES
        }


def _install(target: Path) -> None:
    """Replace a copy with a fresh one, in one step for anyone reading it."""
    staged = target.with_name(f".{target.name}.tmp")
    shutil.copyfile(TEMPLATE, staged)
    # A WAL beside the old file would not belong to the new one.
    for suffix in ("-wal", "-shm"):
        Path(f"{target}{suffix}").unlink(missing_ok=True)
    os.replace(staged, target)


def wipe() -> None:
    """A restart starts everyone clean, the same rule as a fresh demo."""
    if not SESSION_DIR.is_dir():
        return
    for path in SESSION_DIR.iterdir():
        if path.is_file():
            path.unlink(missing_ok=True)


def _prune() -> None:
    """Keep the newest copies; a container that runs for weeks must not fill up."""
    copies = sorted(
        (p for p in SESSION_DIR.glob("*.db") if p.name != TEMPLATE.name),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for path in copies[CAP:]:
        for suffix in ("", "-wal", "-shm"):
            Path(f"{path}{suffix}").unlink(missing_ok=True)


def reseed(conn: sqlite3.Connection) -> dict[str, int]:
    """Clear the working tables and put the seed set back.

    The reference tables and the corpus index are left alone, so this needs no
    embedder and never touches the document vectors.
    """
    for table in _WORKING_TABLES:
        conn.execute(f"DELETE FROM {table}")
    conn.execute(
        f"DELETE FROM sqlite_sequence WHERE name IN"
        f" ({', '.join('?' for _ in _COUNTED_TABLES)})",
        _COUNTED_TABLES,
    )
    # Every emptied table is one the seed fills, so this restores it whole.
    seed_all(conn)
    return {
        table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        for table in _WORKING_TABLES
    }
