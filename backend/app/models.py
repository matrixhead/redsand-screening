from typing import Any

from pydantic import BaseModel, Field


class Entry(BaseModel):
    id: int
    note: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)
