#!/bin/bash

sonar_url=$1
login=$2
password=$3
project_key=$4
project_name=$5

curl -s -f -X POST \
  "${sonar_url}/api/projects/create" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "project=${project_key}" \
  --data-urlencode "name=${project_name}"
