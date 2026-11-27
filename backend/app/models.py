from typing import Any

from pydantic import BaseModel, Field


class EntryCreate(BaseModel):
    note: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)


class EntryUpdate(BaseModel):
    note: str | None = None
    data: dict[str, Any] | None = None


class Entry(BaseModel):
    id: int
    note: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)
