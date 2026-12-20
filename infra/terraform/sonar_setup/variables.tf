variable "region" {
  type        = string
  description = "Region for SonarQube"
  default     = "eu-north-1"
}

variable "sonar_instance_type" {
  type    = string
  default = "c7i-flex.large"
}
