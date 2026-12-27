data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/26.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_security_group" "jenkins" {
  name        = "secret-society-jenkins"
  description = "Only SSM"
  vpc_id      = module.mgmt_network.vpc_id

  ingress {
    description     = "Jenkins webhook from NAT/Nginx only"
    from_port       = 8080
    to_port         = 8080
    protocol        = "tcp"
    security_groups = [module.mgmt_network.nat_security_group_id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "secret-society-jenkins" }
}

resource "aws_instance" "jenkins" {
  ami                    = data.aws_ssm_parameter.ubuntu.value
  instance_type          = var.jenkins_instance_type
  subnet_id              = module.mgmt_network.app_subnet_id
  private_ip             = var.jenkins_private_ip
  vpc_security_group_ids = [aws_security_group.jenkins.id]
  iam_instance_profile   = "secret-society-jenkins"

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size = 30
    volume_type = "gp3"
    encrypted   = true
  }

  lifecycle {
    ignore_changes = [ami]
  }

  tags = {
    Name = "secret-society-jenkins"
    Role = "jenkins"
  }
}
