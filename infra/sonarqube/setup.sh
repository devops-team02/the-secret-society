#!/bin/bash
set -e

sonar_url=$1
login=$2
new_password=$3

source ./.env.sonar

# wait until SonarQube is up
echo "Waiting for SonarQube at ${sonar_url}..."
until curl -s "${sonar_url}/api/system/status" | grep -q '"status":"UP"'; do
  sleep 5
done

# change default password
./scripts/change_password.sh "$sonar_url" "$login" "$new_password" "$OLD_PASSWORD"

# create Jenkins token and save it to AWS SSM Parameter Store
token=$(./scripts/create_token.sh "$sonar_url" "$login" "$new_password" "$TOKEN_NAME" "$TOKEN_TYPE")
./scripts/save_token_ssm.sh "$SSM_TOKEN_PARAM" "$token" "$AWS_REGION"

# restore custom Quality Profiles and set them as default (when exported profiles exist)
if [ -f "./profiles/docker.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/docker.xml" docker "SecretSociety Docker"
fi
if [ -f "./profiles/terraform.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/terraform.xml" terraform "SecretSociety Terraform"
fi
if [ -f "./profiles/python.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/python.xml" py "SecretSociety Python"
fi
if [ -f "./profiles/go.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/go.xml" go "SecretSociety Go"
fi

