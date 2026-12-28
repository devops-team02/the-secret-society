data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

resource "aws_security_group" "nat" {
  name        = "${var.name_prefix}-nat"
  description = "NAT instance: forward traffic from inside the VPC only"
  vpc_id      = aws_vpc.this.id

  ingress {
    description = "Everything from inside the VPC"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [var.vpc_cidr]
  }

  ingress {
    description = "HTTP for Lets Encrypt ACME challenge"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS for GitHub webhooks"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.name_prefix}-nat" }
}

resource "aws_instance" "nat" {
  ami                    = data.aws_ssm_parameter.al2023.value
  instance_type          = var.nat_instance_type
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.nat.id]
  source_dest_check      = false

  metadata_options {
    http_tokens = "required"
  }

  user_data_replace_on_change = true
  user_data = <<-EOF
    #!/bin/bash
    set -euo pipefail
    echo "net.ipv4.ip_forward = 1" > /etc/sysctl.d/90-nat.conf
    sysctl --system
    dnf install -y iptables-services nginx certbot python3-certbot-nginx
    systemctl enable --now iptables
    iptables -F FORWARD
    iptables -I INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT
    iptables -I INPUT -p tcp --dport 80 -j ACCEPT
    iptables -I INPUT -p tcp --dport 443 -j ACCEPT
    iptables -t nat -A POSTROUTING -j MASQUERADE
    service iptables save

    cat <<NGINX > /etc/nginx/conf.d/jenkins-webhook.conf
    server {
        listen 80;
        server_name ${var.webhook_domain};

        location /github-webhook/ {
            proxy_pass http://${var.jenkins_private_ip}:8080/github-webhook/;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }

        location / {
            return 404;
        }
    }
    NGINX

    nginx -t
    systemctl enable --now nginx

    for i in $(seq 1 12); do
      if certbot --nginx \
        -d ${var.webhook_domain} \
        --non-interactive \
        --agree-tos \
        --register-unsafely-without-email \
        --redirect; then
        echo "Certbot succeeded on attempt $i"
        break
      fi
      echo "Certbot attempt $i failed, retrying in 15s..."
      sleep 15
    done
  EOF

  lifecycle {
    ignore_changes = [ami]
  }

  tags = { Name = "${var.name_prefix}-nat" }
}

resource "aws_eip" "nat" {
  domain   = "vpc"
  instance = aws_instance.nat.id

  tags = { Name = "${var.name_prefix}-nat-eip" }
}
