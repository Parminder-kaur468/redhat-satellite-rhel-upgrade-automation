# Red Hat Satellite 6.19, Capsule & RHEL Patch Lifecycle

> **Project status:** Documentation, Ansible templates, reporting utilities, and CI validation are present. The repository has not been verified against a live Satellite/Capsule/RHEL environment. Do not claim a production deployment or successful patch cycle without actual lab evidence.

## Project objective

Design and document an enterprise-style Red Hat Satellite 6.19 environment with two regional Capsules, repository and content management, RHEL host registration, and a controlled monthly patch lifecycle across DEV → QA → PROD. Ansible provides supplementary pre-change checks, post-change validation, and evidence reporting.

The repository also contains a separate, optional RHEL major-version upgrade readiness workstream using Leapp. Routine patching and major-version upgrades are different activities.

## Architecture

```mermaid
flowchart TD
  CDN[Red Hat CDN] --> SAT[Satellite Server]
  SAT --> C1[Capsule 1]
  SAT --> C2[Capsule 2]
  C1 --> DEV[DEV RHEL hosts]
  C2 --> QA[QA and PROD RHEL hosts]
  SAT --> CV[Repositories and Content Views]
  CV --> LE[Library to DEV to QA to PROD]
  ANS[Ansible control node] --> PRE[Read-only pre-checks]
  ANS --> POST[Post-change validation]
  PRE --> REP[Evidence report]
  POST --> REP
```

- **Satellite:** central subscriptions, repository sync, Content Views, lifecycle environments, host management, errata, and remote execution.
- **Capsules:** distributed Satellite services/content for remote sites.
- **RHEL hosts:** consume approved content and install updates during approved maintenance windows.
- **Ansible:** collects readiness/validation evidence and generates reports; it does not replace Satellite or Leapp.

## Detailed guides

- **[Satellite implementation and patch lifecycle](docs/satellite-implementation-and-patch-lifecycle.md):** Satellite 6.19 planning and installation, two Capsule deployments, certificates, repository synchronization, Content Views, DEV/QA/PROD, Activation Keys, host registration, monthly patching, compliance, troubleshooting, and recovery.
- **[Step-by-step Ansible lab guide](docs/step-by-step-implementation-guide.md):** control-node setup, SSH, inventory, Ansible syntax/connectivity, pre/post checks, reporting, and cleanup.
- **[RHEL major-version upgrade runbook](docs/upgrade-runbook.md):** optional Leapp readiness and operator-controlled upgrade gates.

## Repository layout

- `ansible/`: inventory, configuration, playbooks, and roles
- `scripts/`: host health check and Markdown report generator
- `docs/`: project requirements, architecture, implementation guides, runbooks, and troubleshooting
- `reports/`: illustrative report input/output templates
- `.github/workflows/`: static CI validation

## Version and compatibility warnings

The detailed Satellite guide uses Satellite 6.19 / RHEL 9 x86_64 command examples where noted. Repository IDs, package names, UI paths, certificate utility options, supported OS combinations, and sizing must be checked against the exact installed Satellite maintenance release and current Red Hat documentation.

Do not assume RHEL 8.8 can upgrade directly to RHEL 9.8. Confirm the supported source/target path, required minor release, architecture, repositories, and Leapp inhibitors before any major upgrade.

## Quick start (Ansible checks only)

1. Clone this repository and review the documentation.
2. Configure a dedicated, non-production lab inventory.
3. Install Ansible on a supported Linux control node.
4. Run syntax checks:
   ```bash
   ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml
   ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml
   ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_role.yml
   ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_role.yml
   ```
5. Review the playbooks before connecting to a host.
6. Generate a sample report:
   `python3 scripts/generate_report.py reports/example-input.json --output /tmp/upgrade-report.md`
7. Review the GitHub Actions workflow under the repository's **Actions** tab.

The Ansible playbooks are templates and require environment-specific review. Pre-check and post-check playbooks are intended for evidence collection. No playbook in this repository installs Satellite, configures Capsules, patches production hosts, or executes Leapp.

## Safety

- Never store credentials, subscription manifests, activation keys, private keys, certificates, or tokens in Git.
- Use Ansible Vault or an approved secret manager for secrets.
- Use disposable lab systems and least-privilege access.
- Require change approval, verified backup/recovery, console access, and an approved maintenance window before disruptive work.
- Review every command against the exact Satellite and RHEL versions.

## Validation status

GitHub Actions performs static repository checks. It does not contact Satellite, Capsules, or managed RHEL hosts. Live execution has not been verified in a target environment. Example values and report data are illustrative only.

## Additional project: Nutanix Phoenix Doomsday Backup

This repository also contains a separate Nutanix recovery-readiness project. It documents how to assess Foundation tooling, prepare a supported Foundation build environment, generate Phoenix media for validated ESXi/AHV combinations, verify SHA-256 checksums, retain copies outside both datacentres, and record boot/recovery testing.

- **[Nutanix Phoenix project overview](projects/nutanix-phoenix-doomsday-backup/README.md)**
- [Detailed Foundation and Phoenix implementation runbook](projects/nutanix-phoenix-doomsday-backup/docs/implementation-runbook.md)
- [Architecture and media workflow](projects/nutanix-phoenix-doomsday-backup/docs/architecture.md)
- [Manager overview and project explanation](projects/nutanix-phoenix-doomsday-backup/docs/manager-overview.md)
- [Execution checklist](projects/nutanix-phoenix-doomsday-backup/checklists/execution-checklist.md)
- [Media manifest template](projects/nutanix-phoenix-doomsday-backup/templates/media-manifest.csv)
- [Phoenix ISO SHA-256 verification script](projects/nutanix-phoenix-doomsday-backup/scripts/verify_phoenix_iso.sh)

The Nutanix materials are a documented runbook and templates, not evidence of a completed Foundation deployment, ISO generation, external upload, or hardware recovery test. Follow the exact current Nutanix procedure for the installed Foundation release; command-line options and compatibility vary by version.
