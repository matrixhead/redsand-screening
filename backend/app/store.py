"""Data access for entries. All SQL lives here; routes stay declarative."""

import json
from datetime import datetime, timedelta, timezone
from typing import Any

from .db import connection

_COLUMNS = "id, data, draft"
_OUTBOUND_COLUMNS = "id, msg, sent, delivery_id, contact, created_at"
_ROUTE_MESSAGE_COLUMNS = "id, msg, sent, route_id, contact, created_at"


def _now() -> str:
    """The creation stamp: UTC, second precision, sortable as text."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _row_to_entry(row) -> dict[str, Any]:
    return {"id": row["id"], "data": json.loads(row["data"]), "draft": bool(row["draft"])}


def list_entries(limit: int = 100) -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            f"SELECT {_COLUMNS} FROM entries ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [_row_to_entry(row) for row in rows]


def list_deliveries() -> list[dict[str, Any]]:
    """The reference list, soonest first; the delivery number breaks ties."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT id, address, scheduled_date FROM deliveries"
            " ORDER BY scheduled_date, id"
        ).fetchall()
    return [dict(row) for row in rows]


def list_delivery_stops() -> list[dict[str, Any]]:
    """The planned stops, route by route in the order the driver works them."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT id, delivery_id, route_id, location, eta, position, lat, lng,"
            " delivered_at, failed_at"
            " FROM delivery_stops ORDER BY route_id, position"
        ).fetchall()
    return [dict(row) for row in rows]


def list_route_status() -> list[dict[str, Any]]:
    """Where each run stands now, route by route."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT route_id, status, current_position, updated_at"
            " FROM route_status ORDER BY route_id"
        ).fetchall()
    return [dict(row) for row in rows]


def _later(eta: str, minutes_late: int) -> str:
    """The same wall-clock ETA, pushed back by a delay."""
    try:
        moment = datetime.strptime(eta, "%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return eta
    return (moment + timedelta(minutes=minutes_late)).strftime("%Y-%m-%d %H:%M")


def delay_route(route_id: str, minutes_late: int) -> int | None:
    """Push every remaining stop on a run back by `minutes_late`.

    Returns how many stops moved, or None when the run is not on file. The run
    is marked delayed in the same write.
    """
    with connection() as conn:
        route = conn.execute(
            "SELECT 1 FROM routes WHERE route_id = ?", (route_id,)
        ).fetchone()
        if route is None:
            return None
        status = conn.execute(
            "SELECT current_position FROM route_status WHERE route_id = ?",
            (route_id,),
        ).fetchone()
        position = status["current_position"] if status else 0
        rows = conn.execute(
            "SELECT id, eta FROM delivery_stops"
            " WHERE route_id = ? AND position > ? ORDER BY position",
            (route_id, position),
        ).fetchall()
        for row in rows:
            conn.execute(
                "UPDATE delivery_stops SET eta = ? WHERE id = ?",
                (_later(row["eta"], minutes_late), row["id"]),
            )
        conn.execute(
            "UPDATE route_status SET status = 'delayed', updated_at = ?"
            " WHERE route_id = ?",
            (_now(), route_id),
        )
    return len(rows)


def _close_stop(delivery_id: str, column: str) -> dict[str, Any] | None:
    """Stamp a stop's outcome and move its run to that stop.

    The stamp is only written once, so re-processing the same report keeps the
    first time. The run moves forward to the stop, never backwards, and turns
    complete when that stop is the last one. Returns None when the delivery is
    not on a run.
    """
    with connection() as conn:
        stop = conn.execute(
            "SELECT id, route_id, position FROM delivery_stops"
            " WHERE delivery_id = ? ORDER BY position LIMIT 1",
            (delivery_id,),
        ).fetchone()
        if stop is None:
            return None

        stamp = _now()
        conn.execute(
            f"UPDATE delivery_stops SET {column} = COALESCE({column}, ?)"
            " WHERE id = ?",
            (stamp, stop["id"]),
        )
        stamped = conn.execute(
            f"SELECT {column} FROM delivery_stops WHERE id = ?", (stop["id"],)
        ).fetchone()[column]

        status = conn.execute(
            "SELECT status, current_position FROM route_status WHERE route_id = ?",
            (stop["route_id"],),
        ).fetchone()
        last = conn.execute(
            "SELECT MAX(position) AS position FROM delivery_stops WHERE route_id = ?",
            (stop["route_id"],),
        ).fetchone()
        current = status["current_position"] if status else 0
        position = max(stop["position"], current)
        at_end = last is not None and position >= last["position"]
        if at_end:
            next_status = "complete"
        elif status:
            next_status = status["status"]
        else:
            next_status = "en_route"

        if status is None:
            conn.execute(
                "INSERT INTO route_status"
                " (route_id, status, current_position, updated_at)"
                " VALUES (?, ?, ?, ?)",
                (stop["route_id"], next_status, position, stamp),
            )
        elif position > current or next_status != status["status"]:
            conn.execute(
                "UPDATE route_status SET status = ?, current_position = ?,"
                " updated_at = ? WHERE route_id = ?",
                (next_status, position, stamp, stop["route_id"]),
            )

    return {
        "delivery_id": delivery_id,
        "route_id": stop["route_id"],
        "position": position,
        "status": next_status,
        column: stamped,
    }


def mark_delivered(delivery_id: str) -> dict[str, Any] | None:
    """Mark a delivery's stop done and move its run to that stop."""
    return _close_stop(delivery_id, "delivered_at")


def mark_failed(delivery_id: str) -> dict[str, Any] | None:
    """Log a failed attempt on its stop and move the run to that stop."""
    return _close_stop(delivery_id, "failed_at")


def get_internal_corpus(corpus_id: int) -> dict[str, Any] | None:
    """One reference document, with the notes generated for search."""
    with connection() as conn:
        row = conn.execute(
            "SELECT c.id, c.name, c.corpus,"
            " e.summary, e.keywords, e.questions"
            " FROM internal_corpus c"
            " LEFT JOIN corpus_enrichment e ON e.corpus_id = c.id"
            " WHERE c.id = ?",
            (corpus_id,),
        ).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"],
        "name": row["name"],
        "corpus": row["corpus"],
        "summary": row["summary"] or "",
        "keywords": json.loads(row["keywords"] or "[]"),
        "questions": json.loads(row["questions"] or "[]"),
    }


def list_employees() -> list[dict[str, Any]]:
    """The staff list, grouped by role and then by name."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT id, name, designation, contact FROM employees"
            " ORDER BY designation, name"
        ).fetchall()
    return [dict(row) for row in rows]


def list_routes() -> list[dict[str, Any]]:
    """The run list, in route-number order."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT r.route_id, r.city, r.driver, e.contact FROM routes r"
            " LEFT JOIN employees e"
            " ON e.name = r.driver AND e.designation = 'Driver'"
            " ORDER BY r.route_id"
        ).fetchall()
    return [dict(row) for row in rows]


def list_driver_ids() -> list[str]:
    """The drivers as they read in the form, e.g. "Driver 1"."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT id FROM employees WHERE designation = 'Driver' ORDER BY id"
        ).fetchall()
    return [f"Driver {row['id']}" for row in rows]


def list_field_reports(limit: int = 100) -> list[dict[str, Any]]:
    """Raw field reports, newest first."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT id, driver_id, msg, created_at FROM field_reports"
            " ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def list_customer_enquiries(limit: int = 100) -> list[dict[str, Any]]:
    """Raw customer enquiries, newest first."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT pk, msg, created_at FROM customer_enquiries"
            " ORDER BY pk DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def list_outbound_messages(limit: int = 100) -> list[dict[str, Any]]:
    """Draft and sent messages for customers, newest first."""
    with connection() as conn:
        rows = conn.execute(
            f"SELECT {_OUTBOUND_COLUMNS} FROM outbound_messages"
            " ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_outbound_message(message_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            f"SELECT {_OUTBOUND_COLUMNS} FROM outbound_messages WHERE id = ?",
            (message_id,),
        ).fetchone()
    return dict(row) if row else None


def contact_on_file(contact: str) -> bool:
    """True when a delivery already holds this contact number."""
    with connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM deliveries WHERE contact = ?", (contact,)
        ).fetchone()
    return row is not None


def delivery_contact(delivery_id: str) -> str | None:
    """The contact number held for a delivery, or None when it is not on file."""
    with connection() as conn:
        row = conn.execute(
            "SELECT contact FROM deliveries WHERE id = ?", (delivery_id,)
        ).fetchone()
    return row["contact"] if row else None


def delivery_contacts(delivery_ids: list[str]) -> dict[str, str]:
    """Contact numbers for the deliveries that are on file, by delivery id."""
    if not delivery_ids:
        return {}
    placeholders = ", ".join("?" for _ in delivery_ids)
    with connection() as conn:
        rows = conn.execute(
            f"SELECT id, contact FROM deliveries WHERE id IN ({placeholders})",
            delivery_ids,
        ).fetchall()
    return {row["id"]: row["contact"] for row in rows}


def create_outbound_messages(
    rows: list[tuple[str, str, str]], sent: bool
) -> list[dict[str, Any]]:
    """Store many customer messages in one transaction.

    Each row is `(delivery_id, contact, msg)`. `sent` marks the whole set as
    already gone out, so a queue of drafts or a send lands in one write.
    """
    if not rows:
        return []
    stamp = _now()
    with connection() as conn:
        ids = []
        for delivery_id, contact, msg in rows:
            cursor = conn.execute(
                "INSERT INTO outbound_messages"
                " (msg, sent, delivery_id, contact, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (msg, 1 if sent else 0, delivery_id, contact, stamp),
            )
            ids.append(cursor.lastrowid)
        placeholders = ", ".join("?" for _ in ids)
        stored = conn.execute(
            f"SELECT {_OUTBOUND_COLUMNS} FROM outbound_messages"
            f" WHERE id IN ({placeholders}) ORDER BY id",
            ids,
        ).fetchall()
    return [dict(row) for row in stored]


def create_outbound_message(
    delivery_id: str, contact: str, msg: str
) -> dict[str, Any]:
    """Store a hand-written message as a draft. Returns the stored row."""
    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO outbound_messages (msg, delivery_id, contact, created_at)"
            " VALUES (?, ?, ?, ?)",
            (msg, delivery_id, contact, _now()),
        )
        message_id = cursor.lastrowid
    return get_outbound_message(message_id)


def update_outbound_message(
    message_id: int, changes: dict[str, Any]
) -> dict[str, Any] | None:
    """Apply editable fields to a draft message. Returns None when it is gone."""
    if changes:
        assignments = ", ".join(f"{name} = ?" for name in changes)
        with connection() as conn:
            conn.execute(
                f"UPDATE outbound_messages SET {assignments} WHERE id = ?",
                (*changes.values(), message_id),
            )
    return get_outbound_message(message_id)


def list_route_messages(limit: int = 100) -> list[dict[str, Any]]:
    """Draft and sent messages for drivers, newest first."""
    with connection() as conn:
        rows = conn.execute(
            f"SELECT {_ROUTE_MESSAGE_COLUMNS} FROM route_messages"
            " ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_route_message(message_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            f"SELECT {_ROUTE_MESSAGE_COLUMNS} FROM route_messages WHERE id = ?",
            (message_id,),
        ).fetchone()
    return dict(row) if row else None


def route_on_file(route_id: str) -> bool:
    """True when the run is already on file."""
    with connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM routes WHERE route_id = ?", (route_id,)
        ).fetchone()
    return row is not None


def route_driver_contact(route_id: str) -> str | None:
    """The driver's work number for a run, when both are on file."""
    with connection() as conn:
        row = conn.execute(
            "SELECT e.contact FROM routes r"
            " JOIN employees e"
            " ON e.name = r.driver AND e.designation = 'Driver'"
            " WHERE r.route_id = ?",
            (route_id,),
        ).fetchone()
    return row["contact"] if row else None


def staff_contact_on_file(contact: str) -> bool:
    """True when a colleague already holds this contact number."""
    with connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM employees WHERE contact = ?", (contact,)
        ).fetchone()
    return row is not None


def create_route_message(
    route_id: str, contact: str, msg: str
) -> dict[str, Any]:
    """Store a hand-written driver message as a draft. Returns the stored row."""
    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO route_messages (msg, route_id, contact, created_at)"
            " VALUES (?, ?, ?, ?)",
            (msg, route_id, contact, _now()),
        )
        message_id = cursor.lastrowid
    return get_route_message(message_id)


def update_route_message(
    message_id: int, changes: dict[str, Any]
) -> dict[str, Any] | None:
    """Apply editable fields to a draft driver message."""
    if changes:
        assignments = ", ".join(f"{name} = ?" for name in changes)
        with connection() as conn:
            conn.execute(
                f"UPDATE route_messages SET {assignments} WHERE id = ?",
                (*changes.values(), message_id),
            )
    return get_route_message(message_id)


def delete_field_report(report_id: int) -> bool:
    """Remove a raw report once it has been turned into an entry."""
    with connection() as conn:
        cursor = conn.execute(
            "DELETE FROM field_reports WHERE id = ?", (report_id,)
        )
    return cursor.rowcount > 0


def delete_customer_enquiry(pk: int) -> bool:
    """Remove a raw enquiry once it has been turned into an entry."""
    with connection() as conn:
        cursor = conn.execute(
            "DELETE FROM customer_enquiries WHERE pk = ?", (pk,)
        )
    return cursor.rowcount > 0


def get_entry(entry_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM entries WHERE id = ?", (entry_id,)
        ).fetchone()
    return _row_to_entry(row) if row else None


def create_entry(data: dict[str, Any], draft: bool = False) -> dict[str, Any]:
    # The stamp is the server's, whatever the caller sent.
    data = {**data, "created_at": _now()}
    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO entries (data, draft) VALUES (?, ?)",
            (json.dumps(data), 1 if draft else 0),
        )
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM entries WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_entry(row)


def update_entry(entry_id: int, data: dict[str, Any] | None) -> dict[str, Any] | None:
    """Replace the record. Returns None when the entry does not exist."""
    if data is not None:
        with connection() as conn:
            # `data` is replaced wholesale, so the first stamp is carried over.
            # A row saved before stamps existed stays without one.
            row = conn.execute(
                "SELECT data FROM entries WHERE id = ?", (entry_id,)
            ).fetchone()
            data = {**data}
            stamp = json.loads(row["data"]).get("created_at") if row else None
            if stamp:
                data["created_at"] = stamp
            else:
                data.pop("created_at", None)
            # Saving the form is the last edit: a draft becomes a final entry.
            conn.execute(
                "UPDATE entries SET data = ?, draft = 0 WHERE id = ?",
                (json.dumps(data), entry_id),
            )
    return get_entry(entry_id)
