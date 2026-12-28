resource "aws_ecr_repository" "service" {
  for_each             = toset(["frontend", "backend", "mailer", "loadbalancer"])
  name                 = "${each.value}-repository"
  image_tag_mutability = "IMMUTABLE_WITH_EXCLUSION"

  image_tag_mutability_exclusion_filter {
    filter      = "latest"
    filter_type = "WILDCARD"
  }

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = {
    Environment = "dev"
    Project     = "secret-society"
  }
}

resource "aws_ecr_lifecycle_policy" "service_policy" {
  for_each   = aws_ecr_repository.service
  repository = each.value.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep only 5 images"
        selection = {
          tagStatus   = "any"
          countType   = "imageCountMoreThan"
          countNumber = 5
        }
        action = {
          type = "expire"
        }
      }
    ]
  })
}

output "ecr_repository_urls" {
  value = { for service, repo in aws_ecr_repository.service : service => repo.repository_url }
}
