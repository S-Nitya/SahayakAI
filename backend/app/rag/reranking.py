import os
from functools import lru_cache


@lru_cache(maxsize=1)
def ranker():
    from sentence_transformers import CrossEncoder

    return CrossEncoder(
        os.getenv("RANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2"),
        device="cpu",
        max_length=512,
    )


def rank(q, rows):
    if not rows:
        return []
    scores = ranker().predict([(q, r["section"] + " " + r["text"]) for r in rows])
    return sorted(
        [dict(r, score=float(s)) for r, s in zip(rows, scores)],
        key=lambda r: -r["score"],
    )
