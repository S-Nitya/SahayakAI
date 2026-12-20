from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from typing import Annotated
from uuid import uuid4
import json, os
from ..core.security import owner
from ..database.store import database, root, document, thread
from ..schemas.models import Selection, Compare, Query, Feedback, Id
from ..rag import pipeline, ingestion, retrieval

router = APIRouter()
User = Annotated[str, Depends(owner)]


@router.get("/health")
def health():
    with database() as db:
        db.execute("select 1 from documents limit 1")
    return {
        "status": "ok",
        "mode": "generated" if os.getenv("OPENAI_API_KEY") else "extractive",
    }


@router.post("/documents/upload", status_code=201)
def upload(file: UploadFile, user: User):
    name = (file.filename or "").replace("\\", "/").split("/")[-1]
    if not name.lower().endswith(".pdf") or len(name) > 180:
        raise HTTPException(422, "Choose a PDF with a shorter filename.")
    data = file.file.read(10 * 1024**2 + 1)
    if len(data) > 10 * 1024**2:
        raise HTTPException(413, "10 MB limit exceeded.")
    id = uuid4().hex
    path = root() / (id + ".pdf")
    with pipeline.lock, database() as db:
        if (
            db.execute(
                "select count(*) from documents where owner=?", (user,)
            ).fetchone()[0]
            >= 20
        ):
            raise HTTPException(409, "Workspace full. Delete a policy first.")
        try:
            pages = ingestion.ingest(data, name, id)
            path.write_bytes(data)
            db.execute(
                "INSERT INTO documents(id,owner,name,pages) VALUES(?,?,?,?)",
                (id, user, name, pages),
            )
            db.commit()
        except Exception as exc:
            path.unlink(missing_ok=True)
            if ingestion.store.cache_info().currsize:
                ingestion.remove(id)
            if isinstance(exc, ValueError):
                raise HTTPException(422, str(exc)[:120]) from exc
            raise
        return document(db, user, id)


@router.get("/documents")
def documents(user: User):
    with database() as db:
        return [
            dict(r)
            for r in db.execute(
                "select id,name,pages,created from documents where owner=? order by rowid desc",
                (user,),
            )
        ]


@router.get("/documents/{id}")
def get(id: Id, user: User):
    with database() as db:
        return document(db, user, id)


@router.get("/documents/{id}/pdf")
def pdf(id: Id, user: User):
    with database() as db:
        document(db, user, id)
    return FileResponse(root() / (id + ".pdf"), media_type="application/pdf")


@router.delete("/documents/{id}")
def delete(id: Id, user: User):
    with pipeline.lock, database() as db:
        document(db, user, id)
        ingestion.remove(id)
        retrieval.forget(id)
        (root() / (id + ".pdf")).unlink(missing_ok=True)
        db.execute(
            "DELETE FROM conversations WHERE owner=? AND EXISTS (SELECT 1 FROM json_each(documents) WHERE value=?)",
            (user, id),
        )
        db.execute("DELETE FROM documents WHERE id=?", (id,))
    return {"deleted": id}


def create(db, user, ids, title):
    for doc in ids:
        document(db, user, doc)
    id = uuid4().hex
    db.execute(
        "INSERT INTO conversations(id,owner,documents,title) VALUES(?,?,?,?)",
        (id, user, json.dumps(ids), title),
    )
    return id


@router.post("/conversations", status_code=201)
def start(body: Selection, user: User):
    with database() as db:
        return thread(db, user, create(db, user, body.documents, "New conversation"))


@router.get("/conversations")
def conversations(user: User):
    with database() as db:
        return [
            dict(r) | {"documents": json.loads(r["documents"])}
            for r in db.execute(
                "SELECT id,title,documents,created FROM conversations WHERE owner=? ORDER BY created DESC,rowid DESC",
                (user,),
            )
        ]


@router.get("/conversations/{id}")
def messages(id: Id, user: User):
    with database() as db:
        return thread(db, user, id)


@router.post("/query")
def query(body: Query, user: User):
    with database() as db:
        for doc in body.documents:
            document(db, user, doc)
        history = []
        cid = body.conversation_id
        if cid:
            chat = thread(db, user, cid)
            if chat["documents"] != body.documents:
                raise HTTPException(409, "Start a new conversation for these policies.")
            history = chat["messages"]
    result = pipeline.ask(body.question, body.documents, history)
    mid = uuid4().hex
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        if not cid:
            cid = create(db, user, body.documents, body.question[:90])
        else:
            thread(db, user, cid)
        db.execute(
            "UPDATE conversations SET created=CURRENT_TIMESTAMP,title=CASE WHEN title='New conversation' THEN ? ELSE title END WHERE id=?",
            (body.question[:90], cid),
        )
        db.execute(
            "INSERT INTO messages(id,conversation,question,result) VALUES(?,?,?,?)",
            (mid, cid, body.question, json.dumps(result)),
        )
    return dict(**result, id=mid, conversation_id=cid, question=body.question)


@router.post("/feedback")
def feedback(body: Feedback, user: User):
    with database() as db:
        if not db.execute(
            "UPDATE messages SET helpful=? WHERE id=? AND conversation IN (SELECT id FROM conversations WHERE owner=?)",
            (body.helpful, body.message_id, user),
        ).rowcount:
            raise HTTPException(404, "Message not found.")
    return body


@router.post("/compare")
def compare(body: Compare, user: User):
    with database() as db:
        for doc in body.documents:
            document(db, user, doc)
    topics = {
        "Coverage": "What is the coverage amount or sum insured?",
        "Eligibility": "Who is eligible for insurance?",
        "Exclusions": "What exclusions or events are not covered?",
        "Benefits": "What benefits are payable on death?",
    }
    return {
        topic: [pipeline.ask(q, [doc]) for doc in body.documents]
        for topic, q in topics.items()
    }
