#!/usr/bin/env bash
# Remove everything deploy.sh created:  ./destroy.sh
# Deletes the one CloudFormation stack (ECS service and load balancer, ECR repo and its
# images, IAM roles, the Snowflake secret), cleans up logs, then lists anything still tagged
# project=penguin-takehome. The tag listing can lag by a few minutes.
set -euo pipefail
cd "$(dirname "$0")"
. infra/config.sh

echo "==> Deleting stack $STACK in account $(aws sts get-caller-identity --query Account --output text), region $AWS_REGION"
aws cloudformation delete-stack --stack-name "$STACK"
aws cloudformation wait stack-delete-complete --stack-name "$STACK"
echo "==> Stack deleted"
# Make sure the Snowflake secret is gone now, not after a recovery window.
aws secretsmanager delete-secret --secret-id "$STACK/snowflake" --force-delete-without-recovery >/dev/null 2>&1 || true
echo "==> If you set up Snowflake, also run infra/snowflake_teardown.sql in Snowsight"

# ECS Express Mode leaves two free leftovers outside the stack: its log groups
# and old task definitions. Remove those too.
for lg in $(aws logs describe-log-groups --log-group-name-prefix "/aws/ecs/$STACK" \
    --query 'logGroups[].logGroupName' --output text); do
  aws logs delete-log-group --log-group-name "$lg" && echo "    deleted log group $lg"
done
for td in $(aws ecs list-task-definitions --family-prefix "$STACK-$STACK" \
    --query 'taskDefinitionArns' --output text); do
  aws ecs deregister-task-definition --task-definition "$td" >/dev/null && echo "    deregistered $td"
done

LEFT="$(aws resourcegroupstaggingapi get-resources --tag-filters "Key=project,Values=penguin-takehome" \
  --query 'ResourceTagMappingList[].ResourceARN' --output text)"
if [ -n "$LEFT" ]; then
  echo "Still tagged project=penguin-takehome (may take a minute to disappear):"; echo "$LEFT" | tr '\t' '\n'
else
  echo "==> Nothing tagged project=penguin-takehome remains"
fi
