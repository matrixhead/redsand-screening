#!/bin/sh
# Rebuild the assistant from the committed data and briefs.
#
#   uv venv .venv && . .venv/bin/activate
#   uv pip install torch --torch-backend=auto
#   uv pip install -r requirements.txt
#   sh run.sh
#
# Everything lands in work/ (git-ignored). The final model is written to
# ../backend/ai/models/swiftroute-0.5b-q4_k_m.gguf by default; override with
# OUT=... to keep it elsewhere.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
APP=$(cd "$HERE/.." && pwd)
WORK=${FINETUNE_WORK:-$HERE/work}
PYTHON=${PYTHON:-python}
BASE_ID=${BASE_ID:-Qwen/Qwen2.5-0.5B-Instruct}
RENDER_PORT=${RENDER_PORT:-8090}
QUANT=${QUANT:-Q4_K_M}
OUT=${OUT:-$APP/backend/ai/models/swiftroute-0.5b-q4_k_m.gguf}
SERVER_PID=

cleanup() {
  [ -n "$SERVER_PID" ] && kill "$SERVER_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "== dependencies"
"$PYTHON" - <<'PY'
import torch, peft, transformers, sentencepiece  # noqa: F401
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
print("transformers", transformers.__version__, "peft", peft.__version__)
PY

echo "== base checkpoint ($BASE_ID)"
"$PYTHON" - "$BASE_ID" "$WORK/base" <<'PY'
import sys
from huggingface_hub import snapshot_download
repo, local = sys.argv[1:3]
print(snapshot_download(repo, local_dir=local,
                        allow_patterns=["*.json", "*.safetensors", "*.txt"]))
PY

echo "== validate the committed data"
"$PYTHON" "$HERE/validate_prefill.py" "$HERE/data/prefill.jsonl"
"$PYTHON" "$HERE/validate_rewrite.py" "$HERE/data/rewrite.jsonl"

echo "== build training examples"
(cd "$HERE" && "$PYTHON" build_examples.py)
(cd "$HERE" && "$PYTHON" build_rewrite.py)

echo "== render with the served chat template"
RENDER_URL=${RENDER_URL:-http://127.0.0.1:$RENDER_PORT}
if ! curl -sf -o /dev/null "$RENDER_URL/health"; then
  sh "$HERE/fetch_converters.sh"
  if [ ! -f "$WORK/base.f16.gguf" ]; then
    echo "converting the base checkpoint for rendering"
    PYTHONPATH="$WORK/vendor/gguf-py" NO_LOCAL_GGUF=1 "$PYTHON" \
      "$WORK/vendor/convert_hf_to_gguf.py" "$WORK/base" \
      --outtype f16 --outfile "$WORK/base.f16.gguf"
  fi
  "$APP/backend/ai/bin/llama-server" -m "$WORK/base.f16.gguf" \
    --host 127.0.0.1 --port "$RENDER_PORT" -c 2048 -np 1 -t 2 \
    > "$WORK/render-server.log" 2>&1 &
  SERVER_PID=$!
  for _ in $(seq 1 60); do
    curl -sf -o /dev/null "$RENDER_URL/health" && break
    sleep 1
  done
fi

(cd "$HERE" && "$PYTHON" render.py --in "$WORK/examples.jsonl" --out "$WORK/render_prefill.jsonl")
(cd "$HERE" && "$PYTHON" render.py --in "$WORK/rewrite_examples.jsonl" --out "$WORK/render_rewrite.jsonl")
cat "$WORK/render_prefill.jsonl" "$WORK/render_rewrite.jsonl" > "$WORK/render_all.jsonl"

echo "== train"
(cd "$HERE" && "$PYTHON" train.py \
  --data "$WORK/render_all.jsonl" --base "$WORK/base" --out "$WORK/adapter" \
  --rank 16 --alpha 32 --epochs 2 --batch 2 --accum 8 --max-len 768)

echo "== merge and quantise"
sh "$HERE/merge_and_convert.sh" "$WORK/adapter" "$WORK/base" "$OUT" "$QUANT"

echo
echo "done: $OUT"
echo "Serve it with backend/ai/serve.sh; score it with eval_prefill.py / eval_rewrite.py"
echo "against a running server (LLAMA_URL=...)."
