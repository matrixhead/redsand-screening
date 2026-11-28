"""Demo rows for the reference tables.

Each list is written only into a table that is still empty, so a fresh database
comes up with something to look at and a working one is never disturbed.
Run `python -m app.seed` to apply them without starting the server.
"""

import sqlite3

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

# The planned stops each run makes, in the order the driver works them.
# `position` is the stop number on that route; `eta` is local wall-clock.
# Coordinates are approximate building locations inside each city, enough to
# draw the run and pin the driver's last reported stop.
SEED_DELIVERY_STOPS = (
    ("4412", "R-01", "14 Mill Road, Leeds", "2026-11-28 09:30", 1, 53.8044, -1.5452),
    ("4413", "R-02", "8 Chapel Street, Leeds", "2026-11-28 11:15", 1, 53.7966, -1.5572),
    ("5521", "R-03", "27 Harbour Way, Hull", "2026-11-29 10:00", 1, 53.7412, -0.3290),
    ("6677", "R-04", "3 Station Approach, Hull", "2026-11-29 13:45", 1, 53.7496, -0.3420),
    ("3310", "R-05", "41 Beech Avenue, York", "2026-11-30 09:15", 1, 53.9654, -1.0946),
    ("7788", "R-05", "12 Queen Street, York", "2026-11-30 12:40", 2, 53.9538, -1.0795),
)

# Where each run stands right now: the status and the stop it is at.
SEED_ROUTE_STATUS = (
    ("R-01", "en_route", 1, "2026-11-28 09:22"),
    ("R-02", "delayed", 1, "2026-11-28 11:40"),
    ("R-03", "en_route", 1, "2026-11-29 09:55"),
    ("R-04", "en_route", 1, "2026-11-29 13:30"),
    ("R-05", "scheduled", 1, "2026-11-30 08:00"),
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


def seed_all(conn: sqlite3.Connection) -> None:
    """Fill whichever reference tables are still empty."""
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
        ):
            count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")


if __name__ == "__main__":
    main()
