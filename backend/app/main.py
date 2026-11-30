from contextlib import asynccontextmanager
import os
from pathlib import Path
import threading
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import db, demo, sessions, store
from .models import (
    CorpusDocument,
    CorpusHit,
    CustomerEnquiry,
    Delivery,
    DeliveryDelivered,
    DeliveryFailed,
    DeliveryStop,
    Employee,
    Entry,
    EntryCreate,
    EntryData,
    EntryUpdate,
    FieldReport,
    OutboundMessage,
    OutboundMessageBulkCreate,
    OutboundMessageCreate,
    OutboundMessageUpdate,
    PrefillNote,
    RewriteMessage,
    Route,
    RouteDelay,
    RouteDelayResult,
    RouteMessage,
    RouteMessageCreate,
    RouteMessageUpdate,
    RouteStatus,
)
from .prefill import configure, prefill, warmup
from .rewrite import rewrite
from .search import search as search_corpus


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    # Every browser works in its own copy, so a restart clears them all and
    # rebuilds the template from the shared database.
    sessions.wipe()
    sessions.build_template()
    # The form only accepts these names, so the assistant only answers with them.
    configure({"driver": store.list_driver_ids()})
    # Compile the schema into a grammar now, not on the operator's first click.
    threading.Thread(target=warmup, daemon=True).start()
    yield


app = FastAPI(title="SwiftRoute Intake Workbench", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# The demo is a per-browser switch, carried by the UI on each call.
DEMO_HEADER = "x-demo"


@app.middleware("http")
async def browser_session(request: Request, call_next):
    """Point every API call at its browser's own copy of the data.

    The UI names its session in a header, with a cookie as the fallback for
    direct callers; one that names neither gets a fresh copy minted before the
    route runs. Health probes and the static UI have no data use, so they stay
    on the shared file rather than minting a copy each time.
    """
    path = request.url.path
    if request.method == "OPTIONS" or not path.startswith("/api/"):
        return await call_next(request)
    if path == "/api/health":
        return await call_next(request)

    named = sessions.normalise(request.headers.get(sessions.SESSION_HEADER))
    session_id = named or sessions.normalise(
        request.cookies.get(sessions.SESSION_COOKIE)
    )
    session_id = sessions.ensure(session_id)
    request.state.session_id = session_id

    with db.use_path(str(sessions.path_for(session_id))):
        demo_token = demo.use(request.headers.get(DEMO_HEADER) == "1")
        try:
            response = await call_next(request)
        finally:
            demo.clear(demo_token)

    # A browser that names its own session needs no cookie.
    if not named and request.cookies.get(sessions.SESSION_COOKIE) != session_id:
        response.set_cookie(
            sessions.SESSION_COOKIE,
            session_id,
            max_age=60 * 60 * 24,
            samesite="lax",
            path="/",
        )
    return response


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/demo")
def demo_state() -> dict[str, Any]:
    """Whether this browser's demo is on, and the seed the assistant is pinned to."""
    return demo.state()


@app.post("/api/demo/start")
def demo_start(request: Request, reset: bool = Query(True)) -> dict[str, Any]:
    """Start the demo for this browser. A restart also reseeds its own copy."""
    state: dict[str, Any] = {"on": True, "seed": demo.SEED}
    if reset:
        state["rows"] = sessions.reset(request.state.session_id)
    return state


@app.get("/api/internal-corpus/search", response_model=list[CorpusHit])
def find_internal_corpus(
    q: str = Query(min_length=1, max_length=200),
    limit: int = Query(5, ge=1, le=20),
) -> list[dict[str, Any]]:
    """Find the reference documents that best answer a question."""
    return search_corpus(q, limit)


@app.get("/api/internal-corpus/{corpus_id}", response_model=CorpusDocument)
def read_internal_corpus(corpus_id: int) -> dict[str, Any]:
    """The whole document, so it can be read before it is quoted."""
    document = store.get_internal_corpus(corpus_id)
    if document is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such document")
    return document


@app.get("/api/schema/entry-data")
def entry_data_schema() -> dict[str, Any]:
    """JSON Schema for the `data` field, generated from EntryData.

    The driver field is a fixed list in the UI, so the schema carries the
    drivers, labelled "Driver 3" and so on, as its enum.
    """
    schema = EntryData.model_json_schema()
    field_update = schema.get("$defs", {}).get("FieldUpdate") or {}
    driver = (field_update.get("properties") or {}).get("driver")
    if driver is not None:
        driver.pop("anyOf", None)
        driver["type"] = "string"
        driver["enum"] = store.list_driver_ids()
    return schema


@app.post("/api/prefill")
def prefill_note(payload: PrefillNote) -> dict[str, Any]:
    """Propose `data` values for a note. A proposal only: nothing is saved."""
    return {"data": prefill(payload.note, payload.kind, payload.record)}


@app.post("/api/rewrite")
def rewrite_message(payload: RewriteMessage) -> dict[str, str]:
    """Put a customer message into professional English. Nothing is saved."""
    text = rewrite(payload.msg, payload.instruction)
    if text is None:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "Rewrite assistant is unavailable"
        )
    return {"msg": text}


@app.get("/api/entries", response_model=list[Entry])
def list_entries(limit: int = Query(100, ge=1, le=500)) -> list[Entry]:
    return [Entry(**row) for row in store.list_entries(limit)]


@app.get("/api/deliveries", response_model=list[Delivery])
def list_deliveries() -> list[Delivery]:
    """The reference list the office already holds. Read-only for now."""
    return [Delivery(**row) for row in store.list_deliveries()]


@app.get("/api/delivery-stops", response_model=list[DeliveryStop])
def list_delivery_stops() -> list[DeliveryStop]:
    """The planned stops for each run, route by route. Read-only for now."""
    return [DeliveryStop(**row) for row in store.list_delivery_stops()]


@app.post("/api/deliveries/{delivery_id}/delivered", response_model=DeliveryDelivered)
def mark_delivery_delivered(delivery_id: str) -> DeliveryDelivered:
    """Mark a delivery's stop done and move its run to that stop."""
    result = store.mark_delivered(delivery_id)
    if result is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Delivery is not on a run"
        )
    return DeliveryDelivered(**result)


@app.post("/api/deliveries/{delivery_id}/failed", response_model=DeliveryFailed)
def mark_delivery_failed(delivery_id: str) -> DeliveryFailed:
    """Log a failed attempt on the delivery's stop and move its run there."""
    result = store.mark_failed(delivery_id)
    if result is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Delivery is not on a run"
        )
    return DeliveryFailed(**result)


@app.get("/api/employees", response_model=list[Employee])
def list_employees() -> list[Employee]:
    """The staff list the office already holds. Read-only for now."""
    return [Employee(**row) for row in store.list_employees()]


@app.get("/api/routes", response_model=list[Route])
def list_routes() -> list[Route]:
    """The run list the office already holds. Read-only for now."""
    return [Route(**row) for row in store.list_routes()]


@app.get("/api/route-status", response_model=list[RouteStatus])
def list_route_status() -> list[RouteStatus]:
    """Where each run stands right now. Read-only for now."""
    return [RouteStatus(**row) for row in store.list_route_status()]


@app.post("/api/routes/{route_id}/delay", response_model=RouteDelayResult)
def delay_route(route_id: str, payload: RouteDelay) -> RouteDelayResult:
    """Push the rest of a run back and mark it delayed."""
    updated = store.delay_route(route_id, payload.minutes_late)
    if updated is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Route not found")
    return RouteDelayResult(
        route_id=route_id,
        minutes_late=payload.minutes_late,
        updated=updated,
    )


@app.get("/api/field-reports", response_model=list[FieldReport])
def list_field_reports(limit: int = Query(100, ge=1, le=500)) -> list[FieldReport]:
    """Raw driver reports, newest first. Read-only for now."""
    return [FieldReport(**row) for row in store.list_field_reports(limit)]


@app.get("/api/customer-enquiries", response_model=list[CustomerEnquiry])
def list_customer_enquiries(
    limit: int = Query(100, ge=1, le=500),
) -> list[CustomerEnquiry]:
    """Raw customer enquiries, newest first. Read-only for now."""
    return [CustomerEnquiry(**row) for row in store.list_customer_enquiries(limit)]


@app.get("/api/outbound-messages", response_model=list[OutboundMessage])
def list_outbound_messages(
    limit: int = Query(100, ge=1, le=500),
) -> list[OutboundMessage]:
    """Draft and sent customer messages, newest first."""
    return [
        _outbound(row) for row in store.list_outbound_messages(limit)
    ]


@app.get("/api/outbound-messages/{message_id}", response_model=OutboundMessage)
def get_outbound_message(message_id: int) -> OutboundMessage:
    row = store.get_outbound_message(message_id)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Outbound message not found")
    return _outbound(row)


@app.post(
    "/api/outbound-messages",
    response_model=OutboundMessage,
    status_code=status.HTTP_201_CREATED,
)
def create_outbound_message(payload: OutboundMessageCreate) -> OutboundMessage:
    """Start a draft by hand. The delivery must already be on file."""
    msg = payload.msg.strip()
    if not msg:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Message cannot be empty")

    delivery_id = payload.delivery_id.strip()
    if not delivery_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Delivery cannot be empty")
    on_file = store.delivery_contact(delivery_id)
    if on_file is None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Delivery {delivery_id} is not on file",
        )

    contact = (payload.contact or "").strip() or on_file
    if contact != on_file:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Delivery {delivery_id} belongs to contact {on_file}",
        )

    row = store.create_outbound_message(delivery_id, contact, msg)
    return _outbound(row)


@app.post(
    "/api/outbound-messages/bulk",
    response_model=list[OutboundMessage],
    status_code=status.HTTP_201_CREATED,
)
def create_outbound_messages(
    payload: OutboundMessageBulkCreate,
) -> list[OutboundMessage]:
    """Queue or send one message per delivery in a single write."""
    if not payload.items:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No messages to create")

    delivery_ids = [item.delivery_id.strip() for item in payload.items]
    if any(not delivery_id for delivery_id in delivery_ids):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Delivery cannot be empty")
    if len(set(delivery_ids)) != len(delivery_ids):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "A delivery can be messaged only once"
        )

    contacts = store.delivery_contacts(delivery_ids)
    missing = [
        delivery_id for delivery_id in delivery_ids if delivery_id not in contacts
    ]
    if missing:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Delivery {missing[0]} is not on file",
        )

    rows = []
    for item, delivery_id in zip(payload.items, delivery_ids):
        msg = item.msg.strip()
        if not msg:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Message cannot be empty")
        rows.append((delivery_id, contacts[delivery_id], msg))

    return [
        _outbound(row)
        for row in store.create_outbound_messages(rows, payload.sent)
    ]


@app.patch("/api/outbound-messages/{message_id}", response_model=OutboundMessage)
def update_outbound_message(
    message_id: int, payload: OutboundMessageUpdate
) -> OutboundMessage:
    """Edit a draft message, or mark it sent. Sent messages are read-only."""
    existing = store.get_outbound_message(message_id)
    if existing is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Outbound message not found")
    if existing["sent"]:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Message is already sent and cannot be edited"
        )

    changes: dict[str, Any] = {}
    if "msg" in payload.model_fields_set:
        msg = (payload.msg or "").strip()
        if not msg:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Message cannot be empty")
        changes["msg"] = msg
    if "contact" in payload.model_fields_set:
        contact = (payload.contact or "").strip()
        if not contact:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Contact cannot be empty")
        if not store.contact_on_file(contact):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Contact is not on file with a delivery"
            )
        changes["contact"] = contact
    if payload.sent:
        changes["sent"] = 1

    row = store.update_outbound_message(message_id, changes)
    return _outbound(row if row is not None else existing)


def _outbound(row: dict[str, Any]) -> OutboundMessage:
    return OutboundMessage(**{**row, "sent": bool(row["sent"])})


@app.get("/api/route-messages", response_model=list[RouteMessage])
def list_route_messages(
    limit: int = Query(100, ge=1, le=500),
) -> list[RouteMessage]:
    """Draft and sent driver messages, newest first."""
    return [_route_message(row) for row in store.list_route_messages(limit)]


@app.get("/api/route-messages/{message_id}", response_model=RouteMessage)
def get_route_message(message_id: int) -> RouteMessage:
    row = store.get_route_message(message_id)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Route message not found")
    return _route_message(row)


@app.post(
    "/api/route-messages",
    response_model=RouteMessage,
    status_code=status.HTTP_201_CREATED,
)
def create_route_message(payload: RouteMessageCreate) -> RouteMessage:
    """Start a draft by hand. The run must already be on file."""
    msg = payload.msg.strip()
    if not msg:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Message cannot be empty")

    route_id = payload.route_id.strip()
    if not route_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Route cannot be empty")
    if not store.route_on_file(route_id):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Route {route_id} is not on file",
        )

    on_file = store.route_driver_contact(route_id)
    contact = (payload.contact or "").strip() or on_file
    if not contact:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"No contact on file for route {route_id}",
        )
    if on_file and contact != on_file:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Route {route_id} belongs to contact {on_file}",
        )

    row = store.create_route_message(route_id, contact, msg)
    return _route_message(row)


@app.patch("/api/route-messages/{message_id}", response_model=RouteMessage)
def update_route_message(
    message_id: int, payload: RouteMessageUpdate
) -> RouteMessage:
    """Edit a draft driver message, or mark it sent. Sent messages are read-only."""
    existing = store.get_route_message(message_id)
    if existing is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Route message not found")
    if existing["sent"]:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Message is already sent and cannot be edited"
        )

    changes: dict[str, Any] = {}
    if "msg" in payload.model_fields_set:
        msg = (payload.msg or "").strip()
        if not msg:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Message cannot be empty")
        changes["msg"] = msg
    if "contact" in payload.model_fields_set:
        contact = (payload.contact or "").strip()
        if not contact:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Contact cannot be empty")
        on_file = store.route_driver_contact(existing["route_id"])
        if on_file:
            if contact != on_file:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"Route {existing['route_id']} belongs to contact {on_file}",
                )
        elif not store.staff_contact_on_file(contact):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Contact is not on file with a driver"
            )
        changes["contact"] = contact
    if payload.sent:
        changes["sent"] = 1

    row = store.update_route_message(message_id, changes)
    return _route_message(row if row is not None else existing)


def _route_message(row: dict[str, Any]) -> RouteMessage:
    return RouteMessage(**{**row, "sent": bool(row["sent"])})


@app.delete("/api/field-reports/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_field_report(report_id: int) -> None:
    """Drop a raw report once it has been saved as an entry."""
    if not store.delete_field_report(report_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Field report not found")


@app.delete("/api/customer-enquiries/{pk}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer_enquiry(pk: int) -> None:
    """Drop a raw enquiry once it has been saved as an entry."""
    if not store.delete_customer_enquiry(pk):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Customer enquiry not found")


@app.get("/api/entries/{entry_id}", response_model=Entry)
def get_entry(entry_id: int) -> Entry:
    entry = store.get_entry(entry_id)
    if entry is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return Entry(**entry)


@app.post("/api/entries", response_model=Entry, status_code=status.HTTP_201_CREATED)
def create_entry(payload: EntryCreate) -> Entry:
    return Entry(
        **store.create_entry(
            payload.data.model_dump(exclude_none=True), draft=payload.draft
        )
    )


@app.patch("/api/entries/{entry_id}", response_model=Entry)
def update_entry(entry_id: int, payload: EntryUpdate) -> Entry:
    existing = store.get_entry(entry_id)
    if existing is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")

    if "data" not in payload.model_fields_set:
        return Entry(**existing)

    # The form save is the last edit: only a quick note can still be changed.
    if not existing["draft"]:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Entry is saved and cannot be edited"
        )

    # `data` is replaced wholesale: a PATCH carrying data is the full form.
    data = (
        payload.data.model_dump(exclude_none=True) if payload.data is not None else {}
    )
    return Entry(**store.update_entry(entry_id, data))


# The built workbench, on the same origin as the API. Mounted last so it only
# takes what no route claimed. Absent when only the frontend dev server runs.
_static = Path(
    os.environ.get(
        "STATIC_DIR", Path(__file__).resolve().parents[2] / "frontend" / "dist"
    )
)
if _static.is_dir():
    app.mount("/", StaticFiles(directory=_static, html=True), name="workbench")
