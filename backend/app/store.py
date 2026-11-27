"""Data access for entries. All SQL lives here; routes stay declarative."""

import json
from typing import Any

from .db import connection

_COLUMNS = "id, data"


def _row_to_entry(row) -> dict[str, Any]:
    return {"id": row["id"], "data": json.loads(row["data"])}


def list_entries(limit: int = 100) -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            f"SELECT {_COLUMNS} FROM entries ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [_row_to_entry(row) for row in rows]


def get_entry(entry_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM entries WHERE id = ?", (entry_id,)
        ).fetchone()
    return _row_to_entry(row) if row else None


def create_entry(data: dict[str, Any]) -> dict[str, Any]:
    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO entries (data) VALUES (?)", (json.dumps(data),)
        )
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM entries WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_entry(row)


def update_entry(entry_id: int, data: dict[str, Any] | None) -> dict[str, Any] | None:
    """Replace the record. Returns None when the entry does not exist."""
    if data is not None:
        with connection() as conn:
            conn.execute(
                "UPDATE entries SET data = ? WHERE id = ?",
                (json.dumps(data), entry_id),
            )
    return get_entry(entry_id)
