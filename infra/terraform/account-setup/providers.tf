provider "aws" {
  region = var.region
  default_tags {
    tags = {
      Project   = "secret-society"
      ManagedBy = "terraform"
      Repo      = "the-secret-society"
    }
  }
}
