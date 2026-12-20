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

## Create the Jenkins server
```powershell
cd infra\terraform\jenkins_setup
terraform init
terraform plan
terraform apply
terraform output jenkins_instance_id
```

Wait until server `Online`.
To check status:
```powershell
aws ssm describe-instance-information --region eu-north-1 --query "InstanceInformationList[].[InstanceId,PingStatus]" --output table
```

## Rules
- `terraform fmt -recursive` before every commit.
- Read the plan before `apply`.
- Never commit `.terraform/`, `*.tfstate` or `*.tfplan`.
