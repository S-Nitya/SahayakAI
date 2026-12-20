"""Run from the repository root with python evaluation/evaluate.py."""

import sys, json, os, time, tempfile
from pathlib import Path
import pymupdf
from metrics import measure, summarize

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "backend"))
from app.rag import (
    ingestion,
    embeddings,
    reranking,
    retrieval,
    query_rewriting,
    generation,
)


def build():
    with pymupdf.open() as pdf:
        for c in cases:
            page = pdf.new_page()
            page.insert_textbox(
                (40, 60, 510, 600), c["title"].upper() + "\n" + c["text"]
            )
        return pdf.tobytes()


def run():
    os.environ.pop("OPENAI_API_KEY", None)
    ingestion.ingest(build(), "Synthetic group life.pdf", "benchmark")
    reranking.rank(
        "policy", retrieval.search(embeddings.embed(["life"])[0], "benchmark")
    )
    report = {}
    for mode in ["vector", "rerank", "rewrite"]:
        data = []
        for c in cases:
            for followup in [False, True]:
                raw = c["followup" if followup else "question"]
                history = [c] if followup else []
                start = time.perf_counter()
                q = query_rewriting.rewrite(raw, history) if mode == "rewrite" else raw
                rows = retrieval.search(embeddings.embed([q])[0], "benchmark")
                if mode != "vector":
                    rows = reranking.rank(q, rows)
                threshold = 0 if mode != "vector" else 0.25
                result = generation.generate(
                    q, [r for r in rows[:4] if r["score"] >= threshold]
                )
                elapsed = (time.perf_counter() - start) * 1000
                similarity = None
                if result["citations"]:
                    a, b = embeddings.embed(
                        [query_rewriting.rewrite(raw, history), result["answer"]]
                    )
                    similarity = sum(x * y for x, y in zip(a, b))
                data.append(measure(rows, c["page"], result, elapsed, similarity))
        report[mode] = summarize(data)
        print(mode, report[mode], flush=True)
    (root / "results").mkdir(exist_ok=True)
    (root / "results" / "benchmark.json").write_text(json.dumps(report, indent=2))


cases = json.loads((root / "dataset.json").read_text())
if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        os.environ["DATA_DIR"] = d
        run()
