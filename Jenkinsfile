pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        timestamps()
    }

    environment {
        DOCKER_IMAGE = 'yawar9704/task-management-api'
        HELM_VERSION = 'v4.3.3'
        MONITORING_CHART_VERSION = '96.9.1'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out code from GitHub'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    export PYTHONPATH="$WORKSPACE"
                    .venv/bin/pytest -v tests/
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                        -t ${DOCKER_IMAGE}:${BUILD_NUMBER} \
                        -t ${DOCKER_IMAGE}:latest .
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        echo "$DOCKER_TOKEN" | docker login \
                            --username "$DOCKER_USER" \
                            --password-stdin

                        docker push ${DOCKER_IMAGE}:${BUILD_NUMBER}
                        docker push ${DOCKER_IMAGE}:latest

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'kubernetes-config',
                        variable: 'KUBECONFIG'
                    )
                ]) {
                    sh '''
                        kubectl get nodes

                        kubectl set image deployment/task-management-api \
                            task-management-api=${DOCKER_IMAGE}:${BUILD_NUMBER}

                        kubectl rollout status deployment/task-management-api \
                            --timeout=180s

                        kubectl get pods
                    '''
                }
            }
        }

        stage('Application Health Check') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'kubernetes-config',
                        variable: 'KUBECONFIG'
                    )
                ]) {
                    sh '''
                        kubectl rollout status deployment/task-management-api \
                            --timeout=120s

                        READY=$(kubectl get deployment task-management-api \
                            -o jsonpath='{.status.readyReplicas}')

                        DESIRED=$(kubectl get deployment task-management-api \
                            -o jsonpath='{.spec.replicas}')

                        READY=${READY:-0}

                        echo "Ready replicas: $READY / $DESIRED"

                        if [ "$READY" -eq "$DESIRED" ] && [ "$DESIRED" -gt 0 ]; then
                            echo "GREEN: Application is healthy"
                        else
                            echo "RED: Application is unhealthy"
                            exit 1
                        fi
                    '''
                }
            }
        }

        stage('Install Helm') {
            steps {
                sh '''
                    mkdir -p "$WORKSPACE/.tools"

                    curl -fsSL \
                        "https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz" \
                        -o "$WORKSPACE/helm.tar.gz"

                    tar -xzf "$WORKSPACE/helm.tar.gz" \
                        -C "$WORKSPACE/.tools"

                    chmod +x "$WORKSPACE/.tools/linux-amd64/helm"

                    "$WORKSPACE/.tools/linux-amd64/helm" version
                '''
            }
        }

        stage('Deploy Prometheus and Grafana') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'kubernetes-config',
                        variable: 'KUBECONFIG'
                    )
                ]) {
                    sh '''
                        HELM="$WORKSPACE/.tools/linux-amd64/helm"

                        "$HELM" repo add prometheus-community \
                            https://prometheus-community.github.io/helm-charts

                        "$HELM" repo update

                        "$HELM" upgrade --install monitoring \
                            prometheus-community/kube-prometheus-stack \
                            --version "$MONITORING_CHART_VERSION" \
                            --namespace monitoring \
                            --create-namespace \
                            --wait \
                            --timeout 10m
                    '''
                }
            }
        }

        stage('Verify Monitoring') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'kubernetes-config',
                        variable: 'KUBECONFIG'
                    )
                ]) {
                    sh '''
                        kubectl get pods -n monitoring
                        kubectl get svc -n monitoring
                        echo "Prometheus and Grafana verification completed"
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: CI/CD and Monitoring deployment completed!'
        }

        failure {
            echo 'FAILED: Check Jenkins Console Output.'
        }

        always {
            echo 'Pipeline execution finished.'
        }
    }
}
