"""Demo rows for the reference tables.

Each list is written only into a table that is still empty, so a fresh database
comes up with something to look at and a working one is never disturbed.
Run `python -m app.seed` to apply them without starting the server.
"""

import json
import re
import sqlite3
from datetime import datetime, timedelta, timezone

# The deliveries, their planned stops and the live run statuses are generated
# demo data: 500 stops on real streets across the three cities, baked into
# `demo_routes` so the workbench never needs the network.
from .demo_routes import (
    SEED_DELIVERIES,
    SEED_DELIVERY_STOPS,
    SEED_ROUTE_STATUS,
)
from .corpus_docs import DOCS as SEED_CORPUS
from .corpus_enrichment import ENRICHMENT

# Fifteen staff, five of them drivers, each with a work number.
SEED_EMPLOYEES = (
    ("Daniel Okafor", "Driver", "07700 800001"),
    ("Priya Nair", "Driver", "07700 800002"),
    ("Tomasz Kowalski", "Driver", "07700 800003"),
    ("Aisha Rahman", "Driver", "07700 800004"),
    ("Liam Brennan", "Driver", "07700 800005"),
    ("Grace Whitfield", "Dispatcher", "07700 800006"),
    ("Marcus Ellery", "Dispatcher", "07700 800007"),
    ("Sofia Romano", "Customer Service", "07700 800008"),
    ("Ben Alderley", "Customer Service", "07700 800009"),
    ("Hana Suzuki", "Operations Manager", "07700 800010"),
    ("Owen Prichard", "Warehouse Operative", "07700 800011"),
    ("Nadia Farouk", "Warehouse Operative", "07700 800012"),
    ("Callum Reidy", "Fleet Coordinator", "07700 800013"),
    ("Elena Petrova", "Billing Clerk", "07700 800014"),
    ("Jonah Mensah", "Depot Supervisor", "07700 800015"),
)

# Five fixed runs across the three cities, one driver each.
SEED_ROUTES = (
    ("R-01", "Leeds", "Daniel Okafor"),
    ("R-02", "Leeds", "Priya Nair"),
    ("R-03", "Hull", "Tomasz Kowalski"),
    ("R-04", "Hull", "Aisha Rahman"),
    ("R-05", "York", "Liam Brennan"),
)

# One raw driver report for each report type the workbench can turn into a
# record: completed, failed, delayed and query. Each delivery belongs to the
# reporting driver's own run. The driver ids are the five Driver rows in
# SEED_EMPLOYEES.
SEED_FIELD_REPORTS = (
    (1, "Delivery dl-9534 done, signed for by the receptionist."),
    (2, "Delivery dl-6818 failed, nobody at 59 St Matthew's Street. Card left."),
    (3, "Running about 20 minutes late, still on my way to dl-9931."),
    (4, "Nobody is answering at dl-8334 and there is no safe place on the order. Do I card it?"),
)

# One customer enquiry for each ticket type: a late delivery and a cancellation.
SEED_CUSTOMER_ENQUIRIES = (
    ("My delivery dl-1475 still has not arrived. Where is it?",),
    ("Please cancel delivery dl-5207 before it goes out, we no longer need it.",),
)


# The app writes its messages from these templates (frontend/src/notify.js and
# the message actions), so both outbound lists show what the flows really send
# rather than invented demo copy. `sent` is 1 once a message has gone out.
DELAYED_MESSAGE = (
    "Hi, your delivery {delivery_id} is now expected around {new_time}. "
    "We are sorry for the wait."
)
COMPLETED_MESSAGE = "Hi, your delivery {delivery_id} has been delivered. Thank you."
UNSUCCESSFUL_MESSAGE = (
    "Hi, we tried to deliver {delivery_id} today but could not complete it. "
    "We are sorry we missed you."
)
ASK_DRIVER_MESSAGE = (
    "Hi, the customer for delivery {delivery_id} has asked where it is. "
    "Could you check on it?"
)
CANCEL_MESSAGE = (
    "Hi, the customer for delivery {delivery_id} has cancelled it. "
    "Please do not deliver it."
)
# The operator types the answer to a query; this one comes from the office
# guides on carding and safe places.
QUERY_ANSWER = (
    "Yes, card it. Wait two minutes, ring or knock, and try the contact number "
    "first. With no safe place, leave the calling card with the reattempt date "
    "and scan the parcel as attempted."
)

# Earlier runs the demo already handled: a driver 15 minutes late on R-04, and
# a completed and a failed stop on R-03. The inbox items below are still
# waiting, so their deliveries are left out of this history.
DELAY_ROUTE = "R-04"
DELAY_MINUTES = 15
DELAY_CUSTOMERS = 3
COMPLETED_DELIVERY = "dl-3298"
UNSUCCESSFUL_DELIVERY = "dl-8602"
ASKED_DELIVERY = "dl-6463"
CANCELLED_DELIVERY = "dl-6566"


def seed_messages(conn: sqlite3.Connection) -> None:
    """Write both outbound lists the way the app's flows write them.

    A reported delay messages the customers still ahead on that run at their
    shifted times; a completed and a failed stop message one customer each;
    and a late, a cancelled and a querying delivery each produce one driver
    message. Each list is filled only while it is still empty.
    """
    # The demo ran a little while ago, so the stamps spread back from now.
    now = datetime.now(timezone.utc)

    def stamp(minutes_ago: int) -> str:
        return (now - timedelta(minutes=minutes_ago)).isoformat(timespec="seconds")

    # Anything the inbox is still working on gets its messages from the flow.
    pending = {
        code
        for _, note in SEED_FIELD_REPORTS
        for code in re.findall(r"dl-\d{4}", note)
    } | {
        code
        for (note,) in SEED_CUSTOMER_ENQUIRIES
        for code in re.findall(r"dl-\d{4}", note)
    }

    contacts = {
        row["id"]: row["contact"]
        for row in conn.execute("SELECT id, contact FROM deliveries")
    }
    if conn.execute("SELECT 1 FROM outbound_messages LIMIT 1").fetchone() is None:
        customer = [
            (
                COMPLETED_MESSAGE.format(delivery_id=COMPLETED_DELIVERY),
                1,
                COMPLETED_DELIVERY,
                45,
            ),
            (
                UNSUCCESSFUL_MESSAGE.format(delivery_id=UNSUCCESSFUL_DELIVERY),
                0,
                UNSUCCESSFUL_DELIVERY,
                38,
            ),
        ]
        stops = conn.execute(
            "SELECT s.delivery_id, s.eta FROM delivery_stops s"
            " JOIN route_status rs ON rs.route_id = s.route_id"
            " WHERE s.route_id = ? AND s.position > rs.current_position"
            " ORDER BY s.position",
            (DELAY_ROUTE,),
        ).fetchall()
        added = 0
        for stop in stops:
            if added >= DELAY_CUSTOMERS:
                break
            if stop["delivery_id"] in pending:
                continue
            new_time = datetime.fromisoformat(stop["eta"]) + timedelta(
                minutes=DELAY_MINUTES
            )
            customer.append(
                (
                    DELAYED_MESSAGE.format(
                        delivery_id=stop["delivery_id"],
                        new_time=new_time.strftime("%H:%M"),
                    ),
                    1,
                    stop["delivery_id"],
                    22,
                )
            )
            added += 1
        conn.executemany(
            "INSERT INTO outbound_messages"
            " (msg, sent, delivery_id, contact, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            [
                (msg, sent, delivery_id, contacts[delivery_id], stamp(age))
                for msg, sent, delivery_id, age in customer
            ],
        )
    if conn.execute("SELECT 1 FROM route_messages LIMIT 1").fetchone() is None:
        staff = {
            row["route_id"]: row["contact"]
            for row in conn.execute(
                "SELECT r.route_id, e.contact FROM routes r"
                " JOIN employees e"
                " ON e.name = r.driver AND e.designation = 'Driver'"
            )
        }
        driver = [
            (ASK_DRIVER_MESSAGE.format(delivery_id=ASKED_DELIVERY), 1, "R-04", 12),
            (CANCEL_MESSAGE.format(delivery_id=CANCELLED_DELIVERY), 0, "R-05", 6),
            (QUERY_ANSWER, 1, "R-01", 2),
        ]
        conn.executemany(
            "INSERT INTO route_messages"
            " (msg, sent, route_id, contact, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            [
                (msg, sent, route_id, staff[route_id], stamp(age))
                for msg, sent, route_id, age in driver
            ],
        )


def _contact(n: int) -> str:
    """A demo contact number from the block reserved for fiction."""
    return f"07700 9{n:05d}"


def _staff_contact(n: int) -> str:
    """A work number for a colleague, from its own fictional block."""
    return f"07700 8{n:05d}"


def backfill_employee_contacts(conn: sqlite3.Connection) -> None:
    """Give a work number to staff seeded before the column existed."""
    rows = conn.execute(
        "SELECT id FROM employees WHERE contact IS NULL OR contact = '' ORDER BY id"
    ).fetchall()
    conn.executemany(
        "UPDATE employees SET contact = ? WHERE id = ?",
        [(_staff_contact(row["id"]), row["id"]) for row in rows],
    )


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
    seed_corpus(conn)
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
            "INSERT INTO employees (name, designation, contact) VALUES (?, ?, ?)",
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
    seed_messages(conn)


def seed_corpus(conn: sqlite3.Connection) -> None:
    """Install the reference documents and their search notes, once."""
    conn.executemany(
        "INSERT OR IGNORE INTO internal_corpus (id, name, corpus) VALUES (?, ?, ?)",
        SEED_CORPUS,
    )
    conn.executemany(
        "INSERT OR REPLACE INTO corpus_enrichment"
        " (corpus_id, summary, keywords, questions) VALUES (?, ?, ?, ?)",
        [
            (
                corpus_id,
                row["summary"],
                json.dumps(row["keywords"]),
                json.dumps(row["questions"]),
            )
            for corpus_id, row in ENRICHMENT.items()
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
            "route_messages",
            "internal_corpus",
            "corpus_enrichment",
            "corpus_vectors",
        ):
            count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")


if __name__ == "__main__":
    main()
