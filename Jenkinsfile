pipeline {
    agent any
    
    environment {
        DOCKER_REGISTRY = 'your-registry.com'
        KUBECONFIG = credentials('kubeconfig')
        MLFLOW_TRACKING_URI = 'http://mlflow-service:5000'
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Test Backend Services') {
            parallel {
                stage('Test Viability Service') {
                    steps {
                        dir('backend/viability-service') {
                            sh 'python -m pytest tests/ -v'
                        }
                    }
                }
                stage('Test ROI Service') {
                    steps {
                        dir('backend/roi-service') {
                            sh 'python -m pytest tests/ -v'
                        }
                    }
                }
            }
        }
        
        stage('Test Frontend') {
            steps {
                dir('frontend/seller-panel-components') {
                    sh 'npm install'
                    sh 'npm test -- --coverage --watchAll=false'
                }
            }
        }
        
        stage('Build Docker Images') {
            parallel {
                stage('Build Viability Service') {
                    steps {
                        dir('backend/viability-service') {
                            sh "docker build -t ${DOCKER_REGISTRY}/viability-service:${BUILD_NUMBER} ."
                            sh "docker tag ${DOCKER_REGISTRY}/viability-service:${BUILD_NUMBER} ${DOCKER_REGISTRY}/viability-service:latest"
                        }
                    }
                }
                stage('Build ROI Service') {
                    steps {
                        dir('backend/roi-service') {
                            sh "docker build -t ${DOCKER_REGISTRY}/roi-service:${BUILD_NUMBER} ."
                            sh "docker tag ${DOCKER_REGISTRY}/roi-service:${BUILD_NUMBER} ${DOCKER_REGISTRY}/roi-service:latest"
                        }
                    }
                }
                stage('Build Frontend') {
                    steps {
                        dir('frontend/seller-panel-components') {
                            sh 'npm run build'
                            sh "docker build -t ${DOCKER_REGISTRY}/seller-panel:${BUILD_NUMBER} ."
                            sh "docker tag ${DOCKER_REGISTRY}/seller-panel:${BUILD_NUMBER} ${DOCKER_REGISTRY}/seller-panel:latest"
                        }
                    }
                }
            }
        }
        
        stage('Push Images') {
            steps {
                sh "docker push ${DOCKER_REGISTRY}/viability-service:${BUILD_NUMBER}"
                sh "docker push ${DOCKER_REGISTRY}/viability-service:latest"
                sh "docker push ${DOCKER_REGISTRY}/roi-service:${BUILD_NUMBER}"
                sh "docker push ${DOCKER_REGISTRY}/roi-service:latest"
                sh "docker push ${DOCKER_REGISTRY}/seller-panel:${BUILD_NUMBER}"
                sh "docker push ${DOCKER_REGISTRY}/seller-panel:latest"
            }
        }
        
        stage('Deploy to Staging') {
            steps {
                sh 'kubectl apply -f infra/k8s/'
                sh 'kubectl rollout status deployment/viability-service'
                sh 'kubectl rollout status deployment/roi-service'
            }
        }
        
        stage('Integration Tests') {
            steps {
                sh 'python tests/integration_tests.py'
            }
        }
        
        stage('Deploy to Production') {
            when {
                branch 'main'
            }
            steps {
                input message: 'Deploy to production?', ok: 'Deploy'
                sh 'kubectl apply -f infra/k8s/ --namespace=production'
                sh 'kubectl rollout status deployment/viability-service --namespace=production'
                sh 'kubectl rollout status deployment/roi-service --namespace=production'
            }
        }
    }
    
    post {
        always {
            cleanWs()
        }
        success {
            emailext (
                subject: "Build Successful: ${env.JOB_NAME} - ${env.BUILD_NUMBER}",
                body: "Build completed successfully. Check the console output for details.",
                to: "${env.CHANGE_AUTHOR_EMAIL}"
            )
        }
        failure {
            emailext (
                subject: "Build Failed: ${env.JOB_NAME} - ${env.BUILD_NUMBER}",
                body: "Build failed. Check the console output for details.",
                to: "${env.CHANGE_AUTHOR_EMAIL}"
            )
        }
    }
}
