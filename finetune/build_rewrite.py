"""Build rewrite examples exactly as `rewrite()` calls the model.

The three shapes are copied from the application: the plain SYSTEM prompt, the
short FRIENDLY one, and the operator's steer folded into the generic system
line. "start with" / "end with" / "mention that" never reach the model (the app
applies those itself), so they are not trained.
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

from app import rewrite as rw  # noqa: E402


def messages(msg: str, instruction: str | None) -> tuple[str, str]:
    if instruction is None:
        return rw.SYSTEM, f"Rewrite this message:\n\n{msg}"
    if rw._FRIENDLY.search(instruction) and not rw._LESS.search(instruction):
        return rw.FRIENDLY, msg
    system = (
        "Rewrite this customer message in professional English. "
        f"{instruction}. Keep all numbers, names and times. "
        "Reply with the whole message only."
    )
    return system, msg


def split_of(msg: str) -> str:
    words = msg.lower().split()
    sig = " ".join(words[:4]) + "|" + " ".join(words[-3:])
    bucket = int(hashlib.sha1(sig.encode()).hexdigest(), 16) % 100
    return "train" if bucket < 80 else ("val" if bucket < 90 else "test")


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    for line in open(ROOT / "data/rewrite.jsonl"):
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        key = " ".join(row["msg"].lower().split())
        if key in seen:
            continue
        seen.add(key)
        rows.append(row)

    out = []
    for row in rows:
        system, user = messages(row["msg"], row.get("instruction"))
        out.append({"call": "rewrite", "system": system, "user": user,
                    "target": row["target"], "split": split_of(row["msg"]),
                    "flow": row.get("family", "rewrite"),
                    "instruction": row.get("instruction")})

    out_path = WORK / "rewrite_examples.jsonl"
    with open(out_path, "w") as f:
        for ex in out:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")

    splits = {}
    for ex in out:
        splits[ex["split"]] = splits.get(ex["split"], 0) + 1
    print(f"{len(rows)} pairs -> {len(out)} examples splits {splits}")
    print(f"written {out_path}")


if __name__ == "__main__":
    main()
