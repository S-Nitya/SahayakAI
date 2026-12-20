from fastapi.testclient import TestClient
from app.main import app
from app.rag import ingestion, retrieval
from .test_pipeline import pdf


def test_workflow(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    ingestion.store.cache_clear()
    with TestClient(app) as c:
        assert c.get("/health").status_code == 200
        assert c.get("/documents").status_code == 401
        c.headers["Authorization"] = "Bearer " + "a" * 64
        assert (
            c.post("/documents/upload", files={"file": ("a.pdf", b"bad")}).status_code
            == 422
        )
        ids = []
        for i in [1, 2]:
            data = pdf(
                "Group life policy",
                f"Dependent life insurance premium is ${i}.46 per member.",
            )
            res = c.post("/documents/upload", files={"file": (f"{i}.pdf", data)})
            assert res.status_code == 201, res.text
            id = res.json()["id"]
            ids.append(id)
            assert c.get("/documents/" + id).json()["pages"] == 2
            assert c.get("/documents/" + id + "/pdf").content == data
        assert len(c.get("/documents").json()) == 2
        selection = {"documents": ids}
        cid = c.post("/conversations", json=selection).json()["id"]
        msg = c.post(
            "/query",
            json={
                **selection,
                "conversation_id": cid,
                "question": "What is the dependent life insurance premium?",
            },
        ).json()
        assert msg["citations"][0]["page"] == 2
        assert (
            c.post(
                "/query",
                json={
                    **selection,
                    "conversation_id": cid,
                    "question": "How much is it?",
                },
            ).status_code
            == 200
        )
        assert len(c.get("/conversations/" + cid).json()["messages"]) == 2
        data = {"message_id": msg["id"], "helpful": True}
        assert c.post("/feedback", json=data).status_code == 200
        assert len(c.post("/compare", json=selection).json()) == 4
        c.headers["Authorization"] = "Bearer " + "b" * 64
        assert c.get("/documents").json() == []
        assert c.get("/documents/" + id + "/pdf").status_code == 404
        assert c.delete("/documents/" + id).status_code == 404
        assert c.post("/feedback", json=data).status_code == 404
        assert c.get("/conversations/" + cid).status_code == 404
        assert c.post("/compare", json=selection).status_code == 404
        c.headers["Authorization"] = "Bearer " + "a" * 64
        assert c.delete("/documents/" + id).status_code == 200
        assert c.get("/conversations").json() == []
        assert not (tmp_path / (id + ".pdf")).exists()
        assert all(id not in k[0] for k in retrieval.cache)
