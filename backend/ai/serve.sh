#!/bin/sh
# Run the assistant on localhost only. One slot, small context, a couple of
# threads: it must not crowd out intake on the same box.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)

exec "$HERE/bin/llama-server" \
  -m "$HERE/models/swiftroute-0.5b-q4_k_m.gguf" \
  --host 127.0.0.1 --port "${LLAMA_PORT:-8080}" \
  -c "${CTX:-2048}" -np 1 -b 128 -ub 128 \
  -t "${THREADS:-2}"
