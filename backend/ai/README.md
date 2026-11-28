# Local assistant

Optional. Without it, the form is simply blank and saving works as always.

```sh
./fetch.sh   # llama.cpp build + 229 MB model, downloaded once
./serve.sh   # listens on 127.0.0.1:8080, one slot, 2 threads
```

Then run the backend as usual. Defaults already point at `127.0.0.1:8080`;
override with `LLAMA_URL` (and `LLAMA_MODEL` for servers that route by name).
Nothing leaves the machine.
