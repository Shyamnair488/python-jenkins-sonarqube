# EC2 Python System Dashboard — Jenkins + SonarQube

A Flask application that displays host information and exposes health and JSON endpoints. It is a learning project for Jenkins CI and SonarQube analysis.

## Files
- `app.py`: Flask application and system-information functions.
- `templates/index.html`: dashboard UI.
- `tests/`: pytest tests.
- `requirements*.txt`: runtime and development dependencies.
- `sonar-project.properties`: SonarQube project configuration.
- `Jenkinsfile`: Jenkins pipeline for tests, coverage, analysis and Quality Gate.

## Run on Amazon Linux 2

```bash
sudo yum install -y python3 git
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pytest --junitxml=pytest-results.xml --cov=app --cov-report=xml:coverage.xml
python app.py
```

Open `http://EC2_PUBLIC_IP:5000`. For a temporary lab, allow inbound TCP 5000 only from your own IP. Stop the development server with Ctrl+C.

## Jenkins prerequisites
1. Jenkins build agent has Python 3, venv support, pip and Git.
2. Configure a Jenkins SonarQube Scanner installation named `SonarScanner` under Manage Jenkins > Tools.
3. Jenkins has the SonarQube Scanner plugin installed.
4. Jenkins > Manage Jenkins > System has a SonarQube server named exactly `SonarQube`.
5. SonarQube token is stored in Jenkins credentials and selected in that server configuration.
6. SonarQube webhook points to `http://JENKINS_PRIVATE_IP:8080/sonarqube-webhook/`.
7. Replace `YOUR_AGENT_LABEL` in `Jenkinsfile` with the exact label of your SSH agent.

## SonarQube project
Create a project manually with key `ec2-python-dashboard`. Do not commit authentication tokens to this repository.

## Push to GitHub
```bash
git init
git add .
git commit -m "Initial Python dashboard with Jenkins and SonarQube"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/python-jenkins-sonarqube.git
git push -u origin main
```

Create a Jenkins Pipeline job using Pipeline script from SCM, Git, branch `*/main`, and script path `Jenkinsfile`.

## Security
The Flask development server is for a lab only, not production. Do not expose port 5000 publicly. Production deployments should use a WSGI server such as Gunicorn behind a reverse proxy and restrict access with security groups.
