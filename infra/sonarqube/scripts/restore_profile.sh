#!/bin/bash

sonar_url=$1
login=$2
password=$3
xml_file=$4
language=$5
profile_name=$6
project_key=$7

curl -s -f -X POST \
  "${sonar_url}/api/qualityprofiles/restore" \
  -u "${login}:${password}" \
  -F "backup=@${xml_file}"

curl -s -f -X POST \
  "${sonar_url}/api/qualityprofiles/add_project" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "language=${language}" \
  --data-urlencode "qualityProfile=${profile_name}" \
  --data-urlencode "project=${project_key}"

