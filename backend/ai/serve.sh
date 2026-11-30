#!/bin/sh
# Run the assistant on localhost only. One slot, small context, a couple of
# threads: it must not crowd out intake on the same box.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)

exec "$HERE/bin/llama-server" \
  -m "$HERE/models/LFM2.5-350M-Q4_K_M.gguf" \
  --host 127.0.0.1 --port "${LLAMA_PORT:-8080}" \
  -c "${CTX:-512}" -np 1 -b 128 -ub 128 \
  -t "${THREADS:-2}"
