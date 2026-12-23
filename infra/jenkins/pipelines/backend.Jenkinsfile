pipeline {
    agent any

    environment {
        APP_NAME  = 'backend'
        ECR_REPO  = "${APP_NAME}-repository"
        IMAGE_URI = "${env.ECR_REGISTRY}/${ECR_REPO}"
        TEMPLATE_PATH = "@infra/jenkins/templates/report-template.tpl"
    }

    options {
        skipStagesAfterUnstable()
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    def gitInfo = checkout scm
                    env.TAG = gitInfo.GIT_COMMIT.take(7)
                }
            }
        }

        stage('Login') {
            steps {
                sh 'aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_REGISTRY}'
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t ${IMAGE_URI}:${TAG} -t ${IMAGE_URI}:latest -f ${APP_NAME}/Dockerfile ${APP_NAME}'
            }
        }

        stage('Scan image') {
            steps {
                sh '''
                    mkdir -p trivy-report
                    cp infra/jenkins/templates/trivy-report.css trivy-report/
                '''
                sh 'trivy image --format template --template "${TEMPLATE_PATH}" --output trivy-report/Trivy-Report.html \
                --image-src docker --scanners vuln --severity CRITICAL --exit-code 1 "${IMAGE_URI}:${TAG}"'
            }
        }

        stage('Push') {
            steps {
                sh '''
                    docker push ${IMAGE_URI}:${TAG}
                    docker push ${IMAGE_URI}:latest
                '''
            }
        }
    }

    post {
        always {
            publishHTML(target: [
                allowMissing: false,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'trivy-report',
                reportFiles: 'Trivy-Report.html',
                reportName: 'Trivy Report'
            ])
            sh 'docker rmi -f ${IMAGE_URI}:${TAG} ${IMAGE_URI}:latest || true'
            cleanWs()
        }
    }
}
