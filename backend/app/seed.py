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


def main() -> None:
    """Create the schema, seed empty tables, and report row counts."""
    from .db import connection, init_db

    init_db()
    with connection() as conn:
        for table in ("deliveries", "employees", "routes"):
            count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")


if __name__ == "__main__":
    main()
