"""Score the rewrite feature on held-out pairs, mechanically.

Run it against a base server and against the tuned server, then diff. The
checks are the ones that matter for a customer-facing message: every fact kept,
nothing added, no email wrapper, and the steer actually applied.

    LLAMA_URL=http://127.0.0.1:8091 python eval_rewrite.py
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

from app import rewrite  # noqa: E402
from validate_rewrite import check  # noqa: E402


def split_of(msg: str) -> str:
    words = msg.lower().split()
    sig = " ".join(words[:4]) + "|" + " ".join(words[-3:])
    return "train" if int(hashlib.sha1(sig.encode()).hexdigest(), 16) % 100 < 80 else "hold"


def main() -> int:
    pairs, seen = [], set()
    for line in open(ROOT / "data/rewrite.jsonl"):
        row = json.loads(line)
        key = " ".join(row["msg"].lower().split())
        if key in seen:
            continue
        seen.add(key)
        if split_of(key) == "hold":
            pairs.append(row)

    print(f"{len(pairs)} held-out pairs against {os.environ.get('LLAMA_URL', rewrite.URL)}")
    hits = Counter()
    started = time.time()
    for row in pairs:
        t0 = time.time()
        got = rewrite.rewrite(row["msg"], row.get("instruction"))
        problems = check({"msg": row["msg"], "target": got or ""}) if got else ["empty"]
        hits["ok"] += int(not problems)
        if problems:
            print(f"FAIL {problems} :: {row['msg'][:50]} -> {str(got)[:80]}")

    n = len(pairs)
    print(f"clean {hits['ok']}/{n}  mean {((time.time()-started)/max(n,1)):.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
