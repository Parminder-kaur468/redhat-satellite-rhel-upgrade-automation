# GitHub Actions validation

The workflow at `.github/workflows/validate.yml` runs on pushes and pull requests targeting `main`, and can be started manually.

It performs static checks only:
- Python compilation for the report generator.
- YAML parsing.
- Ansible playbook syntax checks.
- A report-generator smoke test using clearly marked example data.

It does not connect to managed servers, run playbooks against hosts, invoke Leapp, or deploy Satellite/Capsule. A passing workflow is not proof of operational readiness.
