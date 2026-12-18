variable "region" {
  type    = string
  default = "eu-north-1"
}

variable "team_members" {
  type    = set(string)
  default = ["ivanna", "denys", "dmytro", "volodymyr", "vasyl", "mykhailo"]
}
