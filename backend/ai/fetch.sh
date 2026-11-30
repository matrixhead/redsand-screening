#!/bin/sh
# Fetch the local assistant: a llama.cpp server build and a tiny model.
# Everything lands beside this script; nothing is installed system-wide.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
BUILD=b12823
# The assistant is fine-tuned in-house for this schema: Qwen2.5-0.5B-Instruct
# with a merged LoRA, quantised to Q4_K_M. The file ships beside the app, so a
# build needs no network; set MODEL_URL to fetch it when it is missing.
MODEL=swiftroute-0.5b-q4_k_m.gguf
MODEL_URL=${MODEL_URL:-}
EMBED=bge-small-en-v1.5-q8_0.gguf

mkdir -p "$HERE/bin" "$HERE/models"

if [ ! -x "$HERE/bin/llama-server" ]; then
  echo "fetching llama.cpp $BUILD"
  curl -fL --progress-bar \
    "https://github.com/ggml-org/llama.cpp/releases/download/$BUILD/llama-$BUILD-bin-ubuntu-x64.tar.gz" \
    | tar -xz -C "$HERE/bin" --strip-components=1
fi

if [ ! -f "$HERE/models/$MODEL" ]; then
  if [ -z "$MODEL_URL" ]; then
    echo "missing $HERE/models/$MODEL; set MODEL_URL to fetch it" >&2
    exit 1
  fi
  echo "fetching $MODEL"
  curl -fL --progress-bar "$MODEL_URL" -o "$HERE/models/$MODEL"
fi

if [ ! -f "$HERE/models/$EMBED" ]; then
  echo "fetching $EMBED"
  curl -fL --progress-bar \
    "https://huggingface.co/CompendiumLabs/bge-small-en-v1.5-gguf/resolve/main/$EMBED" \
    -o "$HERE/models/$EMBED"
fi

echo "ready: $HERE/bin/llama-server"
