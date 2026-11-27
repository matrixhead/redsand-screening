"""Data access for entries. All SQL lives here; routes stay declarative."""

import json
from typing import Any

from .db import connect


def list_entries(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, note, data FROM entries ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [
        {"id": row["id"], "note": row["note"], "data": json.loads(row["data"])}
        for row in rows
    ]
