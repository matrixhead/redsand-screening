#!/bin/sh
# The two model servers live beside the workbench in the same container, and
# both bind localhost, so only the workbench is reachable from outside.
# They are optional: if either cannot start, intake still works, just blank.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE/backend"

# The host hands the workbench its port as PORT, which can be 8080, so the
# models sit well clear of it and the API is told where to find them.
export LLAMA_PORT="${LLAMA_PORT:-18080}"
export EMBED_PORT="${EMBED_PORT:-18081}"
export LLAMA_URL="http://127.0.0.1:$LLAMA_PORT"
export EMBED_URL="http://127.0.0.1:$EMBED_PORT"

./ai/serve.sh &
./ai/serve-embed.sh &

# Search needs the reference documents embedded once. They have to exist first,
# which is the same seeding the workbench does on an empty volume. Both run
# before the workbench so the three never write to the database at the same
# time, and an index failure is ignored: search falls back to keyword matching.
.venv/bin/python -m app.seed

for _ in $(seq 1 30); do
  curl -sf -o /dev/null "$EMBED_URL/health" && break
  sleep 2
done
.venv/bin/python -m app.index_corpus || true

exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
