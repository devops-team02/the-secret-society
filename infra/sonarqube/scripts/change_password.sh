#!/bin/bash

url=$1
login=$2
new_password=$3
old_password=$4

if [[ ${#new_password} -lt 12 ]]; then
  echo "Error: password must be at least 12 characters long." >&2
  exit 1
fi

if [[ ! "$new_password" =~ [A-Z] ]]; then
  echo "Error: password must contain at least one uppercase letter." >&2
  exit 1
fi

if [[ ! "$new_password" =~ [a-z] ]]; then
  echo "Error: password must contain at least one lowercase letter." >&2
  exit 1
fi

if [[ ! "$new_password" =~ [0-9] ]]; then
  echo "Error: password must contain at least one digit." >&2
  exit 1
fi

if [[ ! "$new_password" =~ [^a-zA-Z0-9[:space:]] ]]; then
  echo "Error: password must contain at least one special character." >&2
  exit 1
fi

curl -s -f -X POST \
  "${url}/api/users/change_password" \
  -u "${login}:${old_password}" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "login=${login}" \
  --data-urlencode "password=${new_password}" \
  --data-urlencode "previousPassword=${old_password}"

