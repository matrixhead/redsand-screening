"""Find the reference document that best answers a question.

Two signals are fused: embeddings from the local bge server, and keyword search
from the FTS5 index. Either alone is enough; together they cover both paraphrase
("parcel not delivered" vs "failed delivery") and exact terms ("R-03", "COD").

If the embedding server is down, keyword search answers. If the index has not
been built yet, a plain scan of the documents still answers. Nothing here blocks
the operator.
"""

import json
import os
import re
import sqlite3
import struct
import urllib.error
import urllib.request

from .db import connection

MODEL = "bge-small-en-v1.5"
EMBED_URL = os.environ.get("EMBED_URL", "http://127.0.0.1:8081")
PREFIX = "Represent this sentence for searching relevant passages: "
FUSION = 60
SNIPPET = 320
# Relevant questions score well above this; stray words land near 0.55. The
# floor only applies when no keyword matched, so a paraphrase always survives.
MIN_SIMILARITY = 0.6
# A rare query word in a document's title is a strong sign: "damaged" names one
# guide, while "delivery" names half the corpus. The boost only fires for words
# found in two titles or fewer.
TITLE_BOOST = 2.0
# Keywords are a weaker signal than meaning: documents repeat common words like
# "parcel" constantly, which makes plain BM25 over-confident. The boost above
# handles the exact terms that matter, notably route codes.
LEXICAL_WEIGHT = 0.3

# Words too common to narrow a search; the content words carry it.
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "for", "of", "to", "in", "on", "at",
    "is", "are", "was", "were", "be", "been", "do", "does", "did", "how", "what",
    "when", "where", "which", "who", "why", "can", "could", "should", "would",
    "will", "i", "we", "you", "my", "our", "your", "it", "this", "that", "with",
    "from", "about", "if", "me", "us", "them", "they", "he", "she", "his", "her",
    "there", "here", "get", "got", "need", "needs",
}


def _embed(text: str) -> list[float]:
    body = json.dumps({"input": [PREFIX + text], "model": "bge"}).encode()
    request = urllib.request.Request(
        f"{EMBED_URL}/v1/embeddings",
        data=body,
        headers={"content-type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)["data"][0]["embedding"]


def _normalise(vector: list[float]) -> list[float]:
    norm = sum(value * value for value in vector) ** 0.5 or 1.0
    return [value / norm for value in vector]


def _dense(query: str) -> dict[int, tuple[float, str]]:
    """Best-scoring chunk per document, or nothing if the model is unavailable."""
    try:
        query_vector = _normalise(_embed(query))
    except (urllib.error.URLError, OSError, ValueError, KeyError, TypeError):
        return {}

    scores: dict[int, tuple[float, str]] = {}
    bodies: dict[int, tuple[float, str]] = {}
    with connection() as conn:
        rows = conn.execute(
            "SELECT corpus_id, dim, text, vector FROM corpus_vectors WHERE model = ?",
            (MODEL,),
        ).fetchall()
    for row in rows:
        values = struct.unpack(f"<{row['dim']}f", row["vector"])
        score = sum(a * b for a, b in zip(query_vector, values))
        current = scores.get(row["corpus_id"])
        if current is None or score > current[0]:
            scores[row["corpus_id"]] = (score, row["text"])
        # The snippet should quote the document, not the generated questions.
        if not row["text"].startswith(("Summary: ", "Keywords: ", "Questions: ")):
            best = bodies.get(row["corpus_id"])
            if best is None or score > best[0]:
                bodies[row["corpus_id"]] = (score, row["text"])
    return {
        doc_id: (score, bodies[doc_id][1] if doc_id in bodies else text)
        for doc_id, (score, text) in scores.items()
    }


def _terms(query: str) -> list[str]:
    return [
        term
        for term in re.findall(r"[a-z0-9]+", query.lower())
        if len(term) > 2 and term not in STOPWORDS
    ]


def _lexical(query: str) -> list[int]:
    """Document ids by keyword rank, exact codes first, best first."""
    found: list[int] = []

    # Route and delivery codes ("R-03", "2580") are split away by the FTS
    # tokenizer, so look for them in the text itself.
    for code in re.findall(r"\b[a-z]{1,3}-?\d{1,5}\b", query.lower()):
        compact = code.replace("-", "")
        with connection() as conn:
            rows = conn.execute(
                "SELECT id FROM internal_corpus"
                " WHERE upper(name) LIKE ? OR upper(name) LIKE ?"
                " OR upper(corpus) LIKE ? OR upper(corpus) LIKE ?"
                " ORDER BY id",
                (
                    f"%{code.upper()}%",
                    f"%{compact.upper()}%",
                    f"%{code.upper()}%",
                    f"%{compact.upper()}%",
                ),
            ).fetchall()
        found.extend(row["id"] for row in rows if row["id"] not in found)

    terms = _terms(query)
    if not terms:
        return found
    match = " OR ".join(f'"{term}"' for term in terms)
    with connection() as conn:
        try:
            rows = conn.execute(
                "SELECT corpus_id FROM corpus_fts"
                " WHERE corpus_fts MATCH ? ORDER BY rank LIMIT 20",
                (match,),
            ).fetchall()
        except sqlite3.OperationalError:
            return found
    found.extend(row["corpus_id"] for row in rows if row["corpus_id"] not in found)
    return found


def _like(query: str, limit: int) -> list[dict]:
    """Last resort when neither index is present: scan the documents."""
    terms = _terms(query)[:6]
    if not terms:
        return []
    where = " OR ".join(
        "(c.name LIKE ? OR c.corpus LIKE ? OR e.keywords LIKE ? OR e.questions LIKE ?)"
        for _ in terms
    )
    params: list[str] = []
    for term in terms:
        pattern = f"%{term}%"
        params.extend([pattern, pattern, pattern, pattern])
    with connection() as conn:
        rows = conn.execute(
            "SELECT c.id, c.name, c.corpus, e.summary, e.keywords, e.questions"
            " FROM internal_corpus c"
            " LEFT JOIN corpus_enrichment e ON e.corpus_id = c.id"
            f" WHERE {where} LIMIT ?",
            (*params, limit),
        ).fetchall()
    return [_result(row, row["corpus"], 1.0) for row in rows]


def _title_boost(query: str) -> dict[int, float]:
    """Extra weight when a word from the query names only a guide or two."""
    terms = _terms(query)
    if not terms:
        return {}
    with connection() as conn:
        rows = conn.execute("SELECT id, name FROM internal_corpus").fetchall()
    titles = {row["id"]: row["name"].lower() for row in rows}
    frequency = {
        term: sum(1 for title in titles.values() if term in title) for term in terms
    }
    boost = {}
    for doc_id, title in titles.items():
        rare = [term for term in terms if term in title and 0 < frequency[term] <= 2]
        if rare:
            boost[doc_id] = TITLE_BOOST * len(rare) / FUSION
    return boost


def _result(row: sqlite3.Row, snippet: str, score: float) -> dict:
    text = " ".join(snippet.split())
    # A chunk can start mid-sentence; the ellipsis says it is an excerpt.
    if text[:1].islower():
        text = "… " + text
    if len(text) > SNIPPET:
        text = text[:SNIPPET].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    return {
        "id": row["id"],
        "name": row["name"],
        "snippet": text,
        "score": round(score, 6),
        "summary": row["summary"] or "",
        "keywords": json.loads(row["keywords"] or "[]"),
        "questions": json.loads(row["questions"] or "[]"),
    }


def search(query: str, limit: int = 5) -> list[dict]:
    """Return the documents that best match `query`, best first."""
    query = " ".join(query.split())
    if not query:
        return []

    dense = _dense(query)
    lexical = _lexical(query)

    best_dense = max((score for score, _ in dense.values()), default=0.0)
    # No embeddings and no keyword index: the index was never built, or the
    # embedding server is down. Scan the documents instead of giving up.
    if not dense and not lexical:
        return _like(query, limit)
    if not lexical and best_dense < MIN_SIMILARITY:
        return []

    fused: dict[int, float] = {}
    for rank, (doc_id, _) in enumerate(
        sorted(dense.items(), key=lambda item: item[1][0], reverse=True)[:20]
    ):
        fused[doc_id] = fused.get(doc_id, 0.0) + 1.0 / (FUSION + rank)
    for rank, doc_id in enumerate(lexical[:20]):
        fused[doc_id] = fused.get(doc_id, 0.0) + LEXICAL_WEIGHT / (FUSION + rank)
    for doc_id, bonus in _title_boost(query).items():
        fused[doc_id] = fused.get(doc_id, 0.0) + bonus

    if not fused:
        return _like(query, limit)

    best = sorted(fused.items(), key=lambda item: item[1], reverse=True)[:limit]
    ids = [doc_id for doc_id, _ in best]
    marks = ", ".join("?" for _ in ids)
    with connection() as conn:
        rows = conn.execute(
            "SELECT c.id, c.name, c.corpus, e.summary, e.keywords, e.questions"
            " FROM internal_corpus c"
            " LEFT JOIN corpus_enrichment e ON e.corpus_id = c.id"
            f" WHERE c.id IN ({marks})",
            ids,
        ).fetchall()
    by_id = {row["id"]: row for row in rows}

    results = []
    for doc_id, score in best:
        row = by_id.get(doc_id)
        if row is None:
            continue
        snippet = dense[doc_id][1] if doc_id in dense else row["corpus"]
        results.append(_result(row, snippet, score))
    return results
