pipeline {
  agent any

  environment {
    APP_NAME   = 'todo-flask-api'
    IMAGE_TAG  = "${env.BUILD_NUMBER}"
    APP_PORT   = '5000'
    REPORTS_DIR = 'reports'
  }

  stages {

    stage('Checkout') {
      steps {
        checkout scm
        sh 'echo "Branch: ${GIT_BRANCH:-local} | Build: ${BUILD_NUMBER}"'
      }
    }

    stage('Build + Unit Tests') {
      steps {
        sh '''
          python3 -m venv venv
          . venv/bin/activate
          pip install -r requirements.txt --quiet
          mkdir -p reports
          pytest tests/unit/ -v --tb=short \
            --html=reports/unit-report.html \
            --self-contained-html
        '''
      }
      post {
        always {
          publishHTML(target: [
            reportDir: 'reports',
            reportFiles: 'unit-report.html',
            reportName: 'Unit Test Report'
          ])
        }
      }
    }

    stage('Docker Build') {
      steps {
        sh '''
          docker build -t $APP_NAME:$IMAGE_TAG .
          docker tag  $APP_NAME:$IMAGE_TAG $APP_NAME:latest
        '''
      }
    }

    stage('Deploy to Local QA') {
      steps {
        sh '''
          docker stop todo-qa 2>/dev/null || true
          docker rm   todo-qa 2>/dev/null || true
          docker run -d \
            --name todo-qa \
            -p 5001:5000 \
            $APP_NAME:latest
          sleep 5
        '''
        sh '''
          for i in $(seq 1 12); do
            STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://host.docker.internal:5001/api/health || echo "000")
            echo "Health check $i/12: HTTP $STATUS"
            [ "$STATUS" = "200" ] && exit 0
            sleep 5
          done
          echo "App did not become healthy" && exit 1
        '''
      }
    }

    stage('Smoke Tests') {
      steps {
        sh '''
          . venv/bin/activate
          pytest tests/smoke/ -v --tb=short -x \
            --base-url=http://host.docker.internal:5001 \
            --html=reports/smoke-report.html \
            --self-contained-html
        '''
      }
      post {
        always {
          publishHTML(target: [
            reportDir: 'reports',
            reportFiles: 'smoke-report.html',
            reportName: 'Smoke Test Report'
          ])
        }
      }
    }

    stage('API Regression') {
      steps {
        sh '''
          . venv/bin/activate
          pytest tests/api/ -v \
            -n 2 \
            --base-url=http://host.docker.internal:5001 \
            --html=reports/api-report.html \
            --self-contained-html \
            --dist=loadfile
        '''
      }
      post {
        always {
          publishHTML(target: [
            reportDir: 'reports',
            reportFiles: 'api-report.html',
            reportName: 'API Regression Report'
          ])
        }
      }
    }

    stage('Cleanup') {
      steps {
        sh '''
          docker stop todo-qa 2>/dev/null || true
          docker rm   todo-qa 2>/dev/null || true
        '''
      }
    }
  }

  post {
    success {
      echo "Pipeline PASSED — Build #${BUILD_NUMBER}"
    }
    failure {
      echo "Pipeline FAILED at stage: ${env.STAGE_NAME}"
    }
    always {
      sh 'docker stop todo-qa 2>/dev/null || true && docker rm todo-qa 2>/dev/null || true'
    }
  }
}
