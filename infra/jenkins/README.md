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
~~~powershell
aws login --profile secret-society --region eu-north-1
$env:AWS_PROFILE = "secret-society"
~~~
On macOS or Linux use `export AWS_PROFILE=secret-society` instead of the second line.

## Start and stop the servers
Jenkins needs the NAT server to reach the internet, so start and stop them together:
~~~powershell
aws ec2 start-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272
aws ec2 stop-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272
~~~
`i-07f6abad962e0b01a` is NAT, `i-0f14afe90de190272` is Jenkins.
Before you stop them, ask the team if anyone is using Jenkins.

## Open Jenkins
1. Start the servers if they are stopped.
2. Run this command and don't close the terminal:
~~~powershell
aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272 --document-name AWS-StartPortForwardingSession --parameters "portNumber=8080,localPortNumber=8080"
~~~
3. Open http://localhost:8080 and log in as `admin`. Ask the team for the password.

## Jobs

| Job              | What it does                                                           | How it starts                               |
| ---------------- | ---------------------------------------------------------------------- | ------------------------------------------- |
| `build_push`     | Builds images, scans them with Trivy and pushes them to ECR            | Automatically on push to `main` or manually |
| `sonar`          | Runs the SonarQube analysis for the branch in `BRANCH`                 | Manually                                    |
| `sonar_check_pr` | Runs the SonarQube analysis for a pull request and can block the merge | From a pull request                         |

The code of the jobs is in `infra/jenkins/pipelines`. Jenkins reads it from Git, so after changing it you don't need to update Jenkins.

### GitHub webhook
When code is pushed or merged to `main`, GitHub sends a webhook to Jenkins and `build_push` starts automatically.

To make sure the webhook works for `build_push`:
- The SCM **Branch Specifier** must be set to `*/main` (not a parameter like `${BRANCH}`).
- The SCM **Credentials** must be set to `jenkins-token` so Jenkins can check for new commits on `main`.
- If a commit was already built, Jenkins prints `No changes` and skips the build.

### Run build_push
Open the job, click **Build with Parameters** and set:

| Parameter     | Value                                                                 |
| ------------- | --------------------------------------------------------------------- |
| `SERVICE`     | `all` or one service: `backend`, `frontend`, `mailer`, `loadbalancer` |
| `IMAGE_TAG`   | Leave empty to use the short commit SHA                               |
| `PUSH_TO_ECR` | `true` to push to ECR, `false` to only build and scan                 |
| `GIT_BRANCH`  | Branch to build, `main` by default                                    |

Images are pushed only from `main`. For other branches the push is skipped, even if `PUSH_TO_ECR` is `true`.
Each pushed image gets two tags: `IMAGE_TAG` and `latest`.

## Trivy scan
`build_push` scans each image before the push. If an image has a CRITICAL vulnerability, the job fails and nothing is pushed.
The report is on the build page: **Trivy Report - \<service\>**.

To scan an image without pushing it, run `build_push` with `PUSH_TO_ECR` = `false`.

### Scan an image manually on the server
1. Connect to the server:
~~~powershell
aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272
~~~
2. Download the code and build the image:
~~~bash
sudo -i
git clone -b main https://github.com/devops-team02/the-secret-society.git /root/trivy-check
docker build -t backend:trivy-check /root/trivy-check/backend
~~~
3. Scan it:
~~~bash
sudo -u jenkins -H sh -c 'cd "$HOME" && trivy image --image-src docker --scanners vuln --severity CRITICAL --exit-code 1 backend:trivy-check'
echo $?
~~~
`0` means there are no CRITICAL vulnerabilities. Another number means Trivy found them or the scan failed, read the output above.

4. Delete the image and the code:
~~~bash
docker rmi backend:trivy-check
rm -rf /root/trivy-check
~~~

## Install or update Jenkins
These steps run an Ansible playbook on the Jenkins server. It installs Jenkins, Docker, Trivy, AWS CLI and plugins, and creates the users and jobs.

**When you need it**
- Terraform created a new Jenkins server
- something in `infra/jenkins/ansible` was changed and merged to `main`

**Before you start**
- The server must exist. If it doesn't, see `infra/terraform/README.md`. A new server has a new ID, use it instead of `i-0f14afe90de190272`.
- Ask the team for the Jenkins admin password and the GitHub token.
- If Jenkins already works, ask the team if you can update it now. It can restart and stop running jobs. Also ask if the list of jobs in `templates/jenkins.yaml.j2` is up to date.

Run the steps one by one, don't paste them all at once.

### 1. Connect to the server
~~~powershell
aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272
~~~
All next commands run on the server.

### 2. Install Ansible and Git
~~~bash
sudo -i
apt-get update && apt-get install -y ansible git
~~~

### 3. Enter the password and the token
Nothing is shown while you type. Don't use quotes, `$` or `\` in the password.
On a working Jenkins enter the current password, otherwise it will be changed.
~~~bash
read -rsp "Jenkins admin password: " JPW
~~~
~~~bash
read -rsp "GitHub token: " JTOKEN
~~~

### 4. Save them to a temporary file
~~~bash
umask 077
cat > /root/jenkins-vars.json <<EOF
{
  "jenkins_admin_password": "$JPW",
  "jenkins_token": "$JTOKEN",
  "sonarqube_url": "http://10.0.2.20:9000"
}
EOF
unset JPW JTOKEN
~~~

### 5. Download the code and run the playbook
~~~bash
git clone -b main https://github.com/devops-team02/the-secret-society.git /root/secretsociety
printf '[jenkins]\nlocalhost ansible_connection=local\n' > /root/inv.ini
cd /root/secretsociety/infra/jenkins/ansible
ansible-playbook -i /root/inv.ini jenkins.yml -e @/root/jenkins-vars.json
~~~
It takes a few minutes. At the end you should see `failed=0`.

### 6. Delete the temporary files
Do this even if the playbook failed, because the file has the password and the token:
~~~bash
cd /root
rm -rf /root/jenkins-vars.json /root/secretsociety /root/inv.ini
~~~

### 7. Check that Jenkins works
~~~bash
systemctl is-active jenkins
~~~
It should print `active`. Then open Jenkins, log in and check that the jobs are there.

### If something went wrong

| Problem                                               | What to do                                 |
| ----------------------------------------------------- | ------------------------------------------ |
| `Create JCasC config` failed and the output is hidden | A variable is missing. Check steps 3 and 4 |
| `destination path already exists`                     | Run step 6 and start again from step 3     |
| Something else                                        | Ask the team                               |

## Files
~~~text
jenkins/
|- ansible/
|   |- jenkins.yml                 installs Jenkins and everything it needs
|   |- plugins.txt                 list of plugins
|   |- templates/jenkins.yaml.j2   Jenkins settings: admin user, theme, jobs
|- pipelines/                      code of the jobs
|- templates/                      design of the Trivy report
~~~
