pipeline {
    agent any

    environment {
        APP_NAME  = 'loadbalancer'
        ECR_REPO  = "${APP_NAME}-repository"
        IMAGE_URI = "${env.ECR_REGISTRY}/${ECR_REPO}"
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
                sh 'trivy image --image-src docker --scanners vuln --severity CRITICAL --exit-code 1 "${IMAGE_URI}:${TAG}"'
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
            sh 'docker rmi -f ${IMAGE_URI}:${TAG} ${IMAGE_URI}:latest || true'
            cleanWs()
        }
    }
}
