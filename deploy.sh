#!/usr/bin/env bash
# Build the image, push it, and (re)deploy:  ./deploy.sh
# Needs: aws CLI with credentials, Docker running.
# Safe to run repeatedly; each run ships the current working tree.
set -euo pipefail
cd "$(dirname "$0")"
. infra/config.sh
# Optional: Snowflake settings from .env (see .env.example). Deployed backend is
# SQLite unless you run  DATA_BACKEND=snowflake ./deploy.sh
BACKEND="${DATA_BACKEND:-sqlite}"
if [ -f .env ]; then set -a; . ./.env; set +a; fi
SF_PARAMS=() # only passed when set, so a deploy without .env keeps the stored values
if [ -n "${SNOWFLAKE_ACCOUNT:-}" ] && [ -n "${SNOWFLAKE_PRIVATE_KEY_B64:-}" ]; then
  SF_PARAMS=("SnowflakeAccount=$SNOWFLAKE_ACCOUNT" "SnowflakeUser=${SNOWFLAKE_USER:-PENGUIN_APP}"
             "SnowflakePrivateKeyB64=$SNOWFLAKE_PRIVATE_KEY_B64")
fi

cfn_deploy() { # $1 = image tag ("" on first run)
  aws cloudformation deploy \
    --stack-name "$STACK" \
    --template-file infra/template.yaml \
    --capabilities CAPABILITY_IAM \
    --parameter-overrides "ImageTag=$1" "DataBackend=$BACKEND" ${SF_PARAMS[@]+"${SF_PARAMS[@]}"} \
    --tags "$TAGS" \
    --no-fail-on-empty-changeset
}
output() {
  aws cloudformation describe-stacks --stack-name "$STACK" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text
}

echo "==> Account $(aws sts get-caller-identity --query Account --output text), region $AWS_REGION, stack $STACK"

# 1. First run only: create the stack with just the ECR repo and roles.
if ! aws cloudformation describe-stacks --stack-name "$STACK" >/dev/null 2>&1; then
  echo "==> Creating stack (ECR repository and roles)"
  cfn_deploy ""
fi

# 2. Build for x86_64 (Fargate default) and push.
REPO="$(output RepositoryUri)"
TAG="$(date +%Y%m%d-%H%M%S)"
echo "==> Building and pushing $REPO:$TAG"
aws ecr get-login-password | docker login --username AWS --password-stdin "${REPO%%/*}" >/dev/null
docker build --platform linux/amd64 --provenance=false -t "$REPO:$TAG" .
docker push "$REPO:$TAG"

# 3. Point the ECS service at the new image (creates it the first time).
echo "==> Deploying service (first deploy takes several minutes)"
cfn_deploy "$TAG"

URL="$(output ServiceUrl)"
echo "==> Waiting for $URL/health"
for _ in $(seq 1 30); do
  if curl -fsS "$URL/health"; then echo; echo "==> Live at $URL"; exit 0; fi
  sleep 5
done
echo "Service did not answer /health in time. Check the ECS console (cluster penguin-takehome) for task logs." >&2
exit 1
