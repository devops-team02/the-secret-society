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

resource "aws_vpc_security_group_ingress_rule" "sonar_webhook" {
  security_group_id            = data.aws_security_group.jenkins.id
  referenced_security_group_id = aws_security_group.sonar.id
  from_port                    = 8080
  to_port                      = 8080
  ip_protocol                  = "tcp"
  description                  = "SonarQube webhook to Jenkins"
}

resource "aws_instance" "sonarqube" {
  ami                    = data.aws_ssm_parameter.ubuntu.value
  instance_type          = var.sonar_instance_type
  subnet_id              = data.aws_subnet.app.id
  iam_instance_profile   = "secret-society-sonar"
  vpc_security_group_ids = [aws_security_group.sonar.id]

  metadata_options {
    http_tokens = "required"
  }

  user_data = <<-EOF
    #cloud-config
    package_update: true
    packages:
      - docker.io
      - docker-compose-v2
    write_files:
      - path: /etc/sysctl.d/90-sonarqube.conf
        content: |
          vm.max_map_count=524288
      - path: /opt/sonarqube/docker-compose.yml
        encoding: b64
        content: ${filebase64("${path.module}/../../sonarqube/docker-compose.yml")}
    runcmd:
      - sysctl --system
      - systemctl enable --now docker
      - docker compose -f /opt/sonarqube/docker-compose.yml up -d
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
