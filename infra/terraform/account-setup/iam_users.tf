# IAM users
resource "aws_iam_user" "team" {
  for_each = var.team_members
  name     = each.value
}

# IAM groups
resource "aws_iam_group" "team_members" {
  name = "team-members"
}

resource "aws_iam_group" "ecr_pull" {
  name = "ecr-pull"
}

# Import existing admin group
import {
  to = aws_iam_group.admin_access
  id = "admin"
}

resource "aws_iam_group" "admin_access" {
  name = "admin"
}

# ECR group policies
resource "aws_iam_group_policy_attachment" "ecr_pull" {
  group      = aws_iam_group.ecr_pull.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryPullOnly"
}


# IAM user group membership
resource "aws_iam_user_group_membership" "team" {
  for_each = var.team_members
  user     = aws_iam_user.team[each.key].name

  groups = concat(
    [
      aws_iam_group.team_members.name,
      aws_iam_group.ecr_pull.name
    ],
    contains(var.admin_users, each.value)
    ? [aws_iam_group.admin_access.name]
    : []
  )
}

# Change password policy for team members
resource "aws_iam_group_policy_attachment" "change_password" {
  group      = aws_iam_group.team_members.name
  policy_arn = "arn:aws:iam::aws:policy/IAMUserChangePassword"
}

# Access keys management policy for team members
resource "aws_iam_group_policy" "self_access_keys" {
  name  = "self-access-keys"
  group = aws_iam_group.team_members.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ManageSelfAccessKey"
        Effect   = "Allow"
        Action   = ["iam:CreateAccessKey", "iam:ListAccessKeys", "iam:DeleteAccessKey", "iam:UpdateAccessKey"]
        Resource = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:user/$${aws:username}"
      }
    ]
  })
}
