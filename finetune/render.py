"""Render examples with the served model's own chat template.

The HF weights for some models ship no chat template, and the only version that
matters is the one llama.cpp will use. Every prompt is therefore rendered by a
running llama-server (`POST /apply-template`), so training and inference share
one template.

    RENDER_URL=http://127.0.0.1:8090 python render.py --in work/examples.jsonl --out work/render_prefill.jsonl
"""

import argparse
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = os.environ.get("RENDER_URL", "http://127.0.0.1:8090")
EOS = os.environ.get("RENDER_EOS", "<|im_end|>")


def render(item: dict) -> dict:
    messages = [{"role": "system", "content": item["system"]},
                {"role": "user", "content": item["user"]}]
    body = json.dumps({"messages": messages}).encode()
    req = urllib.request.Request(f"{URL}/apply-template", data=body,
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        prompt = json.load(response)["prompt"]
    out = {k: v for k, v in item.items() if k not in ("system", "user")}
    out["prompt"] = prompt
    out["completion"] = item["target"] + EOS
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", dest="dst", required=True)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    items = [json.loads(line) for line in open(args.src) if line.strip()]
    if args.limit:
        items = items[: args.limit]

    with ThreadPoolExecutor(max_workers=8) as pool:
        rendered = list(pool.map(render, items))

    with open(args.dst, "w") as f:
        for row in rendered:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    splits = {}
    for row in rendered:
        splits[row.get("split", "?")] = splits.get(row.get("split", "?"), 0) + 1
    longest = max(len(row["prompt"]) + len(row["completion"]) for row in rendered)
    print(f"{len(rendered)} rendered {splits} longest={longest} chars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
