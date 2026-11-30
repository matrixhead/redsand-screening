"""Demo mode: a predictable assistant, per request.

While the demo is on, every assistant call carries one fixed sampling seed, so
the same note gives the same answer in a rehearsal and on stage.

The switch is not server state. It travels with the request as a header set by
the UI, which means two visitors cannot turn it off for each other, and a
restart has nothing to forget.
"""

import contextvars
import os
from contextvars import Token

SEED = int(os.environ.get("SWIFTROUTE_DEMO_SEED", "20261130"))

_on: contextvars.ContextVar[bool] = contextvars.ContextVar("demo_on", default=False)


def use(value: bool) -> Token:
    return _on.set(value)


def clear(token: Token) -> None:
    _on.reset(token)


def chat_kwargs() -> dict:
    """Sampling arguments for the local model, or none outside demo mode."""
    return {"extra_body": {"seed": SEED}} if _on.get() else {}


def state() -> dict:
    return {"on": _on.get(), "seed": SEED}
