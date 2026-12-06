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
