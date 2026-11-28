"""Entry payload models.

`EntryData` is the formal shape of an entry: the single place the structured
record is declared, and what writes are validated against. Everything an
operator saves lives in it, including the free-text `note`, so a row is just
an id plus this record. Reads never come through it (see `Entry`), so older
rows always still list. `created_at` is the one field the server owns: it is
stamped on write and preserved on edit, and the assistant never sees it.

Nesting, one level at a time:

    EntryData
      note: str
      kind: "field_update" | "delivery_completed" | "customer_ticket" | "unstructured"
      created_at: str
      delivery_completed: DeliveryCompleted
      field_update: FieldUpdate
        unsuccessful_delivery: UnsuccessfulDelivery
      customer_ticket: CustomerTicket

A kind that owns no fields needs no branch: `unstructured` is just a note.
Branch fields exist only to hold data, never to mirror the `kind` value.

Growing this: add a model, add `"name"` to `Kind`, then one optional field on
`EntryData` named after it. Every field is optional because operators save
partial forms and the prefill assistant is allowed to leave gaps; unknown keys
are rejected so typos surface instead of being stored.
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

# --- Types ------------------------------------------------------------------

Kind = Literal["field_update", "delivery_completed", "customer_ticket", "unstructured"]


# --- Bases ------------------------------------------------------------------


class _Strict(BaseModel):
    # `use_attribute_docstrings` turns each field's docstring into its schema
    # description. The prefill assistant reads those descriptions, so this is
    # where the wording that tells the model what a field means belongs.
    model_config = ConfigDict(extra="forbid", use_attribute_docstrings=True)


class _Record(_Strict):
    """A record says what type it is, wherever it appears."""

    kind: Kind | None = None
    """Which kind of record this is. Leave empty when the note does not say."""


# --- Entry data -------------------------------------------------------------
# Declared bottom-up: each model only refers to ones defined above it.


class UnsuccessfulDelivery(_Strict):
    """A delivery that could not be completed."""

    delivery_id: str | None = None
    """The delivery's identifier exactly as written in the note. Never invent one."""

    reason: str | None = None
    """Why the delivery failed, in the driver's own words. Just the cause, not the whole note."""


class FieldUpdate(_Record):
    """Use when a driver reports progress on a job, including a failed delivery."""

    unsuccessful_delivery: UnsuccessfulDelivery | None = None
    """Use when the driver says a delivery could not be completed."""


class DeliveryCompleted(_Record):
    """Use when a driver says a delivery went through."""

    delivery_id: str | None = None
    """The delivery's identifier exactly as written in the note. Never invent one."""

    left_with: str | None = None
    """Who took the delivery, in the note's own words. Just that, not the whole note."""


class CustomerTicket(_Record):
    """Use when a customer raises an enquiry or a complaint."""

    subject: str | None = None
    """What the customer is asking about, in their own words. Not a summary."""


class EntryData(_Record):
    """The record saved with an entry. A kind with no fields of its own
    (`"unstructured"`) adds nothing here; the note carries the whole record."""

    note: str | None = None
    """The dispatcher's own note. Never filled by the assistant."""

    created_at: str | None = Field(
        default=None, json_schema_extra={"readOnly": True}
    )
    """When the entry was first saved, ISO 8601 UTC. Set by the server, never edited."""

    # Branch order is also the assistant's preference: offered several, it fills
    # the first. Keep the common report first.
    delivery_completed: DeliveryCompleted | None = None
    field_update: FieldUpdate | None = None
    customer_ticket: CustomerTicket | None = None


# --- Request payloads -------------------------------------------------------


class EntryCreate(_Strict):
    """POST body. The record carries its own note, so there is nothing beside it."""

    data: EntryData = Field(default_factory=EntryData)


class EntryUpdate(_Strict):
    """PATCH body. `data` replaces the whole record; omitting it changes nothing."""

    data: EntryData | None = None


class PrefillNote(_Strict):
    """POST /api/prefill body. A note to read, nothing else."""

    note: str


# --- Response models --------------------------------------------------------


class Entry(BaseModel):
    """Read model. `data` stays a plain dict so rows saved before a schema
    change still list instead of blocking the operator."""

    id: int
    data: dict[str, Any] = Field(default_factory=dict)
