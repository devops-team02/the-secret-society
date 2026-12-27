output "jenkins_instance_id" {
  value = aws_instance.jenkins.id
}

output "nat_public_ip" {
  value = module.mgmt_network.nat_public_ip
}
