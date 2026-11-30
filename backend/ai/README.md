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

## Reference search

`bge-small-en-v1.5` embeds the office's reference documents and the operator's
search query. Build the index once after the documents are seeded:

```sh
cd .. && uv run python -m app.index_corpus
```

The vectors are stored in SQLite, so a search embeds only its own query. If the
embedding server is down, search falls back to keyword matching and still
answers; if the index has not been built, it scans the documents directly.

