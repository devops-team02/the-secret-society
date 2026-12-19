resource "aws_iam_user" "team" {
  for_each = var.team_members
  name     = each.value
}

resource "aws_iam_group" "ecr_pull" {
  name = "ecr-pull"
}

resource "aws_iam_group_policy_attachment" "ecr_pull" {
  group      = aws_iam_group.ecr_pull.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
}

import {
  to = aws_iam_group.admin_access
  id = "admin"
}

resource "aws_iam_group" "admin_access" {
  name = "admin"
}

resource "aws_iam_user_group_membership" "team" {
  for_each = var.team_members
  user     = aws_iam_user.team[each.key].name
  groups   = [aws_iam_group.ecr_pull.name, aws_iam_group.admin_access.name]
}

resource "aws_iam_group_policy_attachment" "change_password" {
  group      = aws_iam_group.ecr_pull.name
  policy_arn = "arn:aws:iam::aws:policy/IAMUserChangePassword"
}

resource "aws_iam_group_policy" "self_access_keys" {
  name  = "self-access-keys"
  group = aws_iam_group.ecr_pull.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["iam:CreateAccessKey", "iam:ListAccessKeys", "iam:DeleteAccessKey"]
        Resource = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:user/$${aws:username}"
      }
    ]
  })
}
