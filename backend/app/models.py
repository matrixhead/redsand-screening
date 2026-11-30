"""Entry payload models.

`EntryData` is the formal shape of an entry: the single place the structured
record is declared, and what writes are validated against. Everything an
operator saves lives in it, including the free-text `note`, so a row is just
an id, the record, and a draft flag. Reads never come through it (see `Entry`),
so older rows always still list. `created_at` is the one field the server owns:
it is stamped on write and preserved on edit, and the assistant never sees it.

A draft is a note captured in a hurry: it can be opened and completed, and it
becomes a final, read-only entry when the form is saved.

Nesting, one level at a time:

    EntryData
      note: str
      kind: "field_update" | "customer_ticket"
      created_at: str
      field_update: FieldUpdate
        kind: "delivery_completed" | "unsuccessful_delivery" | "delivery_delayed" | "query"
        delivery_completed: DeliveryCompleted
        unsuccessful_delivery: UnsuccessfulDelivery
        delivery_delayed: DelayedDelivery
        query: Query
      customer_ticket: CustomerTicket
        kind: "delivery_delayed" | "cancellation_request"
        delivery_delayed: DeliveryDelayed
        cancellation_request: CancellationRequest

Two kinds, because the office hears from two sides: a driver reporting on a
job, or a customer contacting the office. What was reported -- delivered,
failed, late, cancelled -- is a record inside that kind, never a kind of its own.

Every entry has a kind: the operator picks one before the form shows fields.
Inside a kind, the records are alternatives, so a second `kind` picks which one
the form shows; leave it empty to show none. The note is carried by both, so no
kind means no record to read it back into. Branch fields exist only to hold
data, never to mirror a `kind` value.

Growing this: add a model, add an optional field to the kind that owns it, and
name it in that kind's variant literal. A new top-level kind also needs `"name"`
in `Kind` and one optional field on `EntryData` named after it. Fields stay
nullable in the payload so partial saves and older rows still load; the form
requires every field of a chosen kind, unless the field relaxes that with
`json_schema_extra={"optional": True}`. Unknown keys are rejected so typos
surface instead of being stored.
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field
# --- Types ------------------------------------------------------------------

Kind = Literal["field_update", "customer_ticket"]

# The records inside a kind. They are alternatives: picking one hides the rest.
ReportKind = Literal[
    "delivery_completed", "unsuccessful_delivery", "delivery_delayed", "query"
]
TicketKind = Literal["delivery_delayed", "cancellation_request"]


# --- Bases ------------------------------------------------------------------


class _Strict(BaseModel):
    # `use_attribute_docstrings` turns each field's docstring into its schema
    # description. The prefill assistant reads those descriptions, so this is
    # where the wording that tells the model what a field means belongs.
    model_config = ConfigDict(extra="forbid", use_attribute_docstrings=True)


# --- Entry data -------------------------------------------------------------
# Declared bottom-up: each model only refers to ones defined above it.


class DeliveryCompleted(_Strict):
    """A delivery that went through."""

    delivery_id: str | None = None
    """The delivery number exactly as written in the note, such as dl-4412. Never invent one."""

    left_with: str | None = None
    """Who took the delivery, in the note's own words. Just that, not the whole note."""


class UnsuccessfulDelivery(_Strict):
    """A delivery that could not be completed."""

    delivery_id: str | None = None
    """The delivery number exactly as written in the note, such as dl-4412. Never invent one."""

    reason: str | None = None
    """Why the delivery failed, in the driver's own words. Just the cause, not the whole note."""


class DelayedDelivery(_Strict):
    """A stop or run the driver says is running late."""

    minutes_late: int | None = None
    """How many minutes behind the promised time, as a whole number."""

    reason: str | None = Field(
        default=None, json_schema_extra={"optional": True}
    )
    """Why it is late, in the driver's own words: traffic, a flat tyre, a long stop."""


class Query(_Strict):
    """A question the driver needs answered before they can carry on."""

    query: str | None = None
    """The driver's question, copied word for word from their note. Never rewrite it."""


class FieldUpdate(_Strict):
    """Use for anything a driver reports on the road, including failed attempts."""

    driver: str | None = None
    """The driver who filed the report, picked from the staff list."""

    kind: ReportKind | None = Field(default=None, title="Report type")
    """Which report this is. Leave empty until the note makes it clear."""

    # The common report leads: offered several records, the assistant fills the
    # first, and most driver notes say the delivery went through.
    delivery_completed: DeliveryCompleted | None = None
    """Use when the driver says a delivery went through."""

    unsuccessful_delivery: UnsuccessfulDelivery | None = None
    """Use when the driver says a delivery could not be completed."""

    delivery_delayed: DelayedDelivery | None = None
    """Use when the driver says a delivery or run is running late."""

    query: Query | None = None
    """Use when the driver asks a question and needs an answer."""


class DeliveryDelayed(_Strict):
    """A delivery the customer says is late or missing."""

    delivery_id: str | None = None
    """The delivery number exactly as written in the note, such as dl-4412. Never invent one."""


class CancellationRequest(_Strict):
    """A delivery the customer no longer wants."""

    delivery_id: str | None = None
    """The delivery number exactly as written in the note, such as dl-4412. Never invent one."""


class CustomerTicket(_Strict):
    """Use when a customer asks about their parcel."""

    kind: TicketKind | None = Field(default=None, title="Enquiry type")
    """Which report this is. Leave empty for any other enquiry."""

    delivery_delayed: DeliveryDelayed | None = None
    # No field docstring: the record's own heading above says when it applies,
    # and the two records read better with unlike shapes than two parallel
    # "Use when..." lines, which the assistant stops telling apart.

    cancellation_request: CancellationRequest | None = None
    """Use when the customer asks for a delivery to be cancelled."""


class EntryData(_Strict):
    """The record saved with an entry: a kind, the operator's note, and the
    fields that kind owns."""

    kind: Kind = Field(title="Entry type")
    """Which kind of record this is: a driver report or a customer ticket."""

    note: str | None = None
    """The dispatcher's own note. Never filled by the assistant."""

    created_at: str | None = Field(
        default=None, json_schema_extra={"readOnly": True}
    )
    """When the entry was first saved, ISO 8601 UTC. Set by the server, never edited."""

    # Branch order is also the assistant's preference: offered several, it fills
    # the first. Driver reports are the bulk of intake, so they lead.
    field_update: FieldUpdate | None = None
    customer_ticket: CustomerTicket | None = None


# --- Request payloads -------------------------------------------------------


class EntryCreate(_Strict):
    """POST body. The record carries its own note, so there is nothing beside it."""

    data: EntryData

    draft: bool = False
    """True only for a quick-captured note that has not been sorted out yet."""


class EntryUpdate(_Strict):
    """PATCH body. `data` replaces the whole record; omitting it changes nothing."""

    data: EntryData | None = None


class OutboundMessageCreate(_Strict):
    """POST body for a hand-written customer message.

    The delivery is the message's key, so it must already be on file. The
    contact defaults to that delivery's number, and any other number is
    refused: the message has to reach the customer it names.
    """

    delivery_id: str
    """The delivery number the message is about, such as dl-4412. It must be on file."""

    msg: str
    """The message wording, as the customer will read it."""

    contact: str | None = None
    """The phone number to send to. Blank means the delivery's own number."""


class OutboundMessageBulkItem(_Strict):
    """One customer's copy of a message raised from an entry."""

    delivery_id: str
    """The delivery number this copy is for, such as dl-4412."""

    msg: str
    """The wording for this customer, with any placeholder already filled in."""


class OutboundMessageBulkCreate(_Strict):
    """POST body for many customer messages raised in one go.

    The delayed-delivery page writes one message and sends it to every affected
    customer; this stores that set in a single write.
    """

    items: list[OutboundMessageBulkItem]
    """One message per delivery. A delivery may appear only once."""

    sent: bool = False
    """True to send them straight away; false to queue them as drafts."""


class OutboundMessageUpdate(_Strict):
    """PATCH body for a draft customer message.

    Only the wording and the contact are editable; the delivery is the key the
    message was raised against. `sent` marks the message as gone out, and a
    sent message accepts no changes at all.
    """

    msg: str | None = None
    """The message wording, as the customer will read it."""

    contact: str | None = None
    """The phone number to send to. It must already be on file with a delivery."""

    sent: bool | None = None
    """Set true to mark the message as sent. A sent message cannot be changed."""


class PrefillNote(_Strict):
    """POST /api/prefill body. A note, plus the kind and record already chosen."""

    note: str
    kind: Kind | None = None
    record: str | None = None


class RewriteMessage(_Strict):
    """POST /api/rewrite body. The wording to put into professional English."""

    msg: str

    instruction: str | None = None
    """An optional instruction from the operator, such as "shorter" or
    "friendlier". It guides tone and length; facts still cannot change."""


# --- Response models --------------------------------------------------------


class Entry(BaseModel):
    """Read model. `data` stays a plain dict so rows saved before a schema
    change still list instead of blocking the operator."""

    id: int

    draft: bool = False
    """Quick notes stay editable until the form is saved; final entries do not."""

    data: dict[str, Any] = Field(default_factory=dict)


class Delivery(BaseModel):
    """Read model for the reference list: a delivery the office already knows
    about, looked up by the number a note mentions."""

    id: str
    address: str
    scheduled_date: str


class Employee(BaseModel):
    """Read model for the staff list: a colleague and their role."""

    id: int
    name: str
    designation: str

    contact: str = ""
    """A work number for the colleague, so a driver on the road can be reached."""


class Route(BaseModel):
    """Read model for the run list: a fixed route and its driver."""

    route_id: str
    city: str
    driver: str
    contact: str | None = None
    """The driver's work number, when it is on file."""


class DeliveryStop(BaseModel):
    """Read model for the planned stops on a run: one delivery, where it sits
    on its route, and when it should arrive."""

    id: int
    delivery_id: str
    route_id: str
    location: str

    eta: str
    """Estimated arrival, local wall-clock, matching `Deliveries.scheduled_date`."""

    position: int
    """The stop's place on the route, counting from 1."""

    lat: float | None = None
    """Latitude of the stop, for drawing the run on the map."""

    lng: float | None = None
    """Longitude of the stop, for drawing the run on the map."""

    delivered_at: str | None = None
    """When the delivery was marked done, server-stamped. Empty while still due."""

    failed_at: str | None = None
    """When a failed attempt was logged, server-stamped. Empty until one is."""


class DeliveryDelivered(BaseModel):
    """What marking a delivery done changed on its stop and run."""

    delivery_id: str
    route_id: str
    position: int
    """The run position the delivery occupies."""
    status: str
    """The run's status after the stop moved to this delivery."""
    delivered_at: str
    """When the stop was marked delivered."""


class DeliveryFailed(BaseModel):
    """What logging a failed attempt changed on its stop and run."""

    delivery_id: str
    route_id: str
    position: int
    """The run position the delivery occupies."""
    status: str
    """The run's status after the stop moved to this delivery."""
    failed_at: str
    """When the stop was marked failed."""


class RouteStatus(BaseModel):
    """Read model for where a run stands: one row per route, rewritten in place
    as the driver moves on."""

    route_id: str

    status: str
    """`scheduled`, `en_route`, `delayed` or `complete`."""

    current_position: int
    """The `position` of the stop the driver is at, matching `delivery_stops`."""

    updated_at: str
    """When the status last changed, server-stamped."""


class RouteDelay(_Strict):
    """POST body for pushing the rest of a run back by a delay."""

    minutes_late: int = Field(gt=0, le=24 * 60)
    """How many minutes to add to every stop after the current position."""


class RouteDelayResult(BaseModel):
    """What a delay change touched."""

    route_id: str
    minutes_late: int
    updated: int
    """How many remaining stops were given a later ETA."""


class FieldReport(BaseModel):
    """Read model for a raw report as a driver sent it in."""

    id: int
    driver_id: int
    msg: str
    created_at: str


class CustomerEnquiry(BaseModel):
    """Read model for a raw customer enquiry."""

    pk: int
    msg: str
    created_at: str


class OutboundMessage(BaseModel):
    """Read model for a customer message, draft or sent, tied to its delivery."""

    id: int
    msg: str
    sent: bool
    delivery_id: str
    contact: str
    created_at: str


class RouteMessageCreate(_Strict):
    """POST body for a hand-written message to a run's driver.

    The run is the message's key, so it must already be on file. The contact
    defaults to the driver's work number from the staff list.
    """

    route_id: str
    """The run the message is about. It must be on file."""

    msg: str
    """The message wording, as the driver will read it."""

    contact: str | None = None
    """The phone number to send to. Blank means the driver's own number."""


class RouteMessageUpdate(_Strict):
    """PATCH body for a draft driver message."""

    msg: str | None = None
    """The message wording, as the driver will read it."""

    contact: str | None = None
    """The phone number to send to. It must be the driver's number on file."""

    sent: bool | None = None
    """Set true to mark the message as sent. A sent message cannot be changed."""


class RouteMessage(BaseModel):
    """Read model for a driver message, draft or sent, tied to its run."""

    id: int
    msg: str
    sent: bool
    route_id: str
    contact: str
    created_at: str


class CorpusDocument(BaseModel):
    """A reference document as the operator reads it on screen."""

    id: int
    name: str
    corpus: str
    summary: str = ""
    keywords: list[str] = Field(default_factory=list)
    questions: list[str] = Field(default_factory=list)


class CorpusHit(BaseModel):
    """One reference document offered as the answer to a question."""

    id: int
    name: str
    snippet: str
    """The most relevant passage, for the operator to recognise the document."""
    score: float
    summary: str = ""
    keywords: list[str] = Field(default_factory=list)
    questions: list[str] = Field(default_factory=list)
