#!/bin/sh
# Fetch the local assistant: a llama.cpp server build and a tiny model.
# Everything lands beside this script; nothing is installed system-wide.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
BUILD=b12823
MODEL=SmolLM2-360M-Instruct-Q4_K_M.gguf

mkdir -p "$HERE/bin" "$HERE/models"

if [ ! -x "$HERE/bin/llama-server" ]; then
  echo "fetching llama.cpp $BUILD"
  curl -fL --progress-bar \
    "https://github.com/ggml-org/llama.cpp/releases/download/$BUILD/llama-$BUILD-bin-ubuntu-x64.tar.gz" \
    | tar -xz -C "$HERE/bin" --strip-components=1
fi

if [ ! -f "$HERE/models/$MODEL" ]; then
  echo "fetching $MODEL"
  curl -fL --progress-bar \
    "https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/resolve/main/$MODEL" \
    -o "$HERE/models/$MODEL"
fi

echo "ready: $HERE/bin/llama-server"
