"""Data access for entries. All SQL lives here; routes stay declarative."""

import json
from typing import Any

from .db import connection

_COLUMNS = "id, note, data"


def _row_to_entry(row) -> dict[str, Any]:
    return {"id": row["id"], "note": row["note"], "data": json.loads(row["data"])}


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


def create_entry(note: str | None, data: dict[str, Any]) -> dict[str, Any]:
    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO entries (note, data) VALUES (?, ?)",
            (note, json.dumps(data)),
        )
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM entries WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_entry(row)


def update_entry(entry_id: int, fields: dict[str, Any]) -> dict[str, Any] | None:
    """Update only the given fields. Returns None when the entry does not exist."""
    values: list[Any] = []
    assignments: list[str] = []
    for column in ("note", "data"):
        if column in fields:
            value = fields[column]
            assignments.append(f"{column} = ?")
            values.append(json.dumps(value) if column == "data" else value)

    if assignments:
        with connection() as conn:
            conn.execute(
                f"UPDATE entries SET {', '.join(assignments)} WHERE id = ?",
                (*values, entry_id),
            )
    return get_entry(entry_id)
