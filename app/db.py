"""SQLite access. Plain sqlite3, no ORM: the schema is the SCHEMA string below
and the demo rows live in data/seed.json."""
import json
import sqlite3

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    status     TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row  # rows behave like dicts
    return conn


def init_and_seed(reset: bool = False) -> None:
    """Create tables and load data/seed.json. Safe to call on every start:
    it only seeds when the items table is empty (or when reset=True)."""
    if reset and config.DB_PATH.exists():
        config.DB_PATH.unlink()
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
            seed = json.loads(config.SEED_PATH.read_text())
            conn.executemany(
                "INSERT INTO items (name, status) VALUES (:name, :status)",
                seed["items"],
            )


if __name__ == "__main__":
    # python -m app.db   -> wipe and reseed the demo database
    init_and_seed(reset=True)
    print(f"Seeded {config.DB_PATH}")
