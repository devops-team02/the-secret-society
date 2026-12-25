#!/bin/bash

sonar_url=$1
login=$2
password=$3
token_name=$4
token_type=$5

response=$(curl -s -X POST \
  "${sonar_url}/api/user_tokens/generate" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "name=${token_name}" \
  --data-urlencode "type=${token_type}")

token=$(echo "$response" | jq -r '.token')

if [ -z "$token" ] || [ "$token" = "null" ]; then
  echo "Error: failed to generate SonarQube token: ${response}" >&2
  exit 1
fi

echo "$token"

