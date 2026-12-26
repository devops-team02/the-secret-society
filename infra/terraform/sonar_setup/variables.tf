variable "region" {
  type        = string
  description = "Region for SonarQube"
  default     = "eu-north-1"
}

variable "sonar_instance_type" {
  type    = string
  default = "c7i-flex.large"
}

variable "sonar_private_ip" {
  type        = string
  description = "Static private IP for SonarQube in the app subnet"
  default     = "10.0.2.20"
}

variable "repo_branch" {
  type        = string
  description = "Branch of the-secret-society repo to clone SonarQube setup files from"
  default     = "main"
}

variable "sonar_admin_password" {
  type        = string
  description = "New SonarQube admin password (at least 12 chars, upper, lower, digit, special)"
  sensitive   = true
}
