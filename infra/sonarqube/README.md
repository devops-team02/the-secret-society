# SonarQube
A virtual machine was created via EC2 to host SonarQube and its PostgreSQL database. The infrastructure is deployed using `infra/terraform/sonar_setup`, with its IAM role defined in `infra/terraform/account-setup/iam_sonar.tf`.

## How the infrastructure works
Briefly, the system works this way - using terraform we're launching a new EC2 instance, provisioning it with docker dependencies using `user-data` script. Then we activate the docker compose command to launch SonarQube and Postgresql database for it, in the same `user-data` script.

## How the Sonar analysis works
When you launch `sonar` pipeline, it activates SonarScanner in separate virtual machine. It analyzes all the code in `the-secret-society` repository, and sends the report to SonarQube Server. So basically, the SonarQube Server only preserves reports from SonarScanner, evaluates the code quality, and stores general configuretions it its postgresql database.

## SonarScanner report
Each scan produces a report in SonarQube with the following sections:
- Quality Gate (`Passed` / `Failed`): overall verdict on whether the code meets quality thresholds. If it fails, the Jenkins pipeline fails.
- Security: detected security flaws and sensitive code areas.
- Reliability: issues that can cause runtime errors or unexpected behavior.
- Maintainability: readability, complexity, and technical debt issues.
- Duplications: code duplications in the repository.
- Coverage: percentate of unit test coverage.

Ratings range from `A` (best, no issues) to `E` (worst, blocker issues). Clicking any metric or issue opens the exact file and line with an explanation of how to fix it.

## Jenkins integration
Jenkins should be launched first, before the the SonarQube.
Jenkins configuration is already automated via Ansible and JCasC (`infra/jenkins/ansible/`):
- The pipeline script is in `infra/jenkins/pipelines/sonar.Jenkinsfile`. The pipeline is based on the official documentation: https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/ci-integration/jenkins-integration.
- On each run, the pipeline reads the SonarQube token from AWS SSM Parameter Store at `/secret-society/sonarqube/token`, runs SonarScanner for `http://10.0.2.20:9000`, and waits for the Quality Gate result. No manual reconfiguration in Jenkins is needed after rebuilding SonarQube.

## How to activate pipeline
Analysis is currently triggered manually.

1. Log in to AWS:
```bash
aws login --profile secret-society --region eu-north-1
export AWS_PROFILE=secret-society
```

2. Start the NAT, Jenkins, and SonarQube instances (if they are stopped):
```bash
aws ec2 start-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272 i-0db66a377506c399a
```

3. Forward Jenkins port 8080 via SSM:
```bash
aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272 --document-name AWS-StartPortForwardingSession --parameters "portNumber=8080,localPortNumber=8080"
```
Open `http://localhost:8080` and log in as `admin` (you can get the password, by asking Volodymyr, or other team members).

4. Open the `sonar` job, click `Build with Parameters`, select the target branch, and click `Build`. Wait until for the job to finish.

5. To view the detailed report in SonarQube UI, open a second terminal and forward port 9000 via SSM:
```bash
aws ssm start-session --region eu-north-1 --target i-0db66a377506c399a --document-name AWS-StartPortForwardingSession --parameters "portNumber=9000,localPortNumber=9000"
```
Open `http://localhost:9000`, log in as `admin` (ask Denys for the current SonarQube UI password), and go to `Projects -> the-secret-society` to inspect the Quality Gate status, metrics, and issues.

6. Stop the instances when finished:
```bash
aws ec2 stop-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272 i-0db66a377506c399a
```

## How to open SonarQube UI
Use the `i-0db66a377506c399a` in case no one had rebuild the infrastructure. If the instance ID changed after a rebuild, just look it up on aws, or get the current ID and private IP from `infra/terraform/sonar_setup`:
```bash
cd infra/terraform/sonar_setup
terraform output
```

Forward port 9000 via SSM:
```bash
aws ssm start-session --region eu-north-1 --target i-0db66a377506c399a --document-name AWS-StartPortForwardingSession --parameters "portNumber=9000,localPortNumber=9000"
```

Open `http://localhost:9000` and log in as `admin` (ask Denys for the current password).

## How to deploy infrastructure from scratch
Prerequisite: the management VPC, subnet, NAT, and Jenkins Security Group (`infra/terraform/jenkins_setup`) must already exist.

1. Log in to AWS and verify the account:
```bash
aws login --profile secret-society --region eu-north-1
export AWS_PROFILE=secret-society
aws sts get-caller-identity
```

2. Create the SonarQube IAM role:
```bash
cd infra/terraform/account-setup
terraform init
terraform plan
terraform apply
```

3. Create the SonarQube EC2 instance and Security Group rules:
```bash
cd ../sonar_setup
terraform init
terraform plan
terraform apply
```
Terraform will ask for `sonar_admin_password` (at least 12 characters with an uppercase letter, a lowercase letter, a digit, and a special character).

4. Wait 3-4 minutes for the EC2 instance to boot and for `setup.sh` to finish. Verify the token was saved to SSM:
```bash
aws ssm get-parameter --name /secret-society/sonarqube/token --region eu-north-1 --query 'Parameter.{Name:Name,Type:Type,LastModifiedDate:LastModifiedDate}'
```

Once the token appears in SSM, SonarQube is fully configured and ready for Jenkins builds. 
