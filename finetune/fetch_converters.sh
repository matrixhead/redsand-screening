#!/bin/sh
# llama.cpp's GGUF conversion scripts, pinned to the same commit the app serves.
# Vendored into work/vendor so the repository stays free of third-party source.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
BUILD=3ab385146
VENDOR=${VENDOR:-$HERE/work/vendor}

if [ -f "$VENDOR/convert_hf_to_gguf.py" ] && [ -d "$VENDOR/gguf-py" ]; then
  echo "converters already in $VENDOR"
  exit 0
fi

mkdir -p "$VENDOR"
echo "fetching llama.cpp $BUILD converters"
curl -fsL "https://github.com/ggml-org/llama.cpp/archive/$BUILD.tar.gz" -o "$VENDOR/src.tgz"
tar -xzf "$VENDOR/src.tgz" -C "$VENDOR"
SRC=$(ls -d "$VENDOR"/llama.cpp-* | head -1)
cp -r "$SRC/conversion" "$SRC/gguf-py" "$VENDOR/"
cp "$SRC/convert_hf_to_gguf.py" "$SRC/convert_lora_to_gguf.py" "$VENDOR/"
rm -rf "$SRC" "$VENDOR/src.tgz"
echo "ready: $VENDOR"
