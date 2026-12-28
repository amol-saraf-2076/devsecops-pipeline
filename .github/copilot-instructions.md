# Repository guidance for GitHub Copilot

- Inspect README, relevant source and tests before proposing changes. State assumptions and keep diffs narrowly scoped.
- Prefer existing patterns and standard-library utilities; explain any proposed new dependency.
- Use synthetic or redacted data. Never include credentials, access tokens, customer data, or employer infrastructure details.
- Default to offline, local validation. Never create AWS resources, deploy, run paid API/model calls, or change account settings without explicit maintainer approval.
- Add regression tests for changed behavior, run applicable checks, and report commands and actual results. Do not claim checks passed if they were not run.
- For pull request review, prioritize security, correctness, cost impact, backwards compatibility and reproducible evidence. Explain why each significant finding matters.

## Project context
- `gate.py` applies a canary release policy. Preserve exit code 0 (candidate), 1 (hold), 2 (invalid input). Missing or malformed telemetry must not permit promotion.
- Keep GitHub Actions, GitLab CI and Jenkins checks consistent where practical. Preserve non-root/read-only runtime, scanning, SBOM artifacts and checksum verification.
- Terraform under infra/ is a fixture; never apply it or deploy an image. Do not request production credentials. Use mocked infrastructure validation.
- Run `sh verify.sh` and, when Docker is available and permitted, `sh container.sh`; do not silently ignore failed checks or relax gates.
- A useful first improvement is to check exact error-rate and latency boundaries, malformed telemetry and regression tests, and propose corrections only where supported by evidence.
