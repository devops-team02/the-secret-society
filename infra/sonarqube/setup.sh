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

# create project
./scripts/create_project.sh "$sonar_url" "$login" "$new_password" "$PROJECT_KEY" "$PROJECT_NAME"

# restore custom Quality Profiles and attach them to the project
if [ -f "./profiles/docker.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/docker.xml" docker "DockerProfile_Extended" "$PROJECT_KEY"
fi
if [ -f "./profiles/terraform.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/terraform.xml" terraform "TerraformProfile_Extended" "$PROJECT_KEY"
fi
if [ -f "./profiles/python.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/python.xml" py "PythonProfile_Extended" "$PROJECT_KEY"
fi
if [ -f "./profiles/go.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/go.xml" go "GoProfile_Extended" "$PROJECT_KEY"
fi
if [ -f "./profiles/js.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/js.xml" js "JavaScriptProfile_Extended" "$PROJECT_KEY"
fi
if [ -f "./profiles/secrets.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/secrets.xml" secrets "SecretsProfile_Comprehensible" "$PROJECT_KEY"
fi
if [ -f "./profiles/text.xml" ]; then
  ./scripts/restore_profile.sh "$sonar_url" "$login" "$new_password" "./profiles/text.xml" text "TextProfile_Comprehensive" "$PROJECT_KEY"
fi

# create custom Quality Gate and attach it to the project
./scripts/create_quality_gate.sh "$sonar_url" "$login" "$new_password" "$QUALITY_GATE_NAME" "$PROJECT_KEY"

