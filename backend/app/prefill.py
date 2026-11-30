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

A note is read one choice at a time, because a small model does one thing
better than several. At every level where records are alternatives, it is
asked a single question -- which of these is the note about? -- and answered
with one name. The hints beside each name are what makes that answerable: a
bare label says little, while its description says when it applies. What the
hint says matters less than its shape, though: two hints that open the same
way ("Use when the customer...") are read as one choice, and swapping their
wording changes no answers, while hints of unlike shapes are told apart. Then
only the chosen record's fields are offered, so there is nothing else to fill
by mistake. Offered every record at once, it fills the first and ignores the
rest; the answer is right there in the list, so it stops reading. Short calls
beat one that has to choose and extract at the same time.

The ladder descends as far as the schema nests: choosing the kind leaves the
report inside it, choosing that report leaves its fields. When the form already
carries a choice, that question is skipped -- the operator has answered it --
and the walk starts one level down. Left to guess, a model this small usually
guesses wrong, so its answer is a fallback, not the normal path. If a question
cannot be answered at all, the records it was about are offered together and
`_settle` keeps the first one the note supports.

Two things are deliberately not left to the model. It is never asked for
`note`, which is the operator's own text, nor told about fields the server owns,
such as the creation time. And a value is only kept when the note itself says
it, so a note that states nothing yields nothing. A question is spotted by its
own shape, and the model is told so rather than asked to notice it; the model
still writes the field.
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

from .demo import chat_kwargs
from .models import EntryData, Kind

URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:8080")
MODEL = os.environ.get("LLAMA_MODEL", "local")
TIMEOUT = 6  # seconds per call; past this the operator is already faster alone
MAX_TOKENS = 160
# A delivery number is written one way everywhere: dl-1234.
DELIVERY_ID = re.compile(r"^(?:dl-?)?(\d{4})$", re.IGNORECASE)


def _proposal_schema() -> dict[str, Any]:
    """The entry schema as the assistant sees it: no `kind`, `note`, or server fields.

    `kind` is asked separately, the note is the operator's own text, and
    read-only fields are set by the server, so none of them belongs in the
    grammar.
    """
    schema = copy.deepcopy(EntryData.model_json_schema())
    properties = schema.get("properties", {})
    properties.pop("kind", None)
    properties.pop("note", None)
    if "kind" in schema.get("required", []):
        schema["required"].remove("kind")
    if "note" in schema.get("required", []):
        schema["required"].remove("note")
    for name in [name for name, field in properties.items() if field.get("readOnly")]:
        properties.pop(name)
    for definition in schema.get("$defs", {}).values():
        definition.get("properties", {}).pop("kind", None)
        if "kind" in definition.get("required", []):
            definition["required"].remove("kind")
    return schema


def _resolve(node: dict[str, Any], root: dict[str, Any]) -> dict[str, Any]:
    """See through `$ref` and `X | None`, the way Pydantic writes them."""
    if node.get("$ref"):
        node = root.get("$defs", {}).get(node["$ref"].rsplit("/", 1)[-1], node)
    for option in node.get("anyOf") or node.get("oneOf") or ():
        if option.get("type") != "null":
            return _resolve(option, root)
    return node


def _paths(node: dict[str, Any], root: dict[str, Any], prefix: str = "") -> list[str]:
    """Dotted paths, for when several records share the prompt.

    The full branch needs `record.field:` to keep sibling records apart; with
    only one record offered, `_tree` reads better.
    """
    lines: list[str] = []
    for name, field in (node.get("properties") or {}).items():
        resolved = _resolve(field, root)
        path = f"{prefix}{name}"
        text = " ".join((field.get("description") or resolved.get("description") or "").split())
        if resolved.get("enum"):
            values = " | ".join(resolved["enum"])
            text = f"{text} One of {values}." if text else f"One of {values}."
        lines.append(f"{path}: {text}" if text else path)
        if resolved.get("properties"):
            lines.extend(_paths(resolved, root, f"{path}."))
    return lines


def _tree(node: dict[str, Any], root: dict[str, Any], depth: int = 0) -> list[str]:
    """Indented names, for a single record: heading first, fields beneath it.

    The model follows a form laid out this way more reliably than the same
    record under long `a.b.c:` prefixes.
    """
    lines: list[str] = []
    indent = "  " * depth
    for name, field in (node.get("properties") or {}).items():
        resolved = _resolve(field, root)
        text = " ".join((field.get("description") or resolved.get("description") or "").split())
        if resolved.get("enum"):
            values = " | ".join(resolved["enum"])
            text = f"{text} One of {values}." if text else f"One of {values}."
        lines.append(f"{indent}{name}: {text}" if text else f"{indent}{name}")
        if resolved.get("properties"):
            lines.extend(_tree(resolved, root, depth + 1))
    return lines


def _guide(schema: dict[str, Any], branch: str) -> list[str]:
    """One line per field, laid out for what the prompt actually offers.

    A branch still holding several records needs dotted paths to keep them
    apart; a branch narrowed to one record reads better as a heading with its
    fields indented beneath it.
    """
    remaining = _records(_resolve(schema["properties"][branch], schema), schema)
    return _tree(schema, schema) if len(remaining) < 2 else _paths(schema, schema)


def _records(
    node: dict[str, Any], root: dict[str, Any] | None = None
) -> dict[str, str]:
    """The records inside `node`, each with the line that says when it applies.

    A record is any property that is itself an object; plain fields such as a
    kind are not. This keeps the walk free of domain names.
    """
    root = root or _SCHEMA
    found: dict[str, str] = {}
    for key, field in (node.get("properties") or {}).items():
        resolved = _resolve(field, root)
        if resolved.get("properties"):
            found[key] = " ".join(
                (field.get("description") or resolved.get("description") or "").split()
            )
    return found


_SCHEMA = _proposal_schema()
BRANCHES = list(_SCHEMA.get("properties") or {})

# Values the form fixes, gathered from `configure`. A proposal that lands on
# one of these is only kept when the note says it literally.
_FIXED: set[str] = set()


def configure(choices: dict[str, list[str]]) -> None:
    """Pin some fields to the values the operator can pick.

    The API layer supplies them -- the drivers on the staff list, say -- so the
    grammar cannot answer with a value the form would refuse to show. A field
    with fixed choices is moved last in its record, where the model fills it
    after the note's own details, not instead of them. Call before `warmup` so
    the grammar is compiled once, with them in place.
    """
    global _SCHEMA, BRANCHES, _FIXED
    schema = _proposal_schema()
    for node in (schema, *schema.get("$defs", {}).values()):
        for name, values in choices.items():
            properties = node.get("properties") or {}
            field = properties.get(name)
            if field is None:
                continue
            target = next(
                (
                    option
                    for option in field.get("anyOf") or ()
                    if option.get("type") != "null"
                ),
                field,
            )
            target["type"] = "string"
            target["enum"] = list(values)
            # Last, so the note's own details are read before this pick.
            node["properties"] = {
                **{key: item for key, item in properties.items() if key != name},
                name: field,
            }
    _SCHEMA = schema
    BRANCHES = list(schema.get("properties") or {})
    _FIXED = {value for values in choices.values() for value in values}

HEAD = (
    "Turn a note into a record.\n"
    "Use only these fields. Omit anything the note does not state. "
    "Never invent a value. Copy ids, names and times exactly as written.\n\n"
)
ASK_KIND = "Which kind of record is this note? Answer with one."
ASK_RECORD = "Which record does this note describe? Answer with one."

# A note that asks something. The question mark is the sure sign; a note that
# opens with a question word usually asks one too. Plain "do" and "did" are
# left out: they open instructions ("Do not deliver 2580") as often as not.
_QUESTION = re.compile(
    r"^(how|what|when|where|which|who|whom|whose|why"
    r"|can|could|should|would|will|is|are|may|might)\b",
    re.IGNORECASE,
)


def _is_question(text: str) -> bool:
    """Whether the note reads as a question. Only a hint for the model."""
    text = text.strip()
    if "?" in text:
        return True
    match = _QUESTION.match(text)
    if match is None:
        return False
    # "Will not deliver 2580" is an instruction, not a question.
    return not text[match.end() :].lstrip().lower().startswith("not")


def _choose(note: str, question: str, records: dict[str, str]) -> str | None:
    """Ask which one of `records` the note is about, and return its name.

    One question, one answer, with one line per choice: the label plus the
    description that says when it applies. Nothing else is in the prompt, so
    there is nothing to extract at once.
    """
    lines = [f"{name}: {text}" if text else name for name, text in records.items()]
    system = "\n\n".join((question, "\n".join(lines))) + "\n"
    schema = {
        "title": "Choice",
        "type": "object",
        "properties": {"choice": {"enum": list(records)}},
        "required": ["choice"],
        "additionalProperties": False,
    }
    try:
        answer = _chat(schema).invoke([SystemMessage(system), HumanMessage(note)])
    except Exception:
        return None
    chosen = answer.get("choice") if isinstance(answer, dict) else None
    return chosen if chosen in records else None


def _branch_response(path: list[str]) -> dict[str, Any]:
    """The one path the walk settled on, alone, so nothing else can be filled.

    Each name on the path drops its siblings from the grammar, down to the
    fields of the last record.
    """
    schema = copy.deepcopy(_SCHEMA)
    branch_name = path[0]
    schema["properties"] = {branch_name: schema["properties"][branch_name]}
    node = _resolve(schema["properties"][branch_name], schema)
    for name in path[1:]:
        for other in _records(node, schema):
            if other != name:
                node["properties"].pop(other)
        node = _resolve(node["properties"][name], schema)
    return {
        "title": "Proposal",
        "type": "object",
        "properties": {branch_name: schema["properties"][branch_name]},
        "required": [branch_name],
        "$defs": schema["$defs"],
        "additionalProperties": False,
    }


def _chat(schema: dict[str, Any]):
    return ChatOpenAI(
        base_url=f"{URL}/v1",
        api_key=SecretStr("local"),
        model=MODEL,
        temperature=0,
        max_completion_tokens=MAX_TOKENS,
        timeout=TIMEOUT,
        max_retries=0,  # one attempt; a second is time the operator does not have
        **chat_kwargs(),
    ).with_structured_output(schema)


# Numbers the office writes as words. A delay of "an hour" is 60 minutes even
# though no digits appear in the note.
_NUMBER_WORDS = {
    "five": 5, "ten": 10, "fifteen": 15, "twenty": 20, "twenty five": 25,
    "thirty": 30, "thirty five": 35, "forty": 40, "forty five": 45,
    "fifty": 50, "sixty": 60, "ninety": 90, "an hour": 60, "one hour": 60,
    "half an hour": 30, "half hour": 30, "a quarter of an hour": 15,
}


def _number_stated(value: int, note: str) -> bool:
    """Whether the note itself gives this number, in digits or in words."""
    # Ids and clock times are not delays: "dl-1070" must not read as 1070.
    text = re.sub(r"\bdl[- ]?\d{4}\b|\b\d{1,2}:\d{2}\b", " ", note)
    if re.search(rf"(?<!\d){value}(?!\d)", text):
        return True
    return any(number == value and phrase in note
               for phrase, number in _NUMBER_WORDS.items())


def _stated(value: Any, note: str) -> Any:
    """Keep only what the note actually says; drop the rest.

    A literal match passes; otherwise every content word of the value must
    appear in the note. Half of them was enough to let a value the note never
    states through: a note about a delivery that was delivered came back with
    a `reason` of "Delivered on time", whose two words each occur in the note
    without the note ever giving a reason. Leaving the field empty is the
    better failure.

    Integers are grounded the same way. Without this, the number in a delivery
    id becomes a delay: "dl-1070 running late" came back as 1070 minutes.
    """
    if isinstance(value, dict):
        kept = {key: _stated(item, note) for key, item in value.items()}
        return {key: item for key, item in kept.items() if item not in (None, {}, "")}
    if isinstance(value, str):
        # A fixed choice is only there when the note itself says it: the form
        # list makes "Driver 5" a valid answer, not a stated one.
        if value in _FIXED:
            return value if value.lower() in note else None
        text = " ".join(value.lower().split())
        if text and text in note:
            return value
        words = [word for word in re.findall(r"[a-z0-9]+", text) if len(word) > 2]
        if words and all(word in note for word in words):
            return value
        return None
    if isinstance(value, int) and not isinstance(value, bool):
        # The note has to give the number, or the field stays empty.
        return value if _number_stated(value, note) else None
    return value


def _codes(values: Any) -> Any:
    """Write a delivery number the way the office does: dl-1234.

    The model may drop the prefix or vary its case even when the note has it,
    so the format is fixed here, after the note has grounded the value.
    """
    if isinstance(values, dict):
        out = {}
        for key, value in values.items():
            if key == "delivery_id" and isinstance(value, str):
                match = DELIVERY_ID.fullmatch(value.strip())
                out[key] = f"dl-{match.group(1)}" if match else value
            else:
                out[key] = _codes(value)
        return out
    if isinstance(values, list):
        return [_codes(value) for value in values]
    return values


def _settle(values: dict[str, Any], note: str) -> dict[str, Any] | None:
    """Ground the record, then keep the one report it is really about.

    Inside a kind the records are alternatives -- a delivery either went
    through or it did not -- so only the first one that the note supports is
    kept, and its name becomes the kind the form shows. The name doubles as
    the enum value, which is why no separate translation is needed.
    """
    grounded = _stated(values, note)
    if not isinstance(grounded, dict):
        return None
    reports = [name for name, value in grounded.items() if isinstance(value, dict)]
    for name in reports[1:]:
        grounded.pop(name)
    if reports:
        grounded["kind"] = reports[0]
    return grounded or None


def _ask_kind(note: str) -> str | None:
    """Read the kind from the note, for when the form has no choice yet."""
    return _choose(note, ASK_KIND, _records(_SCHEMA))


# The number the note itself gives, for the hint below.
_NOTE_CODE = re.compile(r"\bdl[- ]?(\d{4})\b", re.IGNORECASE)


def _hint(schema: dict[str, Any], path: list[str], note: str) -> None:
    """Tell the model which record it must fill, and the note's own number.

    A model this small answers a record-shaped call with the driver alone, or
    drops the delivery number it can see. Making the record required and
    narrowing delivery_id to the number in the note leaves it no way to do
    either. Nothing is filled in here: the value is still the model's to write.
    """
    if len(path) < 2:
        return
    top = schema["properties"][path[0]]
    ref = top.get("$ref") or next(
        (x["$ref"] for x in top.get("anyOf", []) if "$ref" in x), None
    )
    if ref is None:
        return
    node = schema["$defs"][ref.rsplit("/", 1)[-1]]
    record = path[-1]
    node.setdefault("required", [])
    if record not in node["required"]:
        node["required"].append(record)

    prop = node["properties"][record]
    ref = prop.get("$ref") or next(
        (x["$ref"] for x in prop.get("anyOf", []) if "$ref" in x), None
    )
    if ref is None:
        return
    body = schema["$defs"][ref.rsplit("/", 1)[-1]]
    match = _NOTE_CODE.search(note)
    if match is None or "delivery_id" not in body["properties"]:
        return
    old = body["properties"]["delivery_id"]
    body["properties"]["delivery_id"] = {
        "type": "string",
        "enum": [f"dl-{match.group(1)}"],
    }
    if old.get("description"):
        body["properties"]["delivery_id"]["description"] = old["description"]
    body.setdefault("required", [])
    if "delivery_id" not in body["required"]:
        body["required"].append("delivery_id")


def prefill(
    note: str, kind: Kind | None = None, record: str | None = None
) -> dict[str, Any]:
    """Proposed `data` values, or {} when the assistant cannot help.

    `kind` and `record` are the choices already on the form. Passed in, they
    are trusted and that question is skipped; the walk starts below them.
    Omitted, each one is asked, and the fields below it are then the only ones
    offered.
    """
    text = note.strip()
    if not text:
        return {}

    name = kind if kind is not None else _ask_kind(text)
    if name is None or name not in BRANCHES:
        return {}

    path = [name]
    node = _resolve(_SCHEMA["properties"][name], _SCHEMA)
    # A question needs no reading: its record keeps the note itself. The code
    # picks that record, then tells the model what it is looking at; the model
    # still writes the field.
    question = name == "field_update" and _is_question(text)
    copying = False
    while records := _records(node):
        # The operator's choice at the first level, then the assistant's below.
        chosen = record if record in records else None
        if chosen is None and question and "query" in records:
            chosen = "query"
            copying = True
        if chosen is None:
            chosen = _choose(text, ASK_RECORD, records)
        if chosen is None:
            break
        path.append(chosen)
        node = _resolve(node["properties"][chosen], _SCHEMA)
        record = None

    try:
        schema = _branch_response(path)
        _hint(schema, path, text)
        system = HEAD
        if copying:
            system += (
                "The note is a question. Copy it word for word into query.\n\n"
            )
        system += "\n".join(_guide(schema, name))
        proposal = _chat(schema).invoke([SystemMessage(system), HumanMessage(text)])
    except Exception:
        return {}

    if not isinstance(proposal, dict):
        return {}
    values = _settle(proposal.get(name) or {}, text.lower())
    if not values:
        return {}
    return {"kind": name, name: _codes(values)}


def warmup(pause: float = 1.5, tries: int = 20) -> None:
    """Pay the one-time cost before an operator clicks Suggest.

    Compiling each schema into a grammar takes a moment on the first request
    and nothing afterwards, so it is spent here, in the background, while the
    operator is still typing. If the model never arrives the attempt is
    dropped; the first click then pays the cost itself.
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
        # Each question gets its own grammar, and so does each path answer:
        # a grammar compiles only the first time it is seen.
        _choose("warm up", ASK_KIND, _records(_SCHEMA))
        for name in BRANCHES:
            node = _resolve(_SCHEMA["properties"][name], _SCHEMA)
            records = _records(node, _SCHEMA)
            _choose("warm up", ASK_RECORD, records)
            for record in [None, *records]:
                schema = _branch_response([name] if record is None else [name, record])
                system = HEAD + "\n".join(_guide(schema, name))
                _chat(schema).invoke([SystemMessage(system), HumanMessage("warm up")])
    except Exception:
        pass
