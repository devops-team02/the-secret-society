def services = ['backend', 'frontend', 'mailer', 'loadbalancer']

pipeline {
    agent any

    triggers {
        githubPush()
    }

    parameters {
        choice(name: 'SERVICE', choices: ['all', 'backend', 'frontend', 'mailer', 'loadbalancer'], description: 'Service to build and deploy')
        string(name: 'IMAGE_TAG', defaultValue: '', description: 'Image tag to build and deploy (defaults to Git commit SHA)')
        booleanParam(name: 'PUSH_TO_ECR', defaultValue: true, description: 'Push image to ECR')
        string(name: 'GIT_BRANCH', defaultValue: 'main', description: 'Git branch to build and deploy')
    }

    environment {
        TEMPLATE_PATH = "@infra/jenkins/templates/report-template.tpl"
    }

    options {
        skipStagesAfterUnstable()
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    echo "Checking out repository branch: ${params.GIT_BRANCH}"
                    checkout scm
                    sh "git checkout ${params.GIT_BRANCH}"

                    def customTag = params.IMAGE_TAG?.trim()
                    if (customTag) {
                        env.TAG = customTag
                    } else {
                        env.TAG = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    }

                    if (params.SERVICE != 'all') {
                        services = [params.SERVICE]
                    }
                }
            }
        }

        stage('Login') {
            when {
                expression { params.PUSH_TO_ECR && params.GIT_BRANCH == 'main' }
            }
            steps {
                echo 'Logging in to ECR'
                sh 'aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_REGISTRY}'
            }
        }

        stage('Build') {
            steps {
                script {
                    for (svc in services) {
                        def imageRepo = "${env.ECR_REGISTRY}/${svc}-repository"
                        echo "Building ${svc} image"
                        sh "docker build -t ${imageRepo}:${env.TAG} ./${svc}"
                    }
                }
            }
        }

        stage('Scan image') {
            steps {
                script {
                    for (svc in services) {
                        def imageRepo = "${env.ECR_REGISTRY}/${svc}-repository"
                        echo "Scanning ${svc} image with Trivy"
                        sh """
                            mkdir -p trivy-report-${svc}
                            cp infra/jenkins/templates/trivy-report.css trivy-report-${svc}/

                            trivy image \
                                --image-src docker \
                                --scanners vuln \
                                --format json \
                                --output results-${svc}.json \
                                "${imageRepo}:${env.TAG}"

                            trivy convert \
                                --format template \
                                --template "${env.TEMPLATE_PATH}" \
                                --output trivy-report-${svc}/Trivy-Report.html \
                                results-${svc}.json

                            trivy convert \
                                --format table \
                                --severity CRITICAL \
                                --exit-code 1 \
                                results-${svc}.json
                        """
                    }
                }
            }
        }

        stage('Push') {
            when {
                expression { params.PUSH_TO_ECR && params.GIT_BRANCH == 'main' }
            }
            steps {
                script {
                    for (svc in services) {
                        def imageRepo = "${env.ECR_REGISTRY}/${svc}-repository"
                        echo "Pushing ${svc} image to ECR"
                        sh "docker push ${imageRepo}:${env.TAG}"
                        sh "docker tag ${imageRepo}:${env.TAG} ${imageRepo}:latest"
                        sh "docker push ${imageRepo}:latest"
                    }
                }
            }
        }
    }

    post {
        always {
            script {
                for (svc in services) {
                    def imageRepo = "${env.ECR_REGISTRY}/${svc}-repository"
                    if (fileExists("trivy-report-${svc}/Trivy-Report.html")) {
                        echo "Publishing Trivy report for ${svc}"
                        publishHTML(target: [
                            allowMissing: false,
                            alwaysLinkToLastBuild: true,
                            keepAll: true,
                            reportDir: "trivy-report-${svc}",
                            reportFiles: 'Trivy-Report.html',
                            reportName: "Trivy Report - ${svc}"
                        ])
                    }
                    echo "Cleaning up ${svc} Docker images"
                    sh "docker rmi -f ${imageRepo}:${env.TAG} || true"
                    sh "docker rmi -f ${imageRepo}:latest || true"
                }
            }
            echo 'Cleaning workspace'
            cleanWs()
        }
    }
}
