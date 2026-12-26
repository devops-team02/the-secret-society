output "sonar_instance_id" {
  value = aws_instance.sonarqube.id
}

output "sonar_private_ip" {
  value = aws_instance.sonarqube.private_ip
}
