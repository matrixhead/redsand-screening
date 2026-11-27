from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from . import db, store
from .models import Entry, EntryCreate, EntryUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="SwiftRoute Intake Workbench", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/entries", response_model=list[Entry])
def list_entries(limit: int = Query(100, ge=1, le=500)) -> list[Entry]:
    return [Entry(**row) for row in store.list_entries(limit)]


@app.post("/api/entries", response_model=Entry, status_code=status.HTTP_201_CREATED)
def create_entry(payload: EntryCreate) -> Entry:
    return Entry(**store.create_entry(payload.note, payload.data))


@app.patch("/api/entries/{entry_id}", response_model=Entry)
def update_entry(entry_id: int, payload: EntryUpdate) -> Entry:
    fields = payload.model_dump(exclude_unset=True)
    entry = store.update_entry(entry_id, fields)
    if entry is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return Entry(**entry)
