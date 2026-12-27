# Requirements and prerequisites

## Project scope

This project documents a Satellite 6.19 environment with one central Satellite Server, two regional Capsules, repository/content management, RHEL host registration, and DEV → QA → PROD patch lifecycle management. Ansible is used for supplementary checks and reporting. A separate optional runbook covers RHEL major-version upgrade readiness.

## Product and entitlement requirements

- Red Hat Satellite subscription/entitlement and a valid subscription manifest for the intended organization.
- Supported RHEL subscriptions for Satellite, Capsules, and managed hosts as required by the chosen deployment model.
- Exact Satellite maintenance release and supported RHEL OS/architecture combination confirmed from current Red Hat documentation.
- Access to the Red Hat CDN and required repositories.
- Current Red Hat documentation for installation, Capsule certificates, content management, patching, backup/recovery, and Leapp if major upgrades are in scope.

A general RHEL developer subscription should not be assumed to include all Satellite entitlements.

## Infrastructure requirements

- One supported Satellite Server host.
- Two supported Capsule hosts (as described by the reference architecture).
- One or more dedicated RHEL lab clients representing DEV, QA, and PROD.
- Stable FQDNs and forward/reverse DNS for all infrastructure hosts.
- Network connectivity and firewall rules based on the exact release's official port matrix.
- Chrony/NTP time synchronization.
- Storage, CPU, memory, and swap sized using the official guide for host count, enabled features, repository volume, and retention.
- Backup and tested recovery plans for Satellite and managed RHEL workloads separately.

The example architecture uses documentation-only IP addresses. Replace them only in a private lab inventory; do not publish internal addresses.

## Automation/control-node tooling

- Supported Linux control node with Ansible.
- Git and Python 3 for repository/report tooling.
- SSH client and key-based access to managed RHEL lab hosts.
- Python dependencies, if any, installed in an isolated virtual environment.
- Ansible privilege escalation only where required and approved.

## Lab sizing note

An 8 GB workstation is appropriate for writing documentation, editing playbooks, generating reports, and running basic syntax checks. It should not be treated as sufficient to host a full Satellite + two Capsules + managed-host topology. Use approved remote lab infrastructure if needed and monitor cloud costs.

## Access, security, and change controls

- Dedicated lab systems; never target production by default.
- Least-privilege accounts and SSH key-based access.
- Do not store passwords, private keys, subscription manifests, activation keys, or certificate archives in Git.
- Use Ansible Vault or an approved secret manager where automation requires secrets.
- SELinux and host firewall configured according to supported product documentation.
- Verified backups/recovery, console access, change approval, and maintenance window before patching or major upgrades.
- Application-owner approval and validation criteria for each environment.
