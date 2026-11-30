"""Score the prefill pipeline end to end on held-out notes.

Calls the application's own `prefill()` against whatever server LLAMA_URL
points at, so the grammar, the walk and the grounding guards all take part.
Run it twice — base server and tuned server — and diff the reports.

    LLAMA_URL=http://127.0.0.1:8091 python eval_prefill.py
"""

import hashlib
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = Path(os.environ.get("FINETUNE_WORK", ROOT / "work"))
sys.path.insert(0, str(ROOT.parent / "backend"))

from app import prefill  # noqa: E402


def split_of(note: str) -> str:
    words = note.lower().split()
    sig = " ".join(words[:4]) + "|" + " ".join(words[-3:])
    return "train" if int(hashlib.sha1(sig.encode()).hexdigest(), 16) % 100 < 80 else "hold"


def normalise(value):
    if isinstance(value, dict):
        return {k: normalise(v) for k, v in sorted(value.items()) if v not in (None, {}, "")}
    if isinstance(value, str):
        return " ".join(value.lower().split())
    return value


def main() -> int:
    notes, seen = [], set()
    for line in open(ROOT / "data/prefill.jsonl"):
        row = json.loads(line)
        key = " ".join(row["note"].lower().split())
        if key in seen or split_of(key) != "hold":
            continue
        seen.add(key)
        notes.append(row)

    prefill.configure({"driver": [f"Driver {n}" for n in range(1, 6)]})
    print(f"{len(notes)} held-out notes against {os.environ.get('LLAMA_URL', prefill.URL)}")

    hits = Counter()
    failures = []
    started = time.time()
    for row in notes:
        truth_kind, truth_record = row.get("kind"), row.get("record")
        truth_fields = row.get("fields") or {}
        t0 = time.time()
        try:
            got = prefill.prefill(row["note"])
        except Exception as exc:
            got = {"error": str(exc)}
        seconds = time.time() - t0

        got_kind = got.get("kind")
        body = got.get(got_kind) if got_kind else {}
        got_record = (body or {}).get("kind")
        got_fields = {k: v for k, v in (body or {}).items() if k != "kind"}

        if truth_kind is None:
            ok_kind = ok_record = ok_fields = got == {}
        else:
            ok_kind = got_kind == truth_kind
            ok_record = got_record == truth_record
            ok_fields = normalise(got_fields) == normalise(truth_fields)

        for key, ok in (("kind", ok_kind), ("record", ok_record), ("fields", ok_fields)):
            hits[key] += int(ok)
        if not (ok_kind and ok_record and ok_fields):
            failures.append({"note": row["note"], "got": got, "s": round(seconds, 1)})

    n = len(notes)
    print(f"kind {hits['kind']}/{n}  record {hits['record']}/{n}  "
          f"fields {hits['fields']}/{n}  total {sum(hits.values())}/{3*n}  "
          f"mean {((time.time()-started)/max(n,1)):.1f}s")
    WORK.mkdir(parents=True, exist_ok=True)
    out = Path(os.environ.get("EVAL_OUT", WORK / "eval_prefill.json"))
    with open(out, "w") as f:
        json.dump({"n": n, "hits": dict(hits), "failures": failures}, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
