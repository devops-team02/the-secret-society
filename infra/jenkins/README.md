# Jenkins
Jenkins builds our Docker images, scans them and pushes them to AWS ECR. It also runs the SonarQube analysis.

It runs on an EC2 server in **eu-north-1** (created by `infra/terraform/jenkins_setup`).
You can open it only through AWS SSM. From the internet it gets only GitHub webhooks, through the NAT server.

Jenkins is configured only by code. Changes made in the Jenkins UI are lost when it is rebuilt.

| I want to                                             | Go to                                                   |
| ----------------------------------------------------- | ------------------------------------------------------- |
| Open Jenkins                                          | Open Jenkins                                            |
| Build or push an image                                | Run build_push                                          |
| Check an image for vulnerabilities                    | Trivy scan                                              |
| Set up a new Jenkins or apply changes from `ansible/` | Install or update Jenkins                               |

## Before you start
You need AWS CLI, the Session Manager plugin and access to our AWS account. If you don't have access, ask the team.

Log in to AWS (PowerShell):
```powershell
aws login --profile secret-society --region eu-north-1
$env:AWS_PROFILE = "secret-society"
