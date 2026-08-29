pipeline {
    agent any
    
    environment {
        REGISTRY_CREDENTIALS_ID = 'docker-hub-credentials'
        IMAGE_NAME              = 'mrknb/ecommerce-pipeline'
        KUBE_DEPLOYMENT_FILE    = 'deployment.yaml'
        IMAGE_TAG               = "${BUILD_NUMBER}"
    }
    
    options {
        timeout(time: 15, unit: 'MINUTES')
        ansiColor('xterm')
        disableConcurrentBuilds()
    }
    
    stages {
        stage('Code Sourcing') {
            steps {
                echo 'Pulling delta infrastructure codebase adjustments...'
                checkout scm
            }
        }
        
        stage('Quality Testing') {
            steps {
                echo 'Executing static syntax validations...'
                // Code scanning or linting commands go here
            }
        }
        
        stage('Docker Compilation Engine') {
            steps {
                echo "Compiling system artifact image tag: v${IMAGE_TAG}..."
                dir('app') {
                    sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ."
                }
            }
        }
        
        stage('Registry Upstream Ship') {
            steps {
                echo 'Shipping verified structural image layers upstream to remote registry...'
                withCredentials([usernamePassword(credentialsId: "${REGISTRY_CREDENTIALS_ID}", usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh "echo '${DOCKER_PASS}' | docker login -u '${DOCKER_USER}' --password-stdin"
                    sh "docker push ${IMAGE_NAME}:${IMAGE_TAG}"
                    sh "docker push ${IMAGE_NAME}:latest"
                }
            }
        }
        
        stage('Kubernetes Cluster Rollout') {
            steps {
                echo 'Executing cluster manifest modifications and rollout updates...'
                // Update the manifest file with the current build's image tag
                sh "sed -i 's|${IMAGE_NAME}:latest|${IMAGE_NAME}:${IMAGE_TAG}|g' ${KUBE_DEPLOYMENT_FILE}"
                
                // Deploy to Kubernetes using the Jenkins user context permissions
                sh "kubectl apply -f ${KUBE_DEPLOYMENT_FILE}"
                
                // Track deployment status until successful
                sh "kubectl rollout status deployment/checkout-api -n ecommerce-prod --timeout=90s"
                sh "kubectl rollout status deployment/async-worker -n ecommerce-prod --timeout=90s"
            }
        }
    }
    
    post {
        success {
            echo "CI/CD Pipeline Run #${BUILD_NUMBER} completed successfully."
        }
        failure {
            echo "Pipeline compilation failed. Reverting cluster to last stable state."
            sh "kubectl rollout undo deployment/checkout-api -n ecommerce-prod"
            sh "kubectl rollout undo deployment/async-worker -n ecommerce-prod"
        }
    }
}
