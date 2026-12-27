# Architecture and component responsibilities

## Logical flow
1. Satellite Server synchronizes and organizes content and lifecycle environments.
2. Capsule provides supported content and infrastructure services closer to managed hosts.
3. Managed RHEL hosts consume approved content from their assigned Satellite/Capsule configuration.
4. Ansible runs read-only readiness checks and records evidence.
5. Leapp performs the OS major-version upgrade only after an independently reviewed change plan.
6. Ansible performs post-change validation and produces an operator-reviewed report.

## Responsibility boundaries
- **Satellite:** content lifecycle, repository synchronization, host management and provisioning capabilities.
- **Capsule:** distributed Satellite services/content delivery for remote sites or network segments.
- **Leapp:** supported in-place major-version upgrade workflow and inhibitors.
- **Ansible:** orchestration, pre-checks, validation, and reporting. It does not replace Leapp.

## Design principle
Keep discovery and validation separate from disruptive change execution. The included playbooks are intentionally read-only.
