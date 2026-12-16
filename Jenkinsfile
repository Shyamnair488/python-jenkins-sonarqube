pipeline {
    // Replace this with the exact label configured on your SSH build agent.
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        VENV = '.venv'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Check Python') {
            steps {
                sh 'python3 --version && python3 -m pip --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    set -eux
                    python3 -m venv "$VENV"
                    "$VENV/bin/python" -m pip install --upgrade pip
                    "$VENV/bin/pip" install -r requirements-dev.txt
                '''
            }
        }

        stage('Run Tests and Coverage') {
            steps {
                sh '''
                    set -eux
                    "$VENV/bin/pytest" --junitxml=pytest-results.xml \
                        --cov=app --cov-report=xml:coverage.xml \
                        --cov-report=term-missing
                '''
            }
            post {
                always {
                    junit testResults: 'pytest-results.xml', allowEmptyResults: true
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                script {
                    def scannerHome = tool 'SonarScanner'
                    withSonarQubeEnv('SonarQube') {
                        sh """
                            set -eu

                            echo "Checking SonarQube configuration..."
                            test -n "\$SONAR_HOST_URL"
                            test -n "\$SONAR_AUTH_TOKEN"
                            echo "SonarQube URL: \$SONAR_HOST_URL"
                            echo "Authentication token is configured."

                            "${scannerHome}/bin/sonar-scanner" \
                              -Dsonar.projectKey=ec2-python-dashboard \
                              -Dsonar.projectName="EC2 Python System Dashboard" \
                              -Dsonar.sources=app.py,templates \
                              -Dsonar.tests=tests \
                              -Dsonar.test.inclusions=tests/**/*.py \
                              -Dsonar.python.coverage.reportPaths=coverage.xml \
                              -Dsonar.exclusions=**/.venv/**,**/__pycache__/**
                        """
                    }
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    script {
                        def result = waitForQualityGate()
                        if (result.status != 'OK') {
                            error "SonarQube Quality Gate failed: ${result.status}"
                        }
                        echo "SonarQube Quality Gate: ${result.status}"
                    }
                }
            }
        }
    }

    post {
        success {
            echo 'Python CI and SonarQube analysis completed successfully.'
        }
        failure {
            echo 'Pipeline failed. Review the stage logs and SonarQube analysis.'
        }
        always {
            cleanWs()
        }
    }
}
