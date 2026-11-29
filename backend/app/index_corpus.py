"""Build the reference index: chunk the documents, embed them, store vectors.

Run once after the documents are seeded, and again only when the corpus changes:

    uv run python -m app.index_corpus [--rebuild]

Embeddings come from the local llama.cpp server (see `ai/serve-embed.sh`), so
nothing leaves the machine. The vectors are normalised float32 blobs: search is
then a plain dot product, with no index server and no extra memory.
"""

import argparse
import hashlib
import json
import math
import os
import struct
import urllib.error
import urllib.request

from .db import connection

MODEL = "bge-small-en-v1.5"
EMBED_URL = os.environ.get("EMBED_URL", "http://127.0.0.1:8081")
WORDS = 140
OVERLAP = 20
BATCH = 8


def chunks(text: str) -> list[str]:
    """Split text into overlapping word windows that fit the model's 512 tokens."""
    words = text.split()
    if not words:
        return []
    out = []
    start = 0
    while start < len(words):
        out.append(" ".join(words[start : start + WORDS]))
        if start + WORDS >= len(words):
            break
        start += WORDS - OVERLAP
    return out


def document_chunks(
    name: str,
    corpus: str,
    summary: str,
    keywords: list[str],
    questions: list[str],
) -> list[str]:
    """The text actually embedded: the document, then its finding aids."""
    texts = chunks(f"{name}. {corpus}")
    if summary:
        texts.append(f"Summary: {summary}")
    if keywords:
        texts.append("Keywords: " + ", ".join(keywords))
    if questions:
        texts.append("Questions: " + " ".join(questions))
    return [text for text in texts if text.strip()]


def digest(texts: list[str]) -> str:
    """A hash over the exact chunk set, so unchanged documents are skipped."""
    hasher = hashlib.sha256(MODEL.encode())
    for text in texts:
        hasher.update(b"\x00")
        hasher.update(text.encode())
    return hasher.hexdigest()


def embed(texts: list[str]) -> list[list[float]]:
    body = json.dumps({"input": texts, "model": "bge"}).encode()
    request = urllib.request.Request(
        f"{EMBED_URL}/v1/embeddings",
        data=body,
        headers={"content-type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.load(response)
    return [row["embedding"] for row in payload["data"]]


def embed_all(texts: list[str]) -> list[list[float]]:
    """Embed in small batches, splitting a batch the server rejects."""
    if not texts:
        return []
    try:
        return embed(texts)
    except urllib.error.HTTPError:
        if len(texts) == 1:
            raise
        middle = len(texts) // 2
        return embed_all(texts[:middle]) + embed_all(texts[middle:])


def pack(vector: list[float]) -> tuple[int, bytes]:
    """Normalise and pack a vector so search is a dot product."""
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    values = [value / norm for value in vector]
    return len(values), struct.pack(f"<{len(values)}f", *values)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="re-embed every document even if its hash still matches",
    )
    args = parser.parse_args()

    with connection() as conn:
        rows = conn.execute(
            "SELECT c.id, c.name, c.corpus,"
            " e.summary, e.keywords, e.questions"
            " FROM internal_corpus c"
            " LEFT JOIN corpus_enrichment e ON e.corpus_id = c.id"
            " ORDER BY c.id"
        ).fetchall()
        if not rows:
            print("No documents to index. Seed the corpus first.")
            return

        existing = {
            row["corpus_id"]: (row["hash"], row["count"])
            for row in conn.execute(
                "SELECT corpus_id, hash, count(*) AS count FROM corpus_vectors"
                " WHERE model = ? GROUP BY corpus_id",
                (MODEL,),
            )
        }

        indexed = 0
        skipped = 0
        for row in rows:
            keywords = json.loads(row["keywords"] or "[]")
            questions = json.loads(row["questions"] or "[]")
            texts = document_chunks(
                row["name"], row["corpus"], row["summary"] or "", keywords, questions
            )
            if not texts:
                continue
            fingerprint = digest(texts)
            if (
                not args.rebuild
                and existing.get(row["id"]) == (fingerprint, len(texts))
            ):
                skipped += 1
                continue

            try:
                vectors = embed_all(texts)
            except (urllib.error.URLError, OSError) as error:
                raise SystemExit(
                    f"Cannot reach the embedding server at {EMBED_URL}."
                    f" Start it with ai/serve-embed.sh ({error})."
                )

            records = []
            for number, (text, vector) in enumerate(zip(texts, vectors)):
                dim, blob = pack(vector)
                records.append(
                    (row["id"], MODEL, fingerprint, number, dim, text, blob)
                )
            conn.execute(
                "DELETE FROM corpus_vectors WHERE corpus_id = ? AND model = ?",
                (row["id"], MODEL),
            )
            conn.executemany(
                "INSERT INTO corpus_vectors"
                " (corpus_id, model, hash, chunk, dim, text, vector)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                records,
            )
            indexed += 1

        # Keyword search mirrors the same documents, enrichment included.
        conn.execute("DELETE FROM corpus_fts")
        conn.executemany(
            "INSERT INTO corpus_fts (corpus_id, name, body) VALUES (?, ?, ?)",
            [
                (
                    row["id"],
                    row["name"],
                    " ".join(
                        [
                            row["name"],
                            row["corpus"],
                            row["summary"] or "",
                            " ".join(json.loads(row["keywords"] or "[]")),
                            " ".join(json.loads(row["questions"] or "[]")),
                        ]
                    ),
                )
                for row in rows
            ],
        )
        total = conn.execute(
            "SELECT count(*) FROM corpus_vectors WHERE model = ?", (MODEL,)
        ).fetchone()[0]
        print(
            f"indexed {indexed} documents, skipped {skipped},"
            f" {total} chunks stored"
        )


if __name__ == "__main__":
    main()
