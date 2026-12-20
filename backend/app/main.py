import os, time, logging, json
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .database.store import setup
from .api.routes import router
from .core.security import allowed


@asynccontextmanager
async def lifespan(app):
    setup()
    if os.getenv("PRELOAD") == "1":
        from .rag import ingestion, embeddings, reranking

        embeddings.encoder()
        reranking.ranker()
        ingestion.store()
    yield


app = FastAPI(title="SahayakAI", version="2.0", lifespan=lifespan)
app.include_router(router)


def error(status, message):
    return JSONResponse(
        {"error": {"status": status, "message": message}}, status_code=status
    )


@app.exception_handler(RequestValidationError)
async def validation(req, exc):
    return error(422, "Check your question and document selection.")


@app.exception_handler(HTTPException)
async def failed(req, exc):
    return error(exc.status_code, exc.detail)


@app.middleware("http")
async def guard(request: Request, call_next):
    start = time.monotonic()
    route = request.url.path
    if route != "/health" and not allowed(
        request.client.host if request.client else "local", route
    ):
        return error(429, "Too many requests. Try again in a minute.")
    if request.method == "POST":
        size = request.headers.get("content-length", "")
        if not size.isdigit():
            return error(411, "Content length required.")
        if int(size) > (11 * 1024**2 if route == "/documents/upload" else 16384):
            return error(413, "Request too large.")
    try:
        response = await call_next(request)
    except Exception as exc:
        logging.error(json.dumps(dict(event="failed", type=type(exc).__name__)))
        return error(503, "Service unavailable. Retry shortly.")
    response.headers["Cache-Control"] = "no-store"
    logging.getLogger("uvicorn.error").info(
        json.dumps(
            dict(
                method=request.method,
                status=response.status_code,
                ms=int((time.monotonic() - start) * 1000),
            )
        )
    )
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("FRONTEND_ORIGIN", "http://localhost:3000").split(","),
    allow_methods=["POST", "GET", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
