pipeline {
  agent any

  environment {
    APP_NAME    = 'todo-flask-api'
    IMAGE_TAG   = "${env.BUILD_NUMBER}"
    APP_PORT    = '5000'
  }

  stages {

    stage('Checkout') {
      steps {
        checkout scm
        bat 'echo Branch: %GIT_BRANCH% Build: %BUILD_NUMBER%'
      }
    }

    stage('Build + Unit Tests') {
      steps {
        bat '''
          python -m venv venv
          call venv\\Scripts\\activate.bat
          pip install -r requirements.txt --quiet
          if not exist reports mkdir reports
          pytest tests\\unit\\ -v --tb=short ^
            --html=reports\\unit-report.html ^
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
        bat '''
          docker build -t %APP_NAME%:%IMAGE_TAG% .
          docker tag %APP_NAME%:%IMAGE_TAG% %APP_NAME%:latest
        '''
      }
    }

    stage('Deploy to Local QA') {
      steps {
        bat '''
          docker stop todo-qa 2>nul || echo "No container to stop"
          docker rm   todo-qa 2>nul || echo "No container to remove"
          docker run -d --name todo-qa -p 5001:5000 %APP_NAME%:latest
        '''
        bat '''
          echo Waiting for app to start...
          ping -n 11 127.0.0.1 > nul
          curl -f http://localhost:5001/api/health || exit 1
        '''
      }
    }

    stage('Smoke Tests') {
      steps {
        bat '''
          call venv\\Scripts\\activate.bat
          pytest tests\\smoke\\ -v --tb=short -x ^
            --base-url=http://localhost:5001 ^
            --html=reports\\smoke-report.html ^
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
        bat '''
          call venv\\Scripts\\activate.bat
          pytest tests\\api\\ -v -n 2 ^
            --base-url=http://localhost:5001 ^
            --html=reports\\api-report.html ^
            --self-contained-html ^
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
        bat '''
          docker stop todo-qa 2>nul || echo "Cleanup done"
          docker rm   todo-qa 2>nul || echo "Cleanup done"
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
      bat 'docker stop todo-qa 2>nul & docker rm todo-qa 2>nul & exit 0'
    }
  }
}