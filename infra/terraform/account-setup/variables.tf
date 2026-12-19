variable "region" {
  type    = string
  default = "eu-north-1"
}

variable "ecr_repositories" {
  description = "Jenkins can push and pull only these ECR repositories"
  type        = list(string)
  default     = ["frontend", "backend", "mailer", "loadbalancer"]
}

variable "team_members" {
  type    = set(string)
  default = ["ivanna", "denys", "dmytro", "volodymyr", "vasyl", "Mykhailo"]
}
