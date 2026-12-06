# Penguin take-home

TODO: one paragraph on the problem and the approach.

- Live app: https://pe-5d6389bb4c01449b8bad762bd49a82ec.ecs.us-east-2.on.aws
- Reviewer walkthrough: https://pe-5d6389bb4c01449b8bad762bd49a82ec.ecs.us-east-2.on.aws/walkthrough (also served locally at `/walkthrough`)
- Assumptions and tradeoffs: [ASSUMPTIONS.md](ASSUMPTIONS.md)

## Run locally

Requires Python 3.10 or newer. Nothing else.

```bash
./run.sh
```

Open http://localhost:8080. The first start creates a virtualenv, installs
dependencies, and seeds a SQLite database from `data/seed.json`.

The app runs without any credentials. LLM features are optional: copy
`.env.example` to `.env` and set either AWS credentials (Bedrock) or
`ANTHROPIC_API_KEY`.

Reset the demo data:

```bash
.venv/bin/python -m app.db
```

Docker alternative:

```bash
docker build -t penguin-takehome . && docker run --rm -p 8080:8080 penguin-takehome
```

## Where things are

| Path | What it is |
| --- | --- |
| `app/main.py` | FastAPI routes: `/health`, `/api/...`, pages |
| `app/db.py` | SQLite schema and seeding |
| `app/llm.py` | The only LLM call site. Bedrock Claude or Anthropic API, chosen by `LLM_PROVIDER` |
| `app/audit.py` | Audit trail: `audit_log` table, `audit.record(...)`, `GET /api/audit/{record_id}` |
| `app/snowflake_client.py` | Optional Snowflake read/write, used only when `DATA_BACKEND=snowflake` |
| `tests/` | `pytest` (install `requirements-dev.txt` first); also run by GitHub Actions on push |
| `app/config.py` | Every setting, read from env vars |
| `data/seed.json` | Demo data |
| `static/` | Front end (plain HTML, CSS, JS, no build step) and the walkthrough page |
| `infra/template.yaml` | The whole AWS deployment as one CloudFormation stack |
| `infra/config.sh` | AWS profile, region, stack name |

## Optional: Snowflake backend

Off by default; nothing below is needed to run the app. With `DATA_BACKEND=snowflake`
the data endpoints read from Snowflake instead of SQLite (the audit log stays in SQLite).

1. Run `infra/snowflake_setup.sql` in a Snowsight worksheet (dedicated user, role,
   XSMALL warehouse, database; key-pair auth).
2. Put `SNOWFLAKE_ACCOUNT` and `SNOWFLAKE_PRIVATE_KEY_B64` in `.env` (see `.env.example`).
3. Load the demo rows: `.venv/bin/pip install -r requirements-snowflake.txt && set -a && . ./.env && set +a && .venv/bin/python -m app.snowflake_client`
4. Run with it: `DATA_BACKEND=snowflake ./run.sh`, or deploy with it: `DATA_BACKEND=snowflake ./deploy.sh`
   (`deploy.sh` passes the credentials from `.env` into an AWS Secrets Manager secret inside the stack).

`/api/snowflake-check` reports whether the connection works, whichever backend is active.

## Deploy to AWS

Requires the AWS CLI with credentials and Docker running.

```bash
./deploy.sh
```

Builds the image, pushes it to ECR, and creates or updates one ECS Express Mode
service. Prints the public URL when `/health` answers. Run it again to ship
changes (several minutes; the URL stays the same unless you destroy the stack).

## Tear down

```bash
./destroy.sh
```

Deletes the single CloudFormation stack `penguin-takehome` (ECS service and load balancer,
ECR repository and images, IAM roles, the Snowflake secret). If you set up
Snowflake, also run `infra/snowflake_teardown.sql` in Snowsight. Every resource is tagged
`project=penguin-takehome`; the script lists anything with that tag that is
left over.

## Build the submission zip

```bash
./make_zip.sh
```

Writes `dist/penguin-takehome.zip` with only source files (no `.git`, `.env`,
virtualenvs, caches, or the SQLite file) and checks the result.
