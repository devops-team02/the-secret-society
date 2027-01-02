resource "github_repository_webhook" "jenkins" {
  repository = "the-secret-society"

  configuration {
    url          = "https://the-secret-society.duckdns.org/github-webhook/"
    content_type = "json"
    insecure_ssl = false
  }

  active = true
  events = ["pull_request", "push"]
}
