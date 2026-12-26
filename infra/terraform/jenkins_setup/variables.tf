variable "region" {
  type        = string
  description = "Region for Jenkins and the mgmt network"
  default     = "eu-north-1"
}

variable "az" {
  type    = string
  default = "eu-north-1a"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  type        = string
  description = "NAT instance"
  default     = "10.0.1.0/24"
}

variable "app_subnet_cidr" {
  type        = string
  description = "Jenkins"
  default     = "10.0.2.0/24"
}

variable "jenkins_instance_type" {
  type    = string
  default = "c7i-flex.large"
}

variable "jenkins_private_ip" {
  type        = string
  description = "Static private IP for Jenkins"
  default     = "10.0.2.182"
}
