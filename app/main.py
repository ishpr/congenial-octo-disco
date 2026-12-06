"""FastAPI app: JSON API under /api, static front end from /static,
reviewer walkthrough at /walkthrough."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import config, db, llm

STATIC = config.ROOT / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_and_seed()  # creates and seeds the SQLite file on first start
    yield


app = FastAPI(title="Penguin take-home", lifespan=lifespan)


@app.get("/health")
def health():
    with db.connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    return {"status": "ok", "items": count}


@app.get("/api/items")
def list_items():
    with db.connect() as conn:
        rows = conn.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [dict(r) for r in rows]


@app.get("/api/llm-check")
def llm_check():
    """One tiny LLM call so we can see whether the provider is wired up."""
    try:
        reply = llm.complete("Reply with the single word: ok", max_tokens=10)
        return {"available": True, "provider": config.LLM_PROVIDER, "reply": reply}
    except llm.LLMUnavailable as exc:
        return {"available": False, "provider": config.LLM_PROVIDER, "error": str(exc)}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/walkthrough")
def walkthrough():
    return FileResponse(STATIC / "walkthrough.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
