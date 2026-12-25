#!/bin/bash

param_name=$1
token=$2
region=$3

aws ssm put-parameter \
  --name "$param_name" \
  --value "$token" \
  --type SecureString \
  --overwrite \
  --region "$region"

