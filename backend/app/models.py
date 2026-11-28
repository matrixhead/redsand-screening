"""Entry payload models.

`EntryData` is the formal shape of an entry: the single place the structured
record is declared, and what writes are validated against. Everything an
operator saves lives in it, including the free-text `note`, so a row is just
an id plus this record. Reads never come through it (see `Entry`), so older
rows always still list.

Nesting, one level at a time:

    EntryData
      note: str
      kind: "field_update" | "customer_ticket" | "unstructured"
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

Kind = Literal["field_update", "customer_ticket", "unstructured"]


# --- Bases ------------------------------------------------------------------


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Record(_Strict):
    """A record says what type it is, wherever it appears."""

    kind: Kind | None = Field(default=None, description="Type of record")


# --- Entry data -------------------------------------------------------------
# Declared bottom-up: each model only refers to ones defined above it.


class UnsuccessfulDelivery(_Strict):
    """A delivery that could not be completed."""

    delivery_id: str | None = None
    reason: str | None = None


class FieldUpdate(_Record):
    """A driver reporting progress on a job."""

    unsuccessful_delivery: UnsuccessfulDelivery | None = None


class CustomerTicket(_Record):
    """An enquiry raised by a customer."""


class EntryData(_Record):
    """The record saved with an entry. A kind with no fields of its own
    (`"unstructured"`) adds nothing here; the note carries the whole record."""

    note: str | None = None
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
