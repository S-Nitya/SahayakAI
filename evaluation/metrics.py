from statistics import mean, median


def measure(rows, gold, result, latency, similarity):
    hit = next((i for i, r in enumerate(rows, 1) if r["page"] == gold), 0)
    return dict(
        recall_at_3=int(0 < hit <= 3),
        mrr_at_10=1 / hit if hit else 0,
        correct_citation=int(any(r["page"] == gold for r in result["citations"])),
        verbatim_faithfulness=int(
            any(result["answer"] in r["quote"] for r in result["citations"])
        )
        if result["citations"]
        else None,
        answer_relevance=similarity,
        latency_ms=latency,
        answered=int(bool(result["citations"])),
    )


def summarize(data):
    out = {}
    for key in data[0]:
        vals = [d[key] for d in data if d[key] is not None]
        out[key] = round(mean(vals), 4) if vals else None
    out["median_ms"] = round(median(d["latency_ms"] for d in data), 2)
    return out
