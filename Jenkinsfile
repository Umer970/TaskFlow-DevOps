pipeline {

    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '5'))
    }

    environment {
        COMPOSE_PROJECT_NAME = 'taskflow'
        DB_NAME = 'todo_db'
        DB_USER = 'todo_user'
        DB_PASSWORD = credentials('taskflow-db-password')
    }

    stages {

        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm
                sh 'mkdir -p reports'
            }
        }

        stage('Code Linting') {
            steps {
                sh '''#!/bin/bash
set -euo pipefail

docker run --rm \
    -v "$WORKSPACE:/src:ro" \
    -w /src \
    python:3.12-slim \
    sh -ec 'pip install --no-cache-dir ruff==0.11.8 && python -m ruff check --no-cache app.py tests/test_taskflow.py' \
    2>&1 | tee reports/lint.txt
'''
            }
        }

        stage('Code Build') {
            steps {
                sh '''#!/bin/bash
set -euo pipefail

docker run --rm \
    -v "$WORKSPACE:/src:ro" \
    -w /src \
    python:3.12-slim \
    sh -ec '
        pip install --no-cache-dir -r requirements.txt
        PYTHONPYCACHEPREFIX=/tmp/pycache python -m compileall -q app.py tests/test_taskflow.py
        echo "Application build completed successfully"
    ' 2>&1 | tee reports/build.txt
'''
            }
        }

        stage('Containerized Deployment') {
            steps {
                script {
                    docker.build('taskflow-app:latest', '.')
                }

                sh '''
                    docker compose up -d --no-build --wait db app
                    docker compose ps
                    curl -fsS http://127.0.0.1:5001/health
                '''
            }
        }

        stage('Selenium Testing') {
            steps {
                script {
                    docker.build('taskflow-selenium:latest', './tests')
                }

                sh '''
                    mkdir -p reports

                    TEST_UID=$(id -u) TEST_GID=$(id -g) \
                    docker compose run --rm --no-deps selenium \
                    pytest -v -s --tb=short \
                    -p no:cacheprovider \
                    --junitxml=/reports/report.xml
                '''
            }
        }
    }

    post {

        always {

            script {
                sh 'mkdir -p reports'

                if (!fileExists('reports/report.xml')) {
                    writeFile(
                        file: 'reports/report.xml',
                        text: '''<?xml version="1.0" encoding="UTF-8"?>
<testsuites>
    <testsuite name="pipeline" tests="1" failures="0" errors="0" skipped="1">
        <testcase classname="pipeline" name="selenium_report_missing">
            <skipped message="No Selenium execution report was produced."/>
        </testcase>
    </testsuite>
</testsuites>'''
                    )

                    if (currentBuild.currentResult == 'SUCCESS') {
                        currentBuild.result = 'FAILURE'
                    }
                }
            }

            archiveArtifacts(
                artifacts: 'reports/*.txt,reports/report.xml',
                fingerprint: true
            )

            junit testResults: 'reports/report.xml'
        }

        success {
            echo 'TaskFlow CI/CD pipeline completed successfully.'
        }

        failure {
            echo 'TaskFlow CI/CD pipeline failed. Check the console output.'
        }
        cleanup {
            echo 'Sending build notification email...'

            emailext(
                to: '$DEFAULT_RECIPIENTS',
                subject: "TaskFlow Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                body: """TaskFlow CI/CD Pipeline Report

        Build Number: ${env.BUILD_NUMBER}
        Build Status: ${currentBuild.currentResult}
        Build URL: ${env.BUILD_URL}

        Please find the Selenium test report attached.

        Regards,
        TaskFlow Jenkins CI/CD
        """,
                attachmentsPattern: 'reports/report.xml',
                mimeType: 'text/plain'
            )
        }
    }
}
