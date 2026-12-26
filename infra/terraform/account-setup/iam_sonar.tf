resource "aws_iam_role" "sonar" {
  name               = "secret-society-sonar"
  path               = "/"
  assume_role_policy = data.aws_iam_policy_document.assume_role.json
}

resource "aws_iam_instance_profile" "sonar" {
  name = "secret-society-sonar"
  role = aws_iam_role.sonar.name
}


resource "aws_iam_role_policy_attachment" "sonar" {
  for_each = toset([
    "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
  ])

  role       = aws_iam_role.sonar.name
  policy_arn = each.value
}

resource "aws_iam_role_policy" "sonar_ssm" {
  name = "put-sonar-token-ssm"
  role = aws_iam_role.sonar.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "ssm:PutParameter"
        Resource = "arn:aws:ssm:${var.region}:${data.aws_caller_identity.current.account_id}:parameter/secret-society/sonarqube/token"
      }
    ]
  })
}
