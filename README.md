# DevSecOps release pipeline

Should a release be promoted when the latest sample has a 1% error rate? This canary policy holds the release. It distinguishes a failed threshold from malformed telemetry so a broken input cannot silently pass.

[GitHub Actions](https://github.com/amol-saraf-2076/devsecops-pipeline/actions) · [GitLab pipelines](https://gitlab.com/amol-saraf-2076/devsecops-pipeline/-/pipelines) · [Jenkinsfile](Jenkinsfile) · [Terraform](infra/main.tf)

## Try both outcomes

```sh
sh verify.sh
sh container.sh
docker run --read-only --rm -i canary-gate:ci < regression.json
```

The last command intentionally exits with 1. Supply an array of exactly three non-overlapping windows. The caller owns time ordering and deduplication.

| Exit | Meaning | Rule |
| --- | --- | --- |
| 0 | Promote candidate | Every window has at least 100 requests, errors below 1% and p95 below 500 ms. |
| 1 | Hold | At least one window misses a target. |
| 2 | Reject input | A sample is missing, malformed or internally inconsistent. |

## Pipeline evidence

GitHub Actions and GitLab CI exercise the same test and Docker scripts. The image runs without root access and uses a read-only filesystem. Trivy checks infrastructure configuration and blocks fixable critical image vulnerabilities. Review the seven-day CycloneDX software bill of materials and image archive checksum in the job artifacts.

The [Terraform fixture](infra) defines an ECR repository with immutable tags and scanning on push. CI runs a mocked plan. No pipeline applies the plan or deploys a release.

## Jenkins and SonarQube

Use a trusted disposable Linux agent labeled docker with Python 3.13, Docker, Terraform 1.10, Trivy, sonar-scanner and sha256sum. Configure the Jenkins SonarQube Scanner plugin with a server named sonarqube, its credential in Jenkins and a webhook to the Jenkins sonar-webhook endpoint at /sonarqube-webhook/. Use a dedicated project key if you already manage cloudops-canary-gate.

The Jenkins path adds a blocking quality gate before building. It requires a separately configured SonarQube service. The GitHub and GitLab workflows run independently of that service. For a production rollout, pin reviewed scanner and base image digests and isolate build agents from shared infrastructure.

[MIT license](LICENSE) · [Amol Saraf](https://github.com/amol-saraf-2076)
