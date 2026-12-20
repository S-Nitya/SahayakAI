import pymupdf, pytest
from app.rag.pdf_processor import extract
from app.rag.chunking import chunks
from app.rag.query_rewriting import rewrite
from app.rag.generation import generate, FALLBACK
from app.rag.citations import validate, Response
from app.rag import ingestion, embeddings, pipeline, retrieval


def pdf(*pages):
    with pymupdf.open() as doc:
        for text in pages:
            doc.new_page().insert_text((50, 60), text)
        return doc.tobytes()


def test_pdf():
    assert extract(pdf("First", "Second")) == (2, [(1, "First"), (2, "Second")])
    for bad in [b"bad", pdf(""), b"%PDF-invalid"]:
        with pytest.raises(ValueError):
            extract(bad)


def test_rewrite():
    assert "premiums" in rewrite(
        "What about them?", [{"question": "What are premiums?"}]
    )


def test_grounding(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert generate("missing", [])["answer"] == FALLBACK
    rows = [dict(doc="abc", name="Life", page=2, text="Dependent premium is $1.46.")]
    for answer, quote, ok in [
        ("It is $1.46", "premium is $1.46", True),
        ("It is $1.47", "premium is $1.46", False),
        ("No", "invented", False),
    ]:
        assert (
            bool(
                validate(
                    Response(answer=answer, evidence=[dict(index=0, quote=quote)]), rows
                )
            )
            == ok
        )


def test_real(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    ingestion.store.cache_clear()
    tok = embeddings.encoder().tokenizer
    rows = list(chunks([(1, "premium " * 800)], "demo", tok))
    assert all(len(tok.encode(r["text"])) <= 192 for r in rows)
    assert len(embeddings.embed(["life"])[0]) == 384
    ingestion.ingest(
        pdf("Group Life", "Dependent life insurance premium is $1.46 per member."),
        "demo",
        "policy",
    )
    result = pipeline.ask("What is the dependent life insurance premium?", ["policy"])
    assert "1.46" in result["answer"] and result["citations"][0]["page"] == 2
    assert not pipeline.ask("Who won the cricket match?", ["policy"])["citations"]
    ingestion.remove("policy")
    retrieval.forget("policy")
    assert not ingestion.store().get(where={"doc": "policy"})["ids"]
