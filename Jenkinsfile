pipeline {
  agent { label 'docker' }
  options {
    disableConcurrentBuilds()
    timeout(time: 25, unit: 'MINUTES')
    skipDefaultCheckout(true)
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Test release policy') { steps { sh 'sh verify.sh' } }
    stage('Terraform checks') {
      steps {
        dir('infra') {
          sh 'terraform fmt -check && terraform init -backend=false && terraform validate && terraform test'
        }
      }
    }
    stage('SonarQube analysis') {
      steps {
        withSonarQubeEnv('sonarqube') { sh 'sonar-scanner' }
      }
    }
    stage('Quality gate') {
      steps {
        timeout(time: 8, unit: 'MINUTES') {
          waitForQualityGate abortPipeline: true
        }
      }
    }
    stage('Container checks') { steps { sh 'sh container.sh' } }
    stage('Trivy') {
      steps {
        sh 'trivy config --severity CRITICAL --exit-code 1 infra'
        sh 'trivy image --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 --input gate.tar'
      }
    }
    stage('Release evidence') {
      steps {
        sh 'sha256sum gate.tar > image.sha256'
        archiveArtifacts artifacts: 'image.sha256', fingerprint: true
      }
    }
  }
  post { always { deleteDir() } }
}
