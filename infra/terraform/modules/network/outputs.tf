output "vpc_id" {
  value = aws_vpc.this.id
}

output "vpc_cidr" {
  value = aws_vpc.this.cidr_block
}

output "public_subnet_id" {
  value = aws_subnet.public.id
}

output "app_subnet_id" {
  value = aws_subnet.app.id
}

output "public_route_table_id" {
  value = aws_route_table.public.id
}

output "app_route_table_id" {
  value = aws_route_table.app.id
}

output "nat_public_ip" {
  value = aws_eip.nat.public_ip
}

output "nat_security_group_id" {
  value = aws_security_group.nat.id
}
