#!/bin/bash

sonar_url=$1
login=$2
password=$3
gate_name=$4
project_key=$5

curl -s -f -X POST \
  "${sonar_url}/api/qualitygates/create" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "name=${gate_name}"

# Remove default conditions auto-added by SonarQube
condition_ids=$(curl -s -f -G \
  "${sonar_url}/api/qualitygates/show" \
  -u "${login}:${password}" \
  --data-urlencode "name=${gate_name}" | jq -r '.conditions[].id')

for id in $condition_ids; do
  curl -s -f -X POST \
    "${sonar_url}/api/qualitygates/delete_condition" \
    -u "${login}:${password}" \
    -H 'Content-Type: application/x-www-form-urlencoded' \
    --data-urlencode "id=${id}"
done

# Fail on any Blocker issue in Overall Code
curl -s -f -X POST \
  "${sonar_url}/api/qualitygates/create_condition" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "gateName=${gate_name}" \
  --data-urlencode "metric=software_quality_blocker_issues" \
  --data-urlencode "op=GT" \
  --data-urlencode "error=0"

# Fail on any High issue in New Code
curl -s -f -X POST \
  "${sonar_url}/api/qualitygates/create_condition" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "gateName=${gate_name}" \
  --data-urlencode "metric=new_software_quality_high_issues" \
  --data-urlencode "op=GT" \
  --data-urlencode "error=0"

# Fail if more than 3% of duplication in the code
curl -s -f -X POST \
  "${sonar_url}/api/qualitygates/create_condition" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "gateName=${gate_name}" \
  --data-urlencode "metric=new_duplicated_lines_density" \
  --data-urlencode "op=GT" \
  --data-urlencode "error=3"

# Attach Quality Gate to the project
curl -s -f -X POST \
  "${sonar_url}/api/qualitygates/select" \
  -u "${login}:${password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "gateName=${gate_name}" \
  --data-urlencode "projectKey=${project_key}"
