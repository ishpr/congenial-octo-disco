"""Optional Snowflake access. Off unless DATA_BACKEND=snowflake (app/config.py).

Three functions, no ORM:
  query(sql, params)   -> list of dicts (column names lowercased, like the SQLite rows)
  execute(sql, params) -> run a write
  load_seed()          -> (re)create the items table from data/seed.json

Auth is key-pair: SNOWFLAKE_PRIVATE_KEY_B64 holds the private key (base64 of the
PKCS8 DER bytes). Locally it comes from .env, deployed from AWS Secrets Manager.
One-time account setup: infra/snowflake_setup.sql.

SQL placeholders here are %s or %(name)s (SQLite uses ? and :name).

  python -m app.snowflake_client   -> load the seed into Snowflake and print it back
"""
import base64
import json

from app import config


class SnowflakeUnavailable(Exception):
    """Not configured, connector not installed, or the call failed."""


def connect():
    if not (config.SNOWFLAKE_ACCOUNT and config.SNOWFLAKE_PRIVATE_KEY_B64):
        raise SnowflakeUnavailable("SNOWFLAKE_ACCOUNT / SNOWFLAKE_PRIVATE_KEY_B64 are not set")
    try:
        import snowflake.connector  # only needed when Snowflake is used
    except ImportError as exc:
        raise SnowflakeUnavailable("pip install -r requirements-snowflake.txt") from exc
    return snowflake.connector.connect(
        account=config.SNOWFLAKE_ACCOUNT,
        user=config.SNOWFLAKE_USER,
        private_key=base64.b64decode(config.SNOWFLAKE_PRIVATE_KEY_B64),
        role=config.SNOWFLAKE_ROLE,
        warehouse=config.SNOWFLAKE_WAREHOUSE,
        database=config.SNOWFLAKE_DATABASE,
        schema=config.SNOWFLAKE_SCHEMA,
        login_timeout=15,
    )


def query(sql: str, params=None) -> list[dict]:
    try:
        conn = connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            cols = [c[0].lower() for c in cur.description]
            # str() dates/timestamps so rows are JSON-ready, same as SQLite
            return [
                {k: (v if isinstance(v, (int, float, str, bool, type(None))) else str(v))
                 for k, v in zip(cols, row)}
                for row in cur.fetchall()
            ]
        finally:
            conn.close()
    except SnowflakeUnavailable:
        raise
    except Exception as exc:
        raise SnowflakeUnavailable(str(exc)) from exc


def execute(sql: str, params=None) -> None:
    try:
        conn = connect()
        try:
            conn.cursor().execute(sql, params)
        finally:
            conn.close()
    except SnowflakeUnavailable:
        raise
    except Exception as exc:
        raise SnowflakeUnavailable(str(exc)) from exc


def load_seed() -> int:
    """Recreate the items table (same columns as app/db.py) from data/seed.json."""
    items = json.loads(config.SEED_PATH.read_text())["items"]
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute(
            "CREATE OR REPLACE TABLE items ("
            " id INTEGER AUTOINCREMENT, name STRING NOT NULL, status STRING NOT NULL,"
            " created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP())"
        )
        cur.executemany("INSERT INTO items (name, status) VALUES (%(name)s, %(status)s)", items)
    finally:
        conn.close()
    return len(items)


if __name__ == "__main__":
    print(f"Loaded {load_seed()} rows into {config.SNOWFLAKE_DATABASE}.{config.SNOWFLAKE_SCHEMA}.ITEMS")
    for row in query("SELECT * FROM items ORDER BY id"):
        print(row)
