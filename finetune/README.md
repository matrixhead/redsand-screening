# Fine-tuning the assistant

Rebuilds `backend/ai/models/swiftroute-0.5b-q4_k_m.gguf`: Qwen2.5-0.5B-Instruct
with a merged LoRA, trained for this workbench's two jobs — turning notes into
records, and rewriting messages without changing a fact.

Nothing here ships in the app image. The product only ever sees the GGUF, and
can still run blank if it is missing.

## What is committed

- `data/prefill.jsonl` — 490 labelled notes across the six flows, plus negatives.
- `data/rewrite.jsonl` — 330 message + instruction → rewrite pairs.
- `briefs/` — the prompts given to the data-writing agents, for regeneration.
- the scripts below.

The data is the model. If you change the schema, change `briefs/prefill.md`,
regenerate, and re-run the validator before training.

## Rebuild

```sh
cd finetune
uv venv .venv && . .venv/bin/activate
uv pip install torch --torch-backend=auto
uv pip install -r requirements.txt
sh run.sh
```

`run.sh` validates the data, builds the three training calls per note, renders
them with the served model's own chat template, trains, merges, converts and
quantises. It needs `backend/ai/bin/llama-server` and `llama-quantize`; run
`backend/ai/fetch.sh` first if they are absent. Roughly 40 minutes on a
4 GB GPU; CPU-only works but is slower.

Outputs land in `work/` (git-ignored):

| path | what |
|---|---|
| `work/examples.jsonl` | prefill training calls |
| `work/render_all.jsonl` | both tasks, rendered |
| `work/adapter/` | the LoRA, checkpoints, `state.json` |
| `work/merged/` + `.f16.gguf` | merged weights |

Override `OUT=...` to write the final GGUF somewhere else, and `QUANT=` to
change the quantisation (default `Q4_K_M`).

## Why the pipeline looks like this

- **Train and serve must share a template.** `render.py` asks a real
  llama-server for the prompt through `POST /apply-template`, because the HF
  checkpoint may ship no chat template and the server's is the one that counts.
- **Merge, never ship a runtime adapter.** llama.cpp applies LoRA to some
  architectures incorrectly — for LFM2 it produced an adapter that scored 0/12
  on notes it had trained on. A merged model has no such gap. Merging also
  means the app needs no request-level plumbing.
- **Gate on held-out notes.** Splits are by surface signature, not random, so
  paraphrases cannot leak across the split. `eval_prefill.py` reports
  per-feature counts and every failure; `eval_rewrite.py` checks facts, digits,
  wrappers and length.
- **Integers are grounded in the app**, so a delivery id cannot become a delay:
  `_stated` in `backend/app/prefill.py` rejects a number the note never gives.

## Measured

On 89 held-out notes and 62 held-out rewrites, against the previous bundled
model (LFM2.5-350M Q4):

| model | prefill | rewrite |
|---|---|---|
| LFM2.5-350M | 87/267 | 52/62 |
| Qwen2.5-0.5B base | 66/267 | 34/62 |
| **this model (Q4_K_M)** | **98/267** | **62/62** |

Serving footprint: ~450 MB resident, ~635 MB container including the embedder
and the API.

## Changing the data

1. Edit or add rows in `data/*.jsonl`.
2. `python validate_prefill.py data/prefill.jsonl` — must be 0 flagged.
3. `sh run.sh`.

To generate more data from scratch, use `briefs/` with a capable model, keep
one voice per agent, and validate the output with the scripts here before it
goes anywhere near training.
