data "aws_vpc" "mgmt" {
  filter {
    name   = "tag:Name"
    values = ["secret-society-mgmt-vpc"]
  }
}

data "aws_subnet" "app" {
  vpc_id = data.aws_vpc.mgmt.id
  filter {
    name   = "tag:Name"
    values = ["secret-society-mgmt-app"]
  }
}

data "aws_security_group" "jenkins" {
  vpc_id = data.aws_vpc.mgmt.id
  name   = "secret-society-jenkins"
}
