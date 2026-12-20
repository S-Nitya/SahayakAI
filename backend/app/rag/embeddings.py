import os
from functools import lru_cache


@lru_cache(maxsize=1)
def encoder():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2"), device="cpu"
    )


def embed(texts):
    return (
        encoder()
        .encode(texts, normalize_embeddings=True, show_progress_bar=False)
        .tolist()
    )
