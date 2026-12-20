from .ingestion import store
from .embeddings import embed
from .reranking import rank
from collections import OrderedDict
from time import monotonic
import os, re

cache = OrderedDict()


def search(vector, doc, k=10):
    result = store().query(
        query_embeddings=[vector],
        where={"doc": doc},
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    return [
        dict(m, text=t, score=1 - d)
        for m, t, d in zip(
            result["metadatas"][0], result["documents"][0], result["distances"][0]
        )
    ]


def retrieve(q, docs):
    vector = embed([q])[0]
    scope = tuple(sorted(docs))
    now = monotonic()
    candidates = None
    for (ids, key), (ts, v, rows) in reversed(cache.items()):
        if (
            ids == scope
            and now - ts < 300
            and sum(a * b for a, b in zip(v, vector)) >= 0.985
            and re.findall(r"\d+", q) == re.findall(r"\d+", key)
        ):
            candidates = rows
            break
    if candidates is None:
        candidates = [r for doc in docs for r in search(vector, doc)]
        cache[scope, q] = (now, vector, candidates)
        if len(cache) > 64:
            cache.popitem(last=False)
    ranked = rank(q, candidates)
    return [r for r in ranked if r["score"] >= float(os.getenv("MIN_SCORE", "0"))][:4]


def forget(doc):
    for key in list(cache):
        if doc in key[0]:
            cache.pop(key, None)
