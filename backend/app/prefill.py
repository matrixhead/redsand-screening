"""Prefill assistant: propose field values for a note.

Talks to a local llama.cpp server that is already running. Nothing here starts
it, saves anything, or blocks a form: any failure returns {} and the operator
keeps exactly the blank form they had.

    llama-server -m smollm2-360m-instruct-q4_k_m.gguf --port 8080
    LLAMA_URL=http://127.0.0.1:8080 uv run uvicorn app.main:app --port 8000
"""

import json
import os
import urllib.request

from .models import EntryData

URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:8080")
# Only needed by servers that route by name (Ollama, vLLM). llama.cpp ignores it.
MODEL = os.environ.get("LLAMA_MODEL")
TIMEOUT = 6  # seconds; past this the operator is already faster alone
MAX_TOKENS = 160


def _unwrap(node: dict, root: dict) -> dict:
    """See through `$ref` and `X | None`, the way Pydantic writes them."""
    if node.get("$ref"):
        node = root.get("$defs", {}).get(node["$ref"].rsplit("/", 1)[-1], node)
    for option in node.get("anyOf") or node.get("oneOf") or ():
        if option.get("type") != "null":
            return _unwrap(option, root)
    return node


def _fields(node: dict, root: dict, prefix: str = "") -> list[str]:
    """One line per settable field. Derived from the schema, never duplicated."""
    lines = []
    for name, field in (node.get("properties") or {}).items():
        # A branch's own kind is implied by the branch's name.
        if name == "kind" and prefix:
            continue
        resolved = _unwrap(field, root)
        path = f"{prefix}{name}"
        if resolved.get("enum"):
            lines.append(f"{path}: {' | '.join(resolved['enum'])}")
        elif resolved.get("properties"):
            lines.extend(_fields(resolved, root, f"{path}."))
        else:
            lines.append(f"{path}: text")
    return lines


def _messages(note: str) -> list[dict]:
    schema = EntryData.model_json_schema()
    return [
        {
            "role": "system",
            "content": (
                "Fill a dispatch record from a driver's note. Reply with JSON "
                "only, using only these fields, and leave out anything the "
                "note does not state.\n" + "\n".join(_fields(schema, schema))
            ),
        },
        {"role": "user", "content": note},
    ]


def _settle(data: dict) -> dict:
    """Clean up a reply and let the branch that carries data name the kind.

    A branch's own `kind` is implied by its name, so a nested one is dropped;
    an empty branch is dropped too. What remains can never point at a branch
    the form hides."""
    branches = [name for name in EntryData.model_fields if name not in ("note", "kind")]
    for name in branches:
        branch = data.get(name)
        if isinstance(branch, dict):
            branch.pop("kind", None)
            if not branch:
                data.pop(name)

    filled = [name for name in branches if data.get(name)]
    if len(filled) == 1:
        data["kind"] = filled[0]
    return data


def prefill(note: str) -> dict:
    """Proposed `data` values, or {} when the assistant cannot help."""
    text = note.strip()
    if not text:
        return {}

    body = {
        "messages": _messages(text),
        "temperature": 0,
        "max_tokens": MAX_TOKENS,
        # Grammar-constrained: the reply cannot carry unknown keys or a bad kind.
        "response_format": {
            "type": "json_object",
            "schema": EntryData.model_json_schema(),
        },
    }
    request = urllib.request.Request(
        f"{URL}/v1/chat/completions",
        json.dumps({**body, **({"model": MODEL} if MODEL else {})}).encode(),
        {"content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            content = json.load(response)["choices"][0]["message"]["content"]
        # Still only a proposal: whatever the models reject is no proposal.
        data = EntryData.model_validate_json(content).model_dump(exclude_none=True)
    except Exception:
        return {}

    data.pop("note", None)  # the note is the operator's, not the assistant's
    return _settle(data)
