pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'GitHub checkout successful'
            }
        }

        stage('Build Information') {
            steps {
                echo 'Task Management API pipeline started'
            }
        }

        stage('Test') {
            steps {
                echo 'Testing stage reached'
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}
