"""Mechanical checks for rewrite pairs: facts kept, nothing added, no wrapper.

    python validate_rewrite.py data/rewrite.jsonl
"""

import json
import re
import sys
from collections import Counter

DIGITS = re.compile(r"\d+")
ID = re.compile(r"\bdl[- ]?(\d{4})\b", re.I)
GREET = re.compile(r"^\s*(dear|hi|hello|good (morning|afternoon))\b", re.I)
SIGN = re.compile(r"\b(best regards|kind regards|regards|sincerely|many thanks)\b", re.I)
QUOTED = re.compile(r"^[\"'“”].*[\"'“”]$", re.S)


def check(row: dict) -> list[str]:
    msg, target = row.get("msg", ""), row.get("target", "")
    bad = []
    if not msg or not target:
        return ["empty"]
    if len(msg.split()) > 32:
        bad.append("msg-too-long")
    m, t = sorted(DIGITS.findall(msg)), sorted(DIGITS.findall(target))
    if m != t:
        bad.append(f"digits:{m}!={t}")
    if set(ID.findall(msg)) != set(ID.findall(target)):
        bad.append("delivery-id")
    if GREET.match(target):
        bad.append("greeting")
    if SIGN.search(target):
        bad.append("sign-off")
    if QUOTED.match(target):
        bad.append("quoted")
    ratio = len(target) / max(len(msg), 1)
    if not 0.5 <= ratio <= 1.6:
        bad.append(f"ratio:{ratio:.2f}")
    if target.strip() == msg.strip():
        bad.append("unchanged")
    return bad


def main(paths: list[str]) -> int:
    seen = Counter()
    rows = bad_rows = 0
    for path in paths:
        for i, line in enumerate(open(path), 1):
            line = line.strip()
            if not line:
                continue
            rows += 1
            row = json.loads(line)
            problems = check(row)
            key = " ".join(row.get("msg", "").lower().split())
            seen[key] += 1
            if seen[key] > 1:
                problems.append("duplicate")
            if problems:
                bad_rows += 1
                print(f"{path}:{i} {','.join(problems)} :: {row['msg'][:60]}")
    print(f"\n{rows} rows, {bad_rows} flagged, {rows - bad_rows} clean")
    return 1 if bad_rows else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
