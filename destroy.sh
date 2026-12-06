#!/usr/bin/env bash
# Remove everything deploy.sh created:  ./destroy.sh
# Deletes the one CloudFormation stack (App Runner service, ECR repo and its
# images, IAM roles), then lists anything still tagged project=penguin-takehome.
set -euo pipefail
cd "$(dirname "$0")"
. infra/config.sh

echo "==> Deleting stack $STACK in account $(aws sts get-caller-identity --query Account --output text), region $AWS_REGION"
aws cloudformation delete-stack --stack-name "$STACK"
aws cloudformation wait stack-delete-complete --stack-name "$STACK"
echo "==> Stack deleted"

LEFT="$(aws resourcegroupstaggingapi get-resources --tag-filters "Key=project,Values=penguin-takehome" \
  --query 'ResourceTagMappingList[].ResourceARN' --output text)"
if [ -n "$LEFT" ]; then
  echo "Still tagged project=penguin-takehome (may take a minute to disappear):"; echo "$LEFT" | tr '\t' '\n'
else
  echo "==> Nothing tagged project=penguin-takehome remains"
fi
