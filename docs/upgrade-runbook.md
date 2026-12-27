# RHEL major-version upgrade runbook (template)

> This is a planning template, not authorization to upgrade. Confirm the supported upgrade path for the exact RHEL minor releases and architecture in current Red Hat documentation.

## 1. Preparation
- Record source release, architecture, kernel, enabled repositories, installed packages, storage layout, and application owners.
- Confirm the selected source-to-target path is supported by Leapp.
- Confirm Satellite content views/lifecycle environments expose the required supported repositories.
- Review Leapp known issues and inhibitors.
- Confirm backup/snapshot completion and recovery procedure.
- Obtain change approval and maintenance window.

## 2. Read-only readiness checks
Run from the repository root:
```bash
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml --limit <approved-host>
```
Review storage, memory, service state, repository availability, and application-specific checks.

## 3. Leapp assessment (operator-controlled)
On a disposable lab host, follow the current official Leapp procedure for the exact supported path. Review the complete assessment report and resolve all inhibitors. Do not bypass inhibitors simply to make an upgrade proceed.

## 4. Execution window
Only an authorized operator should run the documented Leapp upgrade procedure after approvals, backup verification, console access, and rollback/recovery readiness. This repository intentionally contains no automated upgrade command.

## 5. Post-upgrade validation
```bash
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml --limit <approved-host>
```
Also validate application health, monitoring, security agents, backup agents, network connectivity, and business transactions.

## 6. Closeout
Attach evidence to the change record, document deviations, obtain service-owner acceptance, and update inventory/CMDB records.
