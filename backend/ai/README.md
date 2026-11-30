# Local assistant

Optional. Without it, the form is simply blank and saving works as always.

```sh
./fetch.sh        # llama.cpp build, the chat model and the embedding model
./serve.sh        # assistant on 127.0.0.1:8080, one slot, 2 threads
./serve-embed.sh  # embeddings on 127.0.0.1:8081, one slot, 2 threads
```

Then run the backend as usual. Defaults already point at `127.0.0.1:8080`;
override with `LLAMA_URL` (and `LLAMA_MODEL` for servers that route by name).
The ports the scripts bind can be moved with `LLAMA_PORT` and `EMBED_PORT`;
the container uses 18080 and 18081 so the workbench can keep its own port.
Nothing leaves the machine.

## The model

`models/swiftroute-0.5b-q4_k_m.gguf` is a Qwen2.5-0.5B-Instruct with a merged
LoRA, trained on synthetic notes generated for this schema and on message
rewrites, then quantised to Q4_K_M (380 MB, ~450 MB resident). It serves both
features from one process at a 2048-token context.

It ships with the repository, so `fetch.sh` only downloads llama.cpp and the
embedding model. To build without the file, set `MODEL_URL` and `fetch.sh` will
pull it instead; `git` is not used for it.

Measured on 89 held-out notes and 62 held-out rewrites: 96/267 prefill checks
and 62/62 rewrites with every fact preserved. The previous bundled model
(LFM2.5-350M) scored 87/267 and 52/62. Fine-tuning notes live outside the repo;
the adapter was trained in fp16 and merged before conversion because llama.cpp
applies LoRA to this architecture incorrectly.

## Reference search

`bge-small-en-v1.5` embeds the office's reference documents and the operator's
search query. Build the index once after the documents are seeded:

```sh
cd .. && uv run python -m app.index_corpus
```

The vectors are stored in SQLite, so a search embeds only its own query. If the
embedding server is down, search falls back to keyword matching and still
answers; if the index has not been built, it scans the documents directly.

