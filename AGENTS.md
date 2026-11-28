# AGENTS.md

## Project

**SwiftRoute Intake Workbench** — a compact, offline-resilient AI intake system for a
small logistics startup (3 cities, ~500 deliveries/day, 15-person team, ordinary office
PC, zero tech budget, frequent internet outages).

The product is a human-in-the-loop dispatcher intake workbench. Operators capture
incoming driver notes and customer enquiries, then turn them into structured records.
A tiny local LLM is used only as a **prefill assistant** — it never writes to the
database. Humans always review and save.

Scope is intake only. No outbound replies or messaging.

## Shape of the thing

- Single Docker container, single local-LAN PC, no login (incognito-ready demo).
- Must run inside **700MB RAM and 1 vCPU**.
- Python backend (FastAPI, one uvicorn worker, SQLite in WAL mode).
- React frontend built to static assets at image-build time, served by the backend.
- Local LLM served over localhost HTTP, offline-capable, tightly memory-limited.
- Everything must still work when the model or the internet is unavailable — degrade
  to a blank form, never block the operator.

## Rules

- Keep responses short.
- No tests.
- Never commit, stage, or otherwise record changes in git. Leave every change
  in the working tree so the user can review the diff and commit it themselves.
