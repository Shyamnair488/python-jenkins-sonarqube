
node {
    try {

        // Stage 1: Checkout source code
        stage('SCM') {
            checkout scm
        }

        // Stage 2: Check Python
        stage('Check Python') {
            sh '''
                set -eux
                python3 --version
                python3 -m pip --version
            '''
        }

        // Stage 3: Install dependencies
        stage('Install Dependencies') {
            sh '''
                set -eux

                python3 -m venv .venv

                .venv/bin/python -m pip install --upgrade pip

                .venv/bin/pip install -r requirements-dev.txt
            '''
        }

        // Stage 4: Run tests and generate coverage
        stage('Run Tests and Coverage') {
            sh '''
                set -eux

                .venv/bin/pytest \
                    --junitxml=pytest-results.xml \
                    --cov=app \
                    --cov-report=xml:coverage.xml \
                    --cov-report=term-missing
            '''
        }

        // Stage 5: SonarQube Analysis
        stage('SonarQube Analysis') {

            // SonarScanner installation configured in Jenkins
            def scannerHome = tool 'SonarScanner'

            // SonarQube server configured in Jenkins
            withSonarQubeEnv('SonarQube') {

                sh """
                    set -eux

                    echo "Starting SonarQube Analysis"

                    test -n "\$SONAR_HOST_URL"

                    ${scannerHome}/bin/sonar-scanner \
                        -Dsonar.projectKey=ec2-python-dashboard \
                        -Dsonar.projectName="EC2 Python System Dashboard" \
                        -Dsonar.sources=app.py,templates \
                        -Dsonar.tests=tests \
                        -Dsonar.test.inclusions=tests/**/*.py \
                        -Dsonar.python.coverage.reportPaths=coverage.xml \
                        -Dsonar.exclusions=**/.venv/**,**/__pycache__/**

                    echo "SonarQube analysis completed"
                """
            }
        }

        // Stage 6: Wait for SonarQube Quality Gate
        stage('Quality Gate') {

            timeout(time: 5, unit: 'MINUTES') {

                def qualityGate = waitForQualityGate()

                if (qualityGate.status != 'OK') {
                    error "Quality Gate failed: ${qualityGate.status}"
                }

                echo "Quality Gate Status: ${qualityGate.status}"
            }
        }

        echo 'Python CI and SonarQube pipeline completed successfully!'

    } catch (Exception e) {

        currentBuild.result = 'FAILURE'

        echo "Pipeline failed: ${e.getMessage()}"

        throw e

    } finally {

        // Publish JUnit test results even when a later stage fails
        try {
            junit(
                testResults: 'pytest-results.xml',
                allowEmptyResults: true
            )
        } finally {

            // Clean Jenkins workspace
            cleanWs()
        }
    }
}
