provider "aws" {
  region = var.region
  default_tags {
    tags = {
      Project   = "secret-society"
      Env       = "mgmt"
      ManagedBy = "terraform"
      Repo      = "the-secret-society"
    }
  }
}

provider "github" {
  owner = "devops-team02"
}
