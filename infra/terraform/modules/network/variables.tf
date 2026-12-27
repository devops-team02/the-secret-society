variable "name_prefix" {
  type = string
}

variable "vpc_cidr" {
  type = string
}

variable "az" {
  type = string
}

variable "public_subnet_cidr" {
  type = string
}

variable "app_subnet_cidr" {
  type = string
}

variable "nat_instance_type" {
  type    = string
  default = "t3.micro"
}

variable "webhook_domain" {
  type        = string
  description = "Domain for Nginx + Let's Encrypt webhook proxy"
}

variable "jenkins_private_ip" {
  type        = string
  description = "Private IP of Jenkins instance"
}
