# Penguin take-home

TODO: one paragraph on the problem and the approach.

- Live app: TODO URL
- Reviewer walkthrough: TODO URL`/walkthrough` (also served locally at `/walkthrough`)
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
| `app/config.py` | Every setting, read from env vars |
| `data/seed.json` | Demo data |
| `static/` | Front end (plain HTML, CSS, JS, no build step) and the walkthrough page |
| `infra/template.yaml` | The whole AWS deployment as one CloudFormation stack |
| `infra/config.sh` | AWS profile, region, stack name |

## Deploy to AWS

Requires the AWS CLI with credentials and Docker running.

```bash
./deploy.sh
```

Builds the image, pushes it to ECR, and creates or updates one App Runner
service. Prints the public URL when `/health` answers. Run it again to ship
changes (about 3 to 5 minutes).

## Tear down

```bash
./destroy.sh
```

Deletes the single CloudFormation stack `penguin-takehome` (App Runner service,
ECR repository and images, IAM roles). Every resource is tagged
`project=penguin-takehome`; the script lists anything with that tag that is
left over.

## Build the submission zip

```bash
./make_zip.sh
```

Writes `dist/penguin-takehome.zip` with only source files (no `.git`, `.env`,
virtualenvs, caches, or the SQLite file) and checks the result.
