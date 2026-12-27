# Requirements and prerequisites

## Tooling
- Ansible on a supported Linux control node.
- SSH connectivity from the control node to managed RHEL hosts.
- Git for source control.
- Red Hat Satellite Server and Capsule entitlements/access appropriate to the lab.
- RHEL subscriptions and repositories required by the selected release path.
- Leapp packages and current Red Hat upgrade guidance for the exact source/target releases.

## Lab sizing
A complete Satellite + Capsule + managed-host topology is resource-intensive. An 8 GB workstation is appropriate for writing playbooks, documentation, and basic syntax checks; it should not be treated as sufficient to host a full Satellite Server and Capsule environment. Consider approved remote lab infrastructure and monitor cloud costs.

## Access and change controls
- Dedicated lab systems; never point examples at production by default.
- SSH key-based access and least privilege.
- Ansible privilege escalation only where required.
- Backups/snapshots with a tested recovery method.
- Out-of-band/console access and an approved maintenance window.
- Verified application compatibility and stakeholder approval.
