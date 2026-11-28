"""Prefill assistant: propose field values for a note.

Talks to a local llama.cpp server that is already running. Nothing here starts
it, saves anything, or blocks a form: any failure returns {} and the operator
keeps exactly the blank form they had.

    ai/serve.sh
    LLAMA_URL=http://127.0.0.1:8080 uv run uvicorn app.main:app --port 8000

The schema is the single source of truth. Each field's docstring in `models`
says what the field means; `_guide` renders those descriptions into the prompt,
and the same schema rides along as `response_format` so the reply cannot take
another shape.

Two things are deliberately not left to the model. It is never asked for
`kind` — the branch that carries data names it, so a small model only has to
extract, not classify. Nor is it told about fields the server owns, such as the
creation time. And a value is only kept when the note itself says it, so a note
that states nothing yields nothing.
"""

import copy
import os
import re
import time
import urllib.request
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from .models import EntryData

URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:8080")
MODEL = os.environ.get("LLAMA_MODEL", "local")
TIMEOUT = 6  # seconds; past this the operator is already faster alone
MAX_TOKENS = 160

def _proposal_schema() -> dict[str, Any]:
    """The entry schema as the assistant sees it: no `kind`, `note`, or server fields.

    `kind` is derived afterwards from the branch that carries data, the note is
    the operator's own text, and read-only fields are set by the server, so none
    of them belongs in the grammar.
    """
    schema = copy.deepcopy(EntryData.model_json_schema())
    properties = schema.get("properties", {})
    properties.pop("kind", None)
    properties.pop("note", None)
    for name in [name for name, field in properties.items() if field.get("readOnly")]:
        properties.pop(name)
    for definition in schema.get("$defs", {}).values():
        definition.get("properties", {}).pop("kind", None)
    return schema


def _resolve(node: dict[str, Any], root: dict[str, Any]) -> dict[str, Any]:
    """See through `$ref` and `X | None`, the way Pydantic writes them."""
    if node.get("$ref"):
        node = root.get("$defs", {}).get(node["$ref"].rsplit("/", 1)[-1], node)
    for option in node.get("anyOf") or node.get("oneOf") or ():
        if option.get("type") != "null":
            return _resolve(option, root)
    return node


def _guide(node: dict[str, Any], root: dict[str, Any], prefix: str = "") -> list[str]:
    """One line per settable field: its path, what it means, and its values."""
    lines: list[str] = []
    for name, field in (node.get("properties") or {}).items():
        resolved = _resolve(field, root)
        path = f"{prefix}{name}"
        text = " ".join((field.get("description") or resolved.get("description") or "").split())

        if resolved.get("properties"):
            lines.append(f"{path}: {text}" if text else path)
            lines.extend(_guide(resolved, root, f"{path}."))
        elif resolved.get("enum"):
            values = " | ".join(resolved["enum"])
            lines.append(f"{path}: {text} One of {values}." if text else f"{path}: {values}.")
        else:
            lines.append(f"{path}: {text}" if text else path)
    return lines


_SCHEMA = _proposal_schema()
BRANCHES = list(_SCHEMA.get("properties") or {})

SYSTEM = (
    "Turn a note into a record.\n"
    "Use only these fields. Omit anything the note does not state. "
    "Never invent a value. Fill each field with only the part of the note "
    "that belongs in it.\n\n" + "\n".join(_guide(_SCHEMA, _SCHEMA))
)

_model = ChatOpenAI(
    base_url=f"{URL}/v1",
    api_key=SecretStr("local"),
    model=MODEL,
    temperature=0,
    max_completion_tokens=MAX_TOKENS,
    timeout=TIMEOUT,
    max_retries=0,  # one attempt; a second is time the operator does not have
).with_structured_output(_SCHEMA)


def _stated(value: Any, note: str) -> Any:
    """Keep only what the note actually says; drop the rest.

    A literal match passes; otherwise half of the value's words must appear in
    the note, which lets a fair paraphrase through but not an invented id.
    """
    if isinstance(value, dict):
        kept = {key: _stated(item, note) for key, item in value.items()}
        return {key: item for key, item in kept.items() if item not in (None, {}, "")}
    if isinstance(value, str):
        text = " ".join(value.lower().split())
        if text and text in note:
            return value
        words = [word for word in re.findall(r"[a-z0-9]+", text) if len(word) > 2]
        if words and sum(word in note for word in words) / len(words) >= 0.5:
            return value
        return None
    return value


def _settle(data: dict[str, Any], note: str) -> dict[str, Any]:
    """Drop anything the note does not support, then let the data name the kind.

    A branch survives only if it still carries a value the note states, so an
    empty or invented proposal is no proposal at all. If several survive, the
    first is the one the model meant: it fills what it is offered first, and
    the form can only show one branch anyway.
    """
    data.pop("note", None)
    for name in BRANCHES:
        branch = _stated(data.get(name), note) if name in data else None
        if branch:
            data[name] = branch
        else:
            data.pop(name, None)

    filled = [name for name in BRANCHES if data.get(name)]
    for name in filled[1:]:
        data.pop(name)
    if filled:
        data["kind"] = filled[0]
    return data


def prefill(note: str) -> dict[str, Any]:
    """Proposed `data` values, or {} when the assistant cannot help."""
    text = note.strip()
    if not text:
        return {}

    try:
        proposal = _model.invoke([SystemMessage(SYSTEM), HumanMessage(text)])
    except Exception:
        return {}

    if not isinstance(proposal, dict):
        return {}
    return _settle(proposal, text.lower())


def warmup(pause: float = 1.5, tries: int = 20) -> None:
    """Pay the one-time cost before an operator clicks Suggest.

    Compiling the schema into a grammar takes about six seconds on the first
    request and nothing afterwards, so it is spent here, in the background,
    while the operator is still typing. If the model never arrives the attempt
    is dropped; the first click then pays the cost itself.
    """
    for _ in range(tries):
        try:
            urllib.request.urlopen(f"{URL}/health", timeout=1).close()
            break
        except Exception:
            time.sleep(pause)
    else:
        return

    try:
        _model.invoke([SystemMessage(SYSTEM), HumanMessage("warm up")])
    except Exception:
        pass
