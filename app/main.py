"""FastAPI app: JSON API under /api, static front end from /static,
reviewer walkthrough at /walkthrough."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import audit, config, db, llm, snowflake_client

STATIC = config.ROOT / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_and_seed()  # creates and seeds the SQLite file on first start
    audit.init()  # audit_log table (app/audit.py)
    yield


app = FastAPI(title="Penguin take-home", lifespan=lifespan)
app.include_router(audit.router)  # GET /api/audit/{record_id}


@app.get("/health")
def health():
    with db.connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    # Always answered from SQLite so the load balancer check never depends on Snowflake.
    return {"status": "ok", "items": count, "data_backend": config.DATA_BACKEND}


@app.get("/api/items")
def list_items():
    if config.DATA_BACKEND == "snowflake":
        try:
            return snowflake_client.query(
                "SELECT id, name, status, created_at FROM items ORDER BY id")
        except snowflake_client.SnowflakeUnavailable as exc:
            raise HTTPException(502, f"Snowflake: {exc}")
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


@app.get("/api/snowflake-check")
def snowflake_check():
    """Tries Snowflake whatever DATA_BACKEND is, so the connection can be checked
    before flipping the switch."""
    try:
        row = snowflake_client.query(
            "SELECT CURRENT_DATABASE() AS database, CURRENT_WAREHOUSE() AS warehouse,"
            " (SELECT COUNT(*) FROM items) AS items")[0]
        return {"available": True, "data_backend": config.DATA_BACKEND, **row}
    except snowflake_client.SnowflakeUnavailable as exc:
        return {"available": False, "data_backend": config.DATA_BACKEND, "error": str(exc)}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/walkthrough")
def walkthrough():
    return FileResponse(STATIC / "walkthrough.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
