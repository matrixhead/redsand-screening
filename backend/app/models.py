"""Entry payload models.

`EntryData` is the formal shape of the `data` JSON column: the single place
the structured record is declared, and what writes are validated against.
Reads never come through it (see `Entry`), so older rows always still list.

Nesting, one level at a time:

    EntryData
      kind: "field_update" | "customer_ticket"
      field_update: FieldUpdate
        unsuccessful_delivery: UnsuccessfulDelivery
      customer_ticket: CustomerTicket

Growing this: add a model, then one optional field on `EntryData`. Every field
is optional because operators save partial forms and the prefill assistant is
allowed to leave gaps; unknown keys are rejected so typos surface instead of
being stored.
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

# --- Types ------------------------------------------------------------------

Kind = Literal["field_update", "customer_ticket"]


# --- Bases ------------------------------------------------------------------


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Record(_Strict):
    """A record says what type it is, wherever it appears."""

    kind: Kind | None = Field(None, description="Type of record")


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
    """The structured record saved with an entry."""

    field_update: FieldUpdate | None = None
    customer_ticket: CustomerTicket | None = None


# --- Request payloads -------------------------------------------------------


class EntryCreate(BaseModel):
    note: str | None = None
    data: EntryData = Field(default_factory=EntryData)


class EntryUpdate(BaseModel):
    note: str | None = None
    data: EntryData | None = None


# --- Response models --------------------------------------------------------


class Entry(BaseModel):
    """Read model. `data` stays a plain dict so rows saved before a schema
    change still list instead of blocking the operator."""

    id: int
    note: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)
