pipeline {
  agent { label 'docker' }
  options {
    disableConcurrentBuilds()
    timeout(time: 25, unit: 'MINUTES')
    skipDefaultCheckout(true)
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Secret scan') {
      steps {
        sh '''
          if [ "$(git rev-parse --is-shallow-repository)" = true ]; then
            git fetch --unshallow --tags
          fi
          docker run --rm -v "$WORKSPACE:/repo:ro" ghcr.io/gitleaks/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f git --redact --verbose /repo
        '''
      }
    }
    stage('Test release policy') { steps { sh 'sh verify.sh' } }
    stage('Terraform checks') {
      steps {
        dir('infra') {
          sh 'terraform fmt -check && terraform init -backend=false -lockfile=readonly && terraform validate && terraform test'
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
        sh 'docker run --rm -v "$WORKSPACE/infra:/config:ro" aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 config --severity CRITICAL --exit-code 1 /config'
        sh 'docker run --rm -v "$WORKSPACE/gate.tar:/gate.tar:ro" aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 --db-repository ghcr.io/aquasecurity/trivy-db:2 image --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 --input /gate.tar'
      }
    }
    stage('SBOM') {
      steps {
        sh 'docker run --rm -v "$WORKSPACE:/work" -w /work aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 image --format cyclonedx --output sbom.cdx.json --input gate.tar'
      }
    }
    stage('Release evidence') {
      steps {
        sh 'sha256sum gate.tar > image.sha256'
        sh 'sha256sum -c image.sha256'
        archiveArtifacts artifacts: 'gate.tar,sbom.cdx.json,image.sha256', fingerprint: true
      }
    }
  }
  post { always { deleteDir() } }
}
