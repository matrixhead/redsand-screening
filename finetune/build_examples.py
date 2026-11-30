"""Turn labelled notes into the exact three calls `prefill` makes at runtime.

Each note becomes up to three training examples, built with the application's
own prompt builders, so the adapter sees what production sees:

    kind   -> _choose(note, ASK_KIND, _records(_SCHEMA))
    record -> _choose(note, ASK_RECORD, _records(kind_node))
    fields -> HEAD + _guide(schema, kind)

Rendering to text (chat template + special tokens) happens in render.py,
against the served GGUF, so training and inference share one template.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parent / "backend"
WORK = Path(os.environ.get("FINETUNE_WORK", ROOT / "work"))
sys.path.insert(0, str(BACKEND))
os.environ.setdefault("SWIFTROUTE_DB", "/tmp/finetune-build.db")

from app import prefill  # noqa: E402

FLOWS = [
    ("field_update", "delivery_completed"),
    ("field_update", "unsuccessful_delivery"),
    ("field_update", "delivery_delayed"),
    ("field_update", "query"),
    ("customer_ticket", "delivery_delayed"),
    ("customer_ticket", "cancellation_request"),
]

# The form pins drivers to their rows; the app passes these on startup.
prefill.configure({"driver": [f"Driver {n}" for n in range(1, 6)]})


def split_of(note: str) -> str:
    """Split by surface signature, not at random: paraphrases stay together."""
    words = note.lower().split()
    sig = " ".join(words[:4]) + "|" + " ".join(words[-3:])
    bucket = int(hashlib.sha1(sig.encode()).hexdigest(), 16) % 100
    return "train" if bucket < 80 else ("val" if bucket < 90 else "test")


def neg_path(note: str) -> tuple[str, str]:
    """A plausible path for a note that must leave every field empty."""
    bucket = int(hashlib.sha1(note.lower().encode()).hexdigest(), 16)
    return FLOWS[bucket % len(FLOWS)]


def examples(row: dict) -> list[dict]:
    note = row["note"]
    kind, record = row.get("kind"), row.get("record")
    fields = row.get("fields") or {}
    split = split_of(note)
    out = []

    if kind is None:
        kind, record = neg_path(note)
        fields = {}
    else:
        kinds = prefill._records(prefill._SCHEMA)
        system = "\n\n".join((prefill.ASK_KIND, "\n".join(
            f"{k}: {v}" if v else k for k, v in kinds.items()))) + "\n"
        out.append({"call": "kind", "system": system, "user": note,
                    "target": json.dumps({"choice": kind}, ensure_ascii=False),
                    "split": split, "flow": f"{kind}/{record}", "neg": False})

        node = prefill._resolve(prefill._SCHEMA["properties"][kind], prefill._SCHEMA)
        records = prefill._records(node, prefill._SCHEMA)
        system = "\n\n".join((prefill.ASK_RECORD, "\n".join(
            f"{k}: {v}" if v else k for k, v in records.items()))) + "\n"
        out.append({"call": "record", "system": system, "user": note,
                    "target": json.dumps({"choice": record}, ensure_ascii=False),
                    "split": split, "flow": f"{kind}/{record}", "neg": False})

    schema = prefill._branch_response([kind, record])
    body = dict(fields)
    body["kind"] = record
    system = prefill.HEAD + "\n".join(prefill._guide(schema, kind))
    out.append({"call": "fields", "system": system, "user": note,
                "target": json.dumps({kind: body}, ensure_ascii=False),
                "split": split, "flow": f"{kind}/{record}",
                "neg": row.get("kind") is None})
    return out


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    for line in open(ROOT / "data/prefill.jsonl"):
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        key = " ".join(row["note"].lower().split())
        if key in seen:
            continue
        seen.add(key)
        rows.append(row)

    built = [ex for row in rows for ex in examples(row)]
    out_path = WORK / "examples.jsonl"
    with open(out_path, "w") as f:
        for ex in built:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")

    counts, splits = {}, {}
    for ex in built:
        counts[ex["call"]] = counts.get(ex["call"], 0) + 1
        splits[ex["split"]] = splits.get(ex["split"], 0) + 1
    print(f"{len(rows)} notes -> {len(built)} examples {counts} splits {splits}")
    print(f"written {out_path}")


if __name__ == "__main__":
    main()
