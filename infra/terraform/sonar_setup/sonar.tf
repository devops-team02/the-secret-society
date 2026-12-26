data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/26.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_security_group" "sonar" {
  name        = "secret-society-sonar"
  description = "Allow connection to SonarQube from Jenkins"
  vpc_id      = data.aws_vpc.mgmt.id

  ingress {
    from_port       = 9000
    to_port         = 9000
    protocol        = "tcp"
    security_groups = [data.aws_security_group.jenkins.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "secret-society-sonar" }
}

resource "aws_instance" "sonarqube" {
  ami                    = data.aws_ssm_parameter.ubuntu.value
  instance_type          = var.sonar_instance_type
  subnet_id              = data.aws_subnet.app.id
  private_ip             = var.sonar_private_ip
  iam_instance_profile   = "secret-society-sonar"
  vpc_security_group_ids = [aws_security_group.sonar.id]

  metadata_options {
    http_tokens = "required"
  }

  user_data = <<-EOF
    #!/bin/bash
    set -e

    apt-get -o DPkg::Lock::Timeout=120 update
    apt-get -o DPkg::Lock::Timeout=120 install -y docker.io docker-compose-v2 git curl jq unzip

    # install AWS CLI v2
    curl -sSL "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/awscliv2.zip
    unzip -q /tmp/awscliv2.zip -d /tmp
    /tmp/aws/install
    rm -rf /tmp/aws /tmp/awscliv2.zip

    # required by SonarQube Elasticsearch
    echo "vm.max_map_count=524288" > /etc/sysctl.d/90-sonarqube.conf
    sysctl --system

    systemctl enable --now docker

    # fetch SonarQube compose and auto-setup scripts from repo
    git clone --depth 1 --branch '${var.repo_branch}' https://github.com/devops-team02/the-secret-society.git /tmp/repo
    mkdir -p /opt/sonarqube
    cp -r /tmp/repo/infra/sonarqube/. /opt/sonarqube/
    rm -rf /tmp/repo

    chmod +x /opt/sonarqube/setup.sh /opt/sonarqube/scripts/*.sh

    cd /opt/sonarqube
    docker compose up -d
    ./setup.sh "http://127.0.0.1:9000" "admin" '${var.sonar_admin_password}'
  EOF

  root_block_device {
    volume_size = 30
    volume_type = "gp3"
    encrypted   = true
  }

  lifecycle {
    ignore_changes = [ami]
  }

  tags = {
    Name = "secret-society-sonar"
    Role = "sonar"
  }
}
