# Jenkins

Jenkins runs on EC2 in **eu-north-1** (created by `infra/terraform/jenkins_setup`), with no open ports.
It is configured only by code. Changes made in the Jenkins UI are lost when it is rebuilt.

```text
jenkins/
├── ansible/
│   ├── jenkins.yml                 installs Jenkins, Docker, Git, AWS CLI, plugins and the JCasC config
│   ├── plugins.txt                 plugins
│   └── templates/jenkins.yaml.j2   JCasC: admin user, theme, the jobs
└── pipelines/                      Jenkinsfiles
```

## Jobs

| Job | Does | Main parameters |
|---|---|---|
| `backend` | builds the backend image and pushes it to ECR | |

Every job has `BRANCH`: the the-secret-society branch to run, so a PR can be tested before merge.
The first run of a new job only loads the parameters; after that use **Build with Parameters**.

## Open Jenkins

```powershell
aws ssm start-session --region eu-north-1 --target <jenkins-instance-id> --document-name AWS-StartPortForwardingSession --parameters "portNumber=8080,localPortNumber=8080"
```
Open http://localhost:8080 and log in as `admin` (password set during the bootstrap).
If you see `Bad EOL`, use a private window (old cookies).

## Bootstrap (new Jenkins, or after changing `ansible/`)

Runs the playbook on the Jenkins server itself, so it works from Windows.

1. `aws ssm start-session --region eu-north-1 --target <jenkins-instance-id>`
2. On the server:

```bash
sudo -i
apt-get update && apt-get install -y ansible git
BRANCH=main

read -rsp "Jenkins admin password: " JPW; echo
umask 077
JPW="$JPW" python3 -c 'import json, os; print(json.dumps({"jenkins_admin_password": os.environ["JPW"]}))' > /root/jenkins-vars.json
unset JPW

git clone --depth 1 -b "$BRANCH" https://github.com/devops-team02/the-secret-society.git /root/ss
printf '[jenkins]\nlocalhost ansible_connection=local\n' > /root/inv.ini
cd /root/ss/infra/jenkins/ansible
ansible-playbook -i /root/inv.ini jenkins.yml -e @/root/jenkins-vars.json || echo "PLAYBOOK FAILED"
cd /root && shred -u /root/jenkins-vars.json && rm -rf /root/ss /root/inv.ini
```

It should end with `failed=0`.

## Stop / start (save money)

Jenkins and its NAT (`secret-society-mgmt-nat`) are in eu-north-1:
```powershell
aws ec2 stop-instances  --region eu-north-1 --instance-ids <jenkins-id> <nat-id>
aws ec2 start-instances --region eu-north-1 --instance-ids <jenkins-id> <nat-id>
```
Build history is kept while stopped; it is lost only when Jenkins is recreated.
