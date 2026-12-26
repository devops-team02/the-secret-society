# Jenkins
Jenkins runs on EC2 in **eu-north-1** (created by `infra/terraform/jenkins_setup`), with no open ports.
It is configured only by code. Changes made in the Jenkins UI are lost when it is rebuilt.

```text
jenkins/
|- ansible/
|   |- jenkins.yml                 installs Jenkins, Docker, Git, AWS CLI, plugins and the JCasC config
|   |- plugins.txt                 plugins
|   |- templates/jenkins.yaml.j2   JCasC: admin user, theme, the jobs
|- pipelines/                      Jenkinsfiles
```

## Jobs

| Job | Does | Main parameters |
|---|---|---|
| `build_push` | Builds, Trivy-scans, and optionally pushes Docker images for one or all services (`infra/jenkins/pipelines/build_push.Jenkinsfile`) | `SERVICE` (`all`, `backend`, `frontend`, `mailer`, `loadbalancer`), `IMAGE_TAG` (optional, defaults to git SHA), `PUSH_TO_ECR` (`true`/`false`), `GIT_BRANCH` (default `main`) |
| `sonar` | Runs SonarQube analysis and checks Quality Gate (`infra/jenkins/pipelines/sonar.Jenkinsfile`) | — |

### Running `build_push`
1. Open the `build_push` job in Jenkins and click **Build with Parameters**.
2. Choose `SERVICE`: `all` to build all four services, or a single service (`backend`, `frontend`, `mailer`, `loadbalancer`).
3. Leave `IMAGE_TAG` empty to tag with the short Git commit SHA, or enter a custom tag.
4. Set `PUSH_TO_ECR` to `true` to push to AWS ECR, or `false` for a build-and-scan-only run.
5. Set `GIT_BRANCH` to the branch you want to build (defaults to `main`).[cite: 11, 12]

## Open Jenkins
```powershell
aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272 --document-name AWS-StartPortForwardingSession --parameters "portNumber=8080,localPortNumber=8080"
```
Open http://localhost:8080 and log in as `admin` (ask team for password).

## Stop / start
Jenkins and its NAT are in eu-north-1:
```powershell
aws ec2 stop-instances  --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272
aws ec2 start-instances --region eu-north-1 --instance-ids i-07f6abad962e0b01a i-0f14afe90de190272
```

## Bootstrap (new Jenkins, or after changing `ansible/`)
Runs the playbook on the Jenkins server itself.
1. `aws ssm start-session --region eu-north-1 --target i-0f14afe90de190272`
2. On the server:

```bash
sudo -i
apt-get update && apt-get install -y ansible git
BRANCH=main

read -rsp "Jenkins admin password: " JPW
echo
umask 077
echo "{\"jenkins_admin_password\":\"$JPW\"}" > /root/jenkins-vars.json
unset JPW

git clone -b "$BRANCH" https://github.com/devops-team02/the-secret-society.git /root/secretsociety
printf '[jenkins]\nlocalhost ansible_connection=local\n' > /root/inv.ini
cd /root/secretsociety/infra/jenkins/ansible
ansible-playbook -i /root/inv.ini jenkins.yml -e @/root/jenkins-vars.json
cd /root
rm -f /root/jenkins-vars.json
rm -rf /root/secretsociety /root/inv.ini
```

## Trivy scanning of the images
It runs between build and push of each Docker image to the ECR.
If image has CRITICAL vulnerability the pipeline will end with FAILURE.
To test images locally you need to follow steps from Bootstrap section except the last step
which deletes repository from Jenkins instance.
Trivy will return code 0 if everything is fine and non 0 if it found a vulnerability.

To build image run
```bash
docker build -t backend:trivy-check /root/secretsociety/backend
```

To run trivy scan run
```bash
sudo -u jenkins -H sh -c 'cd "$HOME" && trivy image --image-src docker --scanners vuln --severity CRITICAL --exit-code 1 backend:trivy-check'
```
After that run this command to remove test image
```bash
sudo -u jenkins docker rmi backend:trivy-check
```
And finally remove repository folder from Jenkins instance
```bash
rm -f /root/jenkins-vars.json
rm -rf /root/secretsociety /root/inv.ini
```
