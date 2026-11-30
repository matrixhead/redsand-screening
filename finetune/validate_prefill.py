"""Validate labelled notes against the app's own grounding rules.

The app's `_stated` is strict about strings but passes integers through, so the
numeric field is checked here instead. Anything this rejects would also be
rejected (or silently mangled) by the app at inference time.

    python validate_prefill.py data/prefill.jsonl
"""

import json
import re
import sys
from collections import Counter

FIELDS = {
    ("field_update", "delivery_completed"): {"delivery_id", "left_with"},
    ("field_update", "unsuccessful_delivery"): {"delivery_id", "reason"},
    ("field_update", "delivery_delayed"): {"delivery_id", "minutes_late", "reason"},
    ("field_update", "query"): {"query"},
    ("customer_ticket", "delivery_delayed"): {"delivery_id"},
    ("customer_ticket", "cancellation_request"): {"delivery_id"},
}

WORDS = {
    "five": 5, "ten": 10, "fifteen": 15, "twenty": 20, "twenty five": 25,
    "thirty": 30, "thirty five": 35, "forty": 40, "forty five": 45,
    "fifty": 50, "sixty": 60, "seventy": 70, "ninety": 90,
    "an hour": 60, "one hour": 60, "half an hour": 30, "half hour": 30,
    "a quarter of an hour": 15, "quarter of an hour": 15,
}

DELIVERY = re.compile(r"\bdl[- ]?(\d{4})\b", re.I)
LEAK = re.compile(r"\b(delivery_completed|unsuccessful_delivery|delivery_delayed|"
                  r"cancellation_request|field_update|customer_ticket|left_with|"
                  r"minutes_late)\b", re.I)


def norm(text: str) -> str:
    return " ".join(text.lower().replace("’", "'").split())


def content_words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9']+", norm(text)) if len(w) > 2]


def number_stated(value: int, note: str) -> bool:
    text = re.sub(r"\bdl[- ]?\d{4}\b|\b\d{1,2}:\d{2}\b", " ", note)
    if str(value) in text:
        return True
    for phrase, number in WORDS.items():
        if number == value and re.search(r"\b" + re.escape(phrase) + r"\b", note):
            return True
    return False


def check(row: dict) -> list[str]:
    bad = []
    note = norm(row.get("note") or "")
    kind, record = row.get("kind"), row.get("record")
    fields = row.get("fields") or {}

    if kind is None and record is None:
        if fields:
            bad.append("neg-with-fields")
        return bad
    if (kind, record) not in FIELDS:
        return [f"unknown-flow:{kind}/{record}"]
    if set(fields) - FIELDS[(kind, record)]:
        bad.append(f"extra-fields:{sorted(set(fields) - FIELDS[(kind, record)])}")
    if not note:
        return bad + ["empty-note"]
    if LEAK.search(note):
        bad.append("leaks-field-name")

    for key, value in fields.items():
        if key == "delivery_id":
            match = DELIVERY.search(str(value))
            if not match or match.group(1) not in note:
                bad.append("delivery-id-not-in-note")
        elif key == "minutes_late":
            if not isinstance(value, int) or not number_stated(value, note):
                bad.append("minutes-not-in-note")
        elif key == "query":
            if norm(str(value)) not in note:
                bad.append("query-not-verbatim")
        else:
            words = content_words(str(value))
            if words and not all(w in note for w in words):
                bad.append(f"{key}-not-grounded")
    return bad


def main(paths: list[str]) -> int:
    seen: Counter = Counter()
    rows = failures = 0
    for path in paths:
        for i, line in enumerate(open(path), 1):
            line = line.strip()
            if not line:
                continue
            rows += 1
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                failures += 1
                print(f"{path}:{i} bad-json {exc}")
                continue
            problems = check(row)
            key = norm(row.get("note") or "")
            if key:
                seen[key] += 1
                if seen[key] > 1:
                    problems.append("duplicate")
            if problems:
                failures += 1
                print(f"{path}:{i} {','.join(problems)} :: {row.get('note')}")
    print(f"\n{rows} rows, {failures} flagged, {rows - failures} clean")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["/dev/null"]))
