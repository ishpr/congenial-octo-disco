"""All runtime configuration in one place. Every value comes from an env var
with a default that works for local demo runs (see .env.example)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# SQLite file. Created and seeded on first start if it does not exist.
DB_PATH = Path(os.getenv("DB_PATH", ROOT / "data" / "app.db"))
SEED_PATH = ROOT / "data" / "seed.json"

# LLM provider: "bedrock" (uses AWS credentials) or "anthropic" (uses ANTHROPIC_API_KEY).
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "bedrock")
BEDROCK_REGION = os.getenv("BEDROCK_REGION", os.getenv("AWS_REGION", "us-east-2"))
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-5-5")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")

# Where /api/items reads from: "sqlite" (default, no credentials) or "snowflake".
# Snowflake is optional; see app/snowflake_client.py and infra/snowflake_setup.sql.
DATA_BACKEND = os.getenv("DATA_BACKEND", "sqlite")
SNOWFLAKE_ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT", "")  # ORGNAME-ACCOUNTNAME
SNOWFLAKE_USER = os.getenv("SNOWFLAKE_USER", "PENGUIN_APP")
SNOWFLAKE_PRIVATE_KEY_B64 = os.getenv("SNOWFLAKE_PRIVATE_KEY_B64", "")  # base64 of the PKCS8 DER key
SNOWFLAKE_ROLE = os.getenv("SNOWFLAKE_ROLE", "PENGUIN_APP_ROLE")
SNOWFLAKE_WAREHOUSE = os.getenv("SNOWFLAKE_WAREHOUSE", "PENGUIN_WH")
SNOWFLAKE_DATABASE = os.getenv("SNOWFLAKE_DATABASE", "PENGUIN_TAKEHOME")
SNOWFLAKE_SCHEMA = os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC")
