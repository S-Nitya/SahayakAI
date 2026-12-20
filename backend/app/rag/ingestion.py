import os
from functools import lru_cache
from .embeddings import encoder, embed
from .chunking import chunks
from .pdf_processor import extract


@lru_cache(maxsize=1)
def store():
    import chromadb
    from chromadb.config import Settings

    db = chromadb.PersistentClient(
        path=os.path.join(os.getenv("DATA_DIR", ".data"), "vectors"),
        settings=Settings(anonymized_telemetry=False),
    )
    return db.get_or_create_collection(
        "policies_v2", metadata={"hnsw:space": "cosine"}, embedding_function=None
    )


def ingest(data, name, doc):
    count, pages = extract(data)
    rows = list(chunks(pages, name, encoder().tokenizer))
    if not rows or len(rows) > 1200:
        raise ValueError("Unsupported document size.")
    for j in range(0, len(rows), 64):
        batch = rows[j : j + 64]
        texts = [r.pop("text") for r in batch]
        store().upsert(
            ids=[f"{doc}-{j + i}" for i in range(len(batch))],
            documents=texts,
            embeddings=embed(
                [(r["section"][:90] + " " + t).strip() for r, t in zip(batch, texts)]
            ),
            metadatas=[dict(r, doc=doc) for r in batch],
        )
    return count


def remove(doc):
    store().delete(where={"doc": doc})
