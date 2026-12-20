from pathlib import Path
from contextlib import contextmanager
import sqlite3, os, json
from fastapi import HTTPException


def root():
    path = Path(os.getenv("DATA_DIR", ".data"))
    path.mkdir(exist_ok=True, parents=True, mode=0o700)
    return path


@contextmanager
def database():
    conn = sqlite3.connect(root() / "app.sqlite", timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def setup():
    with database() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,owner TEXT,name TEXT,pages INTEGER,created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY,owner TEXT,documents TEXT,title TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY,conversation TEXT REFERENCES conversations(id) ON DELETE CASCADE,question TEXT,result TEXT,helpful INTEGER);
        CREATE INDEX IF NOT EXISTS docs_owner ON documents(owner);
        CREATE INDEX IF NOT EXISTS chats_owner ON conversations(owner);
        """)


def document(db, owner, id):
    row = db.execute(
        "SELECT id,name,pages,created FROM documents WHERE owner=? AND id=?",
        (owner, id),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Document not found.")
    return dict(row)


def thread(db, owner, id):
    row = db.execute(
        "SELECT id,documents,title,created FROM conversations WHERE owner=? AND id=?",
        (owner, id),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Conversation not found.")
    return dict(
        **dict(row),
        messages=[
            dict(
                id=m["id"],
                question=m["question"],
                helpful=m["helpful"],
                **json.loads(m["result"]),
            )
            for m in db.execute(
                "SELECT * FROM messages WHERE conversation=? ORDER BY rowid", (id,)
            )
        ],
    ) | {"documents": json.loads(row["documents"])}
