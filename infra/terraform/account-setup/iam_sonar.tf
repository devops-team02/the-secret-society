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

