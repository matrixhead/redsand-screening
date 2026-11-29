"""Demo rows for the reference tables.

Each list is written only into a table that is still empty, so a fresh database
comes up with something to look at and a working one is never disturbed.
Run `python -m app.seed` to apply them without starting the server.
"""

import sqlite3

# The deliveries, their planned stops and the live run statuses are generated
# demo data: 500 stops on real streets across the three cities, baked into
# `demo_routes` so the workbench never needs the network.
from .demo_routes import (
    SEED_DELIVERIES,
    SEED_DELIVERY_STOPS,
    SEED_ROUTE_STATUS,
)

# Fifteen staff, five of them drivers.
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

# Five fixed runs across the three cities, one driver each.
SEED_ROUTES = (
    ("R-01", "Leeds", "Daniel Okafor"),
    ("R-02", "Leeds", "Priya Nair"),
    ("R-03", "Hull", "Tomasz Kowalski"),
    ("R-04", "Hull", "Aisha Rahman"),
    ("R-05", "York", "Liam Brennan"),
)

# Raw driver reports, as they come in over the radio or by text.
# The driver ids are the five Driver rows in SEED_EMPLOYEES.
SEED_FIELD_REPORTS = (
    (1, "Delivery 4412 done, signed for by the receptionist."),
    (2, "Delivery 4413 failed, nobody at 8 Chapel Street. Card left."),
    (3, "5521 delivered to the back door as agreed."),
    (1, "On my way to 6677, running about twenty minutes late."),
    (4, "Van has a flat, waiting on the fitter at the Hull depot."),
    (2, "4413 retry done, parcel handed over."),
    (5, "7788 done, left with the neighbour at number 14."),
    (3, "Traffic on the A63, route 03 behind by half an hour."),
)

# Raw customer enquiries, worded the way people actually write them.
SEED_CUSTOMER_ENQUIRIES = (
    ("Where is my delivery 5521? It was due on Sunday and I still have nothing.",),
    ("Please can delivery 4412 come after 5pm, I am at work all day.",),
    ("My parcel was meant for 41 Beech Avenue but the driver went next door.",),
    ("Can you tell me what time delivery 7788 is due today?",),
    ("I want to move my delivery 6677 to next Monday instead.",),
    ("The driver left a card but there is no number on it. What now?",),
    ("Is it possible to add a second box to my order for 3310?",),
    ("Nobody has called me back about the damaged item from delivery 4413.",),
)


# Messages queued for customers, tied to a delivery that is already on file.
# `sent` is 1 once it has gone out, 0 while the office still has it queued.
SEED_OUTBOUND_MESSAGES = (
    (
        "5521",
        "Good morning — your parcel is out for delivery today, between 10am and 12pm.",
        1,
    ),
    (
        "4412",
        "We have your note about a later drop-off. Your driver will aim for after 5pm.",
        0,
    ),
    (
        "7788",
        "Your delivery is running about 30 minutes behind. Sorry for the wait.",
        0,
    ),
)


def _contact(n: int) -> str:
    """A demo contact number from the block reserved for fiction."""
    return f"07700 9{n:05d}"


def backfill_delivery_contacts(conn: sqlite3.Connection) -> None:
    """Give a contact number to deliveries seeded before the column existed."""
    rows = conn.execute(
        "SELECT id FROM deliveries WHERE contact IS NULL OR contact = '' ORDER BY rowid"
    ).fetchall()
    conn.executemany(
        "UPDATE deliveries SET contact = ? WHERE id = ?",
        [(_contact(i), row["id"]) for i, row in enumerate(rows)],
    )


def seed_all(conn: sqlite3.Connection) -> None:
    """Fill whichever reference tables are still empty."""
    if conn.execute("SELECT 1 FROM deliveries LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO deliveries (id, address, scheduled_date, contact)"
            " VALUES (?, ?, ?, ?)",
            [
                (delivery_id, address, scheduled_date, _contact(i))
                for i, (delivery_id, address, scheduled_date) in enumerate(
                    SEED_DELIVERIES
                )
            ],
        )
    if conn.execute("SELECT 1 FROM employees LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO employees (name, designation) VALUES (?, ?)",
            SEED_EMPLOYEES,
        )
    if conn.execute("SELECT 1 FROM routes LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO routes (route_id, city, driver) VALUES (?, ?, ?)",
            SEED_ROUTES,
        )
    if conn.execute("SELECT 1 FROM delivery_stops LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO delivery_stops"
            " (delivery_id, route_id, location, eta, position, lat, lng)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            SEED_DELIVERY_STOPS,
        )
    if conn.execute("SELECT 1 FROM route_status LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO route_status"
            " (route_id, status, current_position, updated_at) VALUES (?, ?, ?, ?)",
            SEED_ROUTE_STATUS,
        )
    if conn.execute("SELECT 1 FROM field_reports LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO field_reports (driver_id, msg) VALUES (?, ?)",
            SEED_FIELD_REPORTS,
        )
    if conn.execute("SELECT 1 FROM customer_enquiries LIMIT 1").fetchone() is None:
        conn.executemany(
            "INSERT INTO customer_enquiries (msg) VALUES (?)",
            SEED_CUSTOMER_ENQUIRIES,
        )
    if conn.execute("SELECT 1 FROM outbound_messages LIMIT 1").fetchone() is None:
        # The contact is copied from the delivery, so the two keys agree.
        contacts = {
            row["id"]: row["contact"]
            for row in conn.execute("SELECT id, contact FROM deliveries")
        }
        conn.executemany(
            "INSERT INTO outbound_messages (msg, sent, delivery_id, contact)"
            " VALUES (?, ?, ?, ?)",
            [
                (msg, sent, delivery_id, contacts[delivery_id])
                for delivery_id, msg, sent in SEED_OUTBOUND_MESSAGES
                if delivery_id in contacts
            ],
        )


def backfill_stop_coordinates(conn: sqlite3.Connection) -> None:
    """Give map coordinates to stops stored before the map existed."""
    for stop in SEED_DELIVERY_STOPS:
        delivery_id, lat, lng = stop[0], stop[5], stop[6]
        conn.execute(
            "UPDATE delivery_stops SET lat = ?, lng = ?"
            " WHERE delivery_id = ? AND (lat IS NULL OR lng IS NULL)",
            (lat, lng, delivery_id),
        )


def main() -> None:
    """Create the schema, seed empty tables, and report row counts."""
    from .db import connection, init_db

    init_db()
    with connection() as conn:
        for table in (
            "deliveries",
            "delivery_stops",
            "employees",
            "routes",
            "route_status",
            "field_reports",
            "customer_enquiries",
            "outbound_messages",
        ):
            count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")


if __name__ == "__main__":
    main()
