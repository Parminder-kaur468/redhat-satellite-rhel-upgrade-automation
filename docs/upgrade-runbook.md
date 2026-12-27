# RHEL major-version upgrade readiness runbook (separate workstream)

> This is an optional workstream and is not the same as monthly Satellite patch lifecycle management. It is a planning template, not authorization to upgrade. Confirm the supported source/target path for the exact RHEL minor releases and architecture in current Red Hat documentation.

## Relationship to the Satellite patch lifecycle

Satellite Content Views and lifecycle environments control which package content is available to hosts. Routine patching updates packages within the installed RHEL major version. A major-version upgrade changes the operating-system release and must follow the supported Leapp process. Promoting a Content View does not perform a major upgrade.

## 1. Preparation

- Record source release, architecture, kernel, enabled repositories, installed packages, storage layout, and application owners.
- Confirm the selected source-to-target path is supported by Leapp.
- Confirm Satellite content views/lifecycle environments expose the required supported repositories.
- Review Leapp known issues and inhibitors.
- Confirm backup/snapshot completion and recovery procedure.
- Obtain change approval and maintenance window.
- Confirm console/out-of-band access and application/vendor compatibility.

## 2. Read-only readiness checks

Run from the repository root:

```bash
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml --limit <approved-host>
```

Review storage, memory, service state, repository availability, and application-specific checks.

## 3. Leapp assessment (operator-controlled)

On a disposable lab host, follow the current official Leapp procedure for the exact supported path. Review the complete assessment report and resolve all inhibitors. Do not bypass inhibitors simply to make an upgrade proceed.

Do not assume RHEL 8.8 can upgrade directly to RHEL 9.8. An intermediate minor release or additional preparation may be required.

## 4. Execution window

Only an authorized operator should run the documented Leapp upgrade procedure after approvals, backup verification, console access, and recovery readiness. This repository intentionally contains no automated upgrade command.

## 5. Post-upgrade validation

```bash
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml --limit <approved-host>
```

Also validate application health, monitoring, security agents, backup agents, network connectivity, Satellite registration/content access, and business transactions.

## 6. Closeout

Attach sanitized evidence to the change record, document deviations, obtain service-owner acceptance, and update inventory/CMDB records.
