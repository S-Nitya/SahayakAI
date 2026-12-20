from .generation import generate
from .retrieval import retrieve
from .query_rewriting import rewrite
from threading import RLock

lock = RLock()


def ask(question, documents, history=()):
    q = rewrite(question, history)
    with lock:
        rows = retrieve(q, documents)
    return generate(q, rows)
