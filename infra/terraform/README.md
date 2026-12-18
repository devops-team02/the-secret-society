# Terraform
```text
terraform/
└── account-setup/
```

## account-setup
- `secret-society-tfstate-…`: state of `account-setup` and future roots
- `secret-society-jenkins-tfstate-…`: state of the Jenkins root

## Before you run Terraform
Terraform uses the AWS account of your current credentials:
```powershell
aws login --profile secret-society --region eu-north-1
$env:AWS_PROFILE = "secret-society"
aws sts get-caller-identity
```

## Rules
- `terraform fmt -recursive` before every commit.
- Read the plan before `apply`.
- Never commit `.terraform/`, `*.tfstate` or `*.tfplan`.
