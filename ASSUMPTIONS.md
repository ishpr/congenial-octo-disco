# Assumptions and tradeoffs

Decisions made without being able to ask clarifying questions. Each entry says
what was ambiguous, the call made, and why.

## About the problem

<!-- Add entries during the build, newest last. Template:

### Short title
- **Ambiguity:** what the instructions or data left unclear
- **Decision:** what we did
- **Why:** the reasoning, and what would change it
-->

TODO

## About the data

TODO

## Technical tradeoffs

### SQLite on the container's local disk
- **Decision:** one SQLite file, created and seeded at startup, on a single Fargate task.
- **Why:** zero setup for reviewers and for the one-command run from the zip.
- **Cost:** data resets on every deploy or restart, and the service is pinned to one instance. Production would use a managed database (RDS or Aurora).

### LLM behind one small module
- **Decision:** all model calls go through `app/llm.py`, using Claude on Amazon Bedrock when deployed, with an Anthropic API fallback by env var.
- **Why:** no API keys to manage in the deployment (the instance role grants Bedrock access), and the provider can be swapped in one file.
- **Cost:** the app must behave sensibly when no provider is configured, since reviewers running the zip may have neither.

### Snowflake is optional and off by default
- **Decision:** `DATA_BACKEND=sqlite|snowflake`, one plain `if` at each data read, one small module (`app/snowflake_client.py`). The zip and the default deployment use SQLite.
- **Why:** reviewers need zero credentials; the switch shows the same code can read from a customer's warehouse.
- **Cost:** two SQL dialects (placeholders differ). The audit log stays in SQLite either way.

### No front-end build step
- **Decision:** plain HTML, CSS and JS served by FastAPI.
- **Why:** one process, one command, nothing to compile, easy to change live.

## What would come next for production

TODO
