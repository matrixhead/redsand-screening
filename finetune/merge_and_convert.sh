#!/bin/sh
# Merge a trained adapter into its base, convert to GGUF and quantise.
#
#   sh merge_and_convert.sh work/adapter work/base out/model.gguf Q4_K_M
#
# Merging matters: for some architectures llama.cpp applies a runtime LoRA
# incorrectly (LFM2 is one), so an adapter that looks right in PyTorch can
# score near zero when served. A merged model has no such gap.
set -eu

ADAPTER=${1:?adapter directory}
BASE=${2:?base HF checkpoint}
OUT=${3:?output gguf}
QUANT=${4:-Q4_K_M}

HERE=$(cd "$(dirname "$0")" && pwd)
APP=$(cd "$HERE/.." && pwd)
WORK=${FINETUNE_WORK:-$HERE/work}
VENDOR=${VENDOR:-$HERE/work/vendor}
PYTHON=${PYTHON:-python}

mkdir -p "$(dirname "$OUT")"
sh "$HERE/fetch_converters.sh"

echo "merging $ADAPTER into $BASE"
"$PYTHON" - "$ADAPTER" "$BASE" "$WORK/merged" <<'PY'
import sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

adapter, base, out = sys.argv[1:4]
model = PeftModel.from_pretrained(
    AutoModelForCausalLM.from_pretrained(base, dtype=torch.float16), adapter
).merge_and_unload()
model.save_pretrained(out, safe_serialization=True)
AutoTokenizer.from_pretrained(base).save_pretrained(out)
print("merged into", out)
PY

echo "converting to GGUF f16"
PYTHONPATH="$VENDOR/gguf-py" NO_LOCAL_GGUF=1 "$PYTHON" "$VENDOR/convert_hf_to_gguf.py" \
  "$WORK/merged" --outtype f16 --outfile "$WORK/merged.f16.gguf"

echo "quantising to $QUANT"
"$APP/backend/ai/bin/llama-quantize" "$WORK/merged.f16.gguf" "$OUT" "$QUANT"
ls -lh "$OUT"
