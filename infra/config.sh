# Shared by deploy.sh and destroy.sh. Override any of these from the shell,
# for example:  AWS_PROFILE=other AWS_REGION=us-east-1 ./deploy.sh
export AWS_PROFILE="${AWS_PROFILE:-poly-kalsh}"
export AWS_REGION="${AWS_REGION:-us-east-2}"
STACK="${STACK:-penguin-takehome}"
TAGS="project=penguin-takehome"
