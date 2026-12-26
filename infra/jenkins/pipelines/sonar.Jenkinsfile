pipeline {
    agent any

    stages {
        stage('SonarQube analysis') {
            steps {
                script {
                    def scannerHome = tool 'SonarScanner'
                    sh """
                        set +x
                        SONAR_TOKEN=\$(aws ssm get-parameter --name /secret-society/sonarqube/token --with-decryption --query Parameter.Value --output text)
                        export SONAR_TOKEN
                        ${scannerHome}/bin/sonar-scanner -Dsonar.qualitygate.wait=true -Dsonar.qualitygate.timeout=300
                    """
                }
            }
        }
    }
}
