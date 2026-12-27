# Red Hat Satellite & RHEL Upgrade Automation

> **Status:** Implementation-ready lab templates. Not executed or validated against a live Satellite, Capsule, or RHEL environment.

## Objective
Design an operations workflow for managing RHEL content with Red Hat Satellite/Capsule and coordinating a controlled RHEL 8-to-9 in-place upgrade using Leapp and Ansible.

## Architecture
```mermaid
flowchart TD
  A[Red Hat Satellite Server] --> B[Satellite Capsule]
  B --> C[Managed RHEL Hosts]
  D[Ansible Control Node] --> E[Pre-upgrade Checks]
  E --> F[Leapp Readiness Assessment]
  F --> G[Approved Upgrade Window]
  G --> H[Post-upgrade Validation]
  H --> I[Upgrade Report]
```

Satellite and Capsule provide content and management services. Leapp performs the operating-system major-version upgrade; Ansible orchestrates checks and reporting.

## Repository layout
- `ansible/`: inventory, configuration, and playbooks
- `scripts/`: host health check
- `docs/`: requirements, design, runbook, troubleshooting, and the detailed step-by-step implementation guide
- `reports/`: illustrative report input and output templates
- `.github/workflows/`: static CI validation

## Compatibility warning
Do not assume RHEL 8.8 can upgrade directly to RHEL 9.8. Confirm the supported source/target path, required minor release, architecture, repositories, and inhibitors in current Red Hat Leapp documentation and lifecycle guidance before any change. This repository uses variables rather than asserting a universal path.

## Detailed implementation guide

For the complete beginner-friendly walkthrough—including Linux control-node setup, SSH access, inventory configuration, Satellite content preparation, Ansible syntax/connectivity checks, pre-upgrade evidence collection, Leapp safety gates, post-upgrade validation, report generation, troubleshooting, and cleanup—see [docs/step-by-step-implementation-guide.md](docs/step-by-step-implementation-guide.md).

## Quick start (controller-side checks only)
1. Review and edit `ansible/inventory/hosts.ini`.
2. Install Ansible on a supported Linux control node.
3. Run syntax checks:
   ```bash
   ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml
   ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml
   ```
4. Review the runbook before connecting to any managed host.
5. Generate a Markdown evidence report from the example JSON:
   `python3 scripts/generate_report.py reports/example-input.json --output /tmp/upgrade-report.md`
6. Review GitHub Actions results under the repository's **Actions** tab.

The playbooks are templates and require environment-specific review. Pre-check and post-check playbooks are read-only. No playbook in this repository performs the Leapp upgrade.

## Safety
- Never store credentials, activation keys, private keys, or tokens in Git.
- Use Ansible Vault or an approved secret manager for secrets.
- Test in a disposable non-production environment.
- Require a change ticket, backup/recovery plan, console access, and approved maintenance window.
- Review every command and variable against exact RHEL/Satellite versions.

## Validation status
GitHub Actions performs static YAML, Python, Ansible syntax, and report-generator checks. It does not contact managed hosts. Live execution has **not** been verified in a target environment. Example outputs are illustrative only.
