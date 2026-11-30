#!/bin/sh
# Embed the reference documents, and the search queries, on localhost only.
# Kept small: one slot, bge's 512-token window, a couple of threads. Without
# it, corpus search still runs on keywords.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)

exec "$HERE/bin/llama-server" \
  -m "$HERE/models/bge-small-en-v1.5-q8_0.gguf" \
  --host 127.0.0.1 --port "${EMBED_PORT:-8081}" \
  -c 512 -np 1 -b 512 -ub 512 \
  -t "${THREADS:-2}" \
  --embeddings --pooling cls
