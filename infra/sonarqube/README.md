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
Jenkins configuration is already automated via Ansible and JCasC (`infra/jenkins/ansible/`):
- The pipeline script is in `infra/jenkins/pipelines/sonar.Jenkinsfile`. The pipeline is based on the official documentation: https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/ci-integration/jenkins-integration. 

## How to activate pipeline
Analysis is currently triggered manually.

1. Log in to AWS:
```bash
aws login --profile secret-society --region eu-north-1
export AWS_PROFILE=secret-society
```

2. Start the NAT, Jenkins, and SonarQube instances (if they are stopped):
```bash
aws ec2 start-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272 i-0dc9caca8327a739a
```

3. Forward Jenkins port 8080 via SSM:
```bash
aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272 --document-name AWS-StartPortForwardingSession --parameters "portNumber=8080,localPortNumber=8080"
```
Open `http://localhost:8080` and log in as `admin` (you can get the password, by asking Volodymyr, or other team members).

4. Open the `sonar` job, click `Build with Parameters`, select the target branch, and click `Build`. Wait until for the job to finish.

5. To view the detailed report in SonarQube UI, open a second terminal and forward port 9000 via SSM:
```bash
aws ssm start-session --region eu-north-1 --target i-0dc9caca8327a739a --document-name AWS-StartPortForwardingSession --parameters "portNumber=9000,localPortNumber=9000"
```
Open `http://localhost:9000`, log in as `admin` (ask Denys for the current SonarQube UI password), and go to `Projects -> the-secret-society` to inspect the Quality Gate status, metrics, and issues.

6. Stop the instances when finished:
```bash
aws ec2 stop-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272 i-0dc9caca8327a739a
```

## How to open SonarQube UI
Use the `i-0dc9caca8327a739a` in case no one had rebuild the infrastructure. If the instance ID changed after a rebuild, get the current ID and private IP from `infra/terraform/sonar_setup`:
```bash
cd infra/terraform/sonar_setup
terraform output
```

Forward port 9000 via SSM:
```bash
aws ssm start-session --region eu-north-1 --target i-0dc9caca8327a739a --document-name AWS-StartPortForwardingSession --parameters "portNumber=9000,localPortNumber=9000"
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

4. Wait 2-3 minutes for the EC2 instance to boot and for Docker and SonarQube to start.

5. Forward port 9000 using `<SONAR_INSTANCE_ID>` from `terraform output`:
```bash
aws ssm start-session --region eu-north-1 --target <SONAR_INSTANCE_ID> --document-name AWS-StartPortForwardingSession --parameters "portNumber=9000,localPortNumber=9000"
```

6. Open `http://localhost:9000` and complete the setup steps in the next section.

## Steps required after rebuilding infrastructure
(those manual steps required after rebuliding the infrastructure will be removed in later updates, to fully automate the deploying)
SonarQube stores its settings in Postgresql, so after creating a new SonarQube EC2 you need to do these steps in the SonarQube UI:
1. Log in using login `admin` and password `admin`.
2. Change the password.
3. Generate a token named `JenkinsToken` in `My Account -> Security` (Global Analysis Token).
4. Allow webhooks to private VPC addresses in `Administration -> Configuration -> General settings -> Security -> Webhooks -> Allowed addresses`: add `10.0.0.0/16`.
5. Create a global webhook in `Administration -> Configuration -> Webhooks`:
   - URL: `http://<JENKINS_PRIVATE_IP>:8080/sonarqube-webhook/`
   - Secret: leave empty
66. Re-run the Jenkins Ansible playbook on the Jenkins EC2 so JCasC updates Jenkins with the new SonarQube URL and token:
```bash
aws ssm start-session --region eu-north-1 --target <JENKINS_INSTANCE_ID>
```
On the Jenkins server:
```bash
sudo -i
BRANCH=main
umask 077
cat <<'EOF' > /root/jenkins-vars.json
{
  "jenkins_admin_password": "<JENKINS_ADMIN_PASSWORD>",
  "sonarqube_url": "http://<SONAR_PRIVATE_IP>:9000",
  "sonarqube_token": "<SONAR_TOKEN>"
}
EOF

rm -rf /root/secretsociety
git clone -b "$BRANCH" https://github.com/devops-team02/the-secret-society.git /root/secretsociety
printf '[jenkins]\nlocalhost ansible_connection=local\n' > /root/inv.ini
cd /root/secretsociety/infra/jenkins/ansible
ansible-playbook -i /root/inv.ini jenkins.yml -e @/root/jenkins-vars.json
cd /root && rm -rf /root/jenkins-vars.json /root/secretsociety /root/inv.ini
```

