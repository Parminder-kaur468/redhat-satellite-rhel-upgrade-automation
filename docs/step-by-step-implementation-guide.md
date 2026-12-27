# Step-by-step implementation guide

> **Project scope update:** The full Satellite 6.19 deployment and patch-management workflow is documented in [Satellite implementation and patch lifecycle](satellite-implementation-and-patch-lifecycle.md). Read that guide for the two-Capsule architecture, Satellite installation, certificate setup, repositories, Content Views, lifecycle environments, Activation Keys, host registration, and monthly DEV/QA/PROD patching. This document focuses on preparing an Ansible control node and running the repository's supplementary checks.


> **Scope and safety:** This guide takes you from an empty working folder to running the repository's read-only Ansible checks against a dedicated lab RHEL host. Satellite/Capsule setup and the Leapp major-version upgrade are controlled operator activities because exact procedures depend on licensed product versions, topology, and the Red Hat-supported upgrade path. This repository has not been run against a live environment. Do not use production hosts for a first run.

## 1. Understand what you are building

1. **Satellite Server** manages subscriptions, repositories, content views, lifecycle environments, and host registration.
2. **Capsule** provides supported Satellite services/content closer to remote hosts, where your architecture requires it.
3. **RHEL managed host** receives approved content and is the system being assessed.
4. **Ansible control node** connects over SSH and gathers pre-upgrade or post-upgrade evidence.
5. **Leapp** performs the actual supported major-version upgrade. The included Ansible playbooks do not run Leapp and do not change the operating system.

Keep discovery/validation separate from the disruptive upgrade phase.

## 2. Decide where to run the lab

Recommended topology:
- One supported Linux control node (a small Ubuntu VM or existing Linux workstation).
- One disposable RHEL lab host that you are authorized to administer.
- Access to a licensed Satellite Server/Capsule environment if you want to practise the Satellite portion.
- SSH connectivity from the control node to the RHEL host.

An 8 GB workstation is suitable for editing files and basic Ansible checks. Do not assume it can host a full Satellite Server + Capsule + managed-host topology. Use approved remote lab infrastructure if needed; monitor cloud costs and shut resources down when finished.

Before proceeding:
- Do not use work or production servers without explicit authorization.
- Do not use employer hostnames, IPs, activation keys, certificates, or internal screenshots in this public portfolio.
- Confirm you have a supported RHEL subscription and required Satellite entitlements.
- Have console/out-of-band access to the lab host before any OS upgrade attempt.

## 3. Prepare the Linux control node

The commands below use Ubuntu/Debian. On another distribution, use its supported package manager and Ansible installation instructions.

~~~bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip ansible openssh-client
~~~

Confirm the tools:

~~~bash
git --version
python3 --version
ansible --version
ssh -V
~~~

If your distribution's Ansible package is too old, follow current official Ansible installation documentation rather than mixing system Python packages with pip packages.

## 4. Download your GitHub project

~~~bash
git clone https://github.com/Parminder-kaur468/redhat-satellite-rhel-upgrade-automation.git
cd redhat-satellite-rhel-upgrade-automation
find . -maxdepth 4 -type f | sort
~~~

Read the project documents before executing anything:

~~~bash
less docs/requirements.md
less docs/architecture.md
less docs/upgrade-runbook.md
less docs/troubleshooting.md
~~~

## 5. Configure a dedicated lab RHEL host

Provision a disposable RHEL host through an approved lab. Record its hostname, IP, RHEL release, architecture, and owner.

On the RHEL host:

~~~bash
hostnamectl
cat /etc/redhat-release
uname -m
ip -brief address
~~~

Check SSH. On RHEL systems where OpenSSH Server is installed:

~~~bash
sudo systemctl status sshd
sudo systemctl enable --now sshd
~~~

Allow SSH through the host firewall only if required by lab policy, and only from the control node's trusted network. Do not expose SSH publicly as a shortcut.

### Create an automation account

Have an administrator create a dedicated account using the approved access procedure. Example commands (review the sudo policy first):

~~~bash
sudo useradd --create-home --shell /bin/bash automation
sudo install -d -m 0700 -o automation -g automation /home/automation/.ssh
~~~

Add the control node's public SSH key to the automation account's authorized keys through a secure method. Never paste private keys into GitHub or this repository.

If privilege escalation is required, grant only the sudo permissions approved for the lab. Do not blindly grant unrestricted sudo on shared or production systems.

### Test SSH from the control node

Replace the placeholder with the lab host address:

~~~bash
ssh automation@<LAB_RHEL_HOST>
~~~

Accept the host key only after verifying its fingerprint through a trusted channel. Exit with the exit command.

## 6. Configure Ansible inventory

Open the inventory:

~~~bash
nano ansible/inventory/hosts.ini
~~~

Replace the documentation-only example host with your disposable lab host. Example:

~~~ini
[rhel_targets]
rhel-lab-01 ansible_host=<LAB_RHEL_HOST>

[rhel_targets:vars]
ansible_user=automation
ansible_ssh_private_key_file=~/.ssh/id_ed25519
~~~

Replace the placeholder with the real IP or DNS name. Ensure the private key exists on the control node:

~~~bash
chmod 600 ~/.ssh/id_ed25519
~~~

Do not commit real host addresses, internal DNS names, usernames, or organization-specific details to a public repository. Keep the sample inventory sanitized and use a local untracked inventory file if needed.

Check the inventory:

~~~bash
ansible-inventory -i ansible/inventory/hosts.ini --graph
ansible-inventory -i ansible/inventory/hosts.ini --list
~~~

## 7. Test Ansible connectivity

Test connectivity without running a playbook:

~~~bash
ansible rhel_targets -i ansible/inventory/hosts.ini -m ansible.builtin.ping
~~~

A successful response includes "ping": "pong". This confirms Ansible connectivity; it does not confirm Satellite registration or upgrade readiness.

Test privilege escalation only if permitted:

~~~bash
ansible rhel_targets -i ansible/inventory/hosts.ini -b -m ansible.builtin.command -a "id"
~~~

If sudo prompts for a password, use:

~~~bash
ansible rhel_targets -i ansible/inventory/hosts.ini -b --ask-become-pass -m ansible.builtin.command -a "id"
~~~

The effective user should be root. Never put the become password in inventory or a plain-text file.

## 8. Prepare Satellite content and host registration

This is a workflow checklist, not a click-by-click UI guide: menu names and supported features vary by Satellite release and permissions. Follow official documentation for the exact installed version.

1. Confirm Satellite Server and any required Capsule are healthy and correctly entitled.
2. Synchronize only the Red Hat repositories required by the approved source and target releases.
3. Create or review the content view containing the required repositories.
4. Publish and promote that content view through approved lifecycle environments.
5. Confirm the target host's activation key maps it to the correct organization, lifecycle environment, content view, and subscriptions.
6. Confirm the host can reach its assigned Satellite/Capsule services and resolve required DNS names.
7. Register the disposable RHEL host using the activation-key procedure generated by your Satellite administrator.

A typical subscription-manager registration pattern is shown only to explain the operation. Use the exact command generated by your Satellite administrator; do not guess the organization or activation key:

~~~bash
sudo subscription-manager register --org="<ORG_LABEL>" --activationkey="<ACTIVATION_KEY>"
~~~

Never put a real activation key in this public repository, shell history, screenshots, or reports. Use an approved secure method.

Check registration and repository state:

~~~bash
sudo subscription-manager identity
sudo subscription-manager status
sudo subscription-manager repos --list-enabled
~~~

Output varies by subscription model and Satellite configuration. Ask the Satellite administrator to resolve entitlement, content-view, or repository issues rather than enabling random repositories.

## 9. Run syntax checks before connecting to hosts

From the repository root:

~~~bash
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_role.yml
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_role.yml
~~~

Syntax checks parse playbooks. They do not connect to hosts or prove tasks work on your RHEL release.

## 10. Run the pre-upgrade evidence collection

Start with one approved lab host. Review the playbook before running it.

Run the task-based playbook:

~~~bash
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml --limit rhel-lab-01
~~~

If sudo requires a password:

~~~bash
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml --limit rhel-lab-01 --ask-become-pass
~~~

Alternatively, run the role-based version:

~~~bash
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_role.yml --limit rhel-lab-01
~~~

The checks collect OS release, kernel, memory, filesystem capacity, and failed systemd units. Review all output. These checks are evidence collection, not a complete Leapp readiness assessment.

Save a local execution log without committing host-specific output:

~~~bash
mkdir -p local-evidence
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml --limit rhel-lab-01 | tee local-evidence/pre-upgrade.log
~~~

Redact hostnames, IPs, usernames, serial numbers, repository names, and other sensitive details before sharing evidence.

## 11. Complete the Leapp readiness assessment separately

Ansible does not replace Leapp. Before an upgrade:

1. Confirm the exact source and target minor releases, architecture, and upgrade path are supported by current Red Hat documentation.
2. Confirm target release repositories and required packages are available through the approved Satellite content view.
3. Check application/vendor compatibility and third-party drivers, agents, and kernel modules.
4. Review storage, boot configuration, filesystems, disk space, network dependencies, and backup/recovery.
5. Follow the official Leapp assessment procedure for the exact source release and supported target. Package names and command syntax can differ by release.
6. Read the complete Leapp report and resolve every inhibitor and warning according to Red Hat guidance.
7. Repeat the assessment after remediation and retain the report with change evidence.

**Do not assume RHEL 8.8 can upgrade directly to RHEL 9.8.** The supported path may require an intermediate minor release or other preparation. Never suppress or bypass inhibitors to force an upgrade.

## 12. Execute the upgrade only under an approved change

This repository intentionally does not automate the disruptive Leapp upgrade. Only the authorized operator should execute the current Red Hat procedure after confirming:

- Supported source-to-target path for the exact host.
- Leapp assessment completed and all inhibitors resolved.
- Application owner and change approver sign-off.
- Verified backup or snapshot and tested recovery procedure.
- Console/out-of-band access.
- Approved maintenance window and stakeholder communication.
- Monitoring, backup, security, and application teams ready for validation.

Follow the official Red Hat upgrade guide for the exact release and your organization's change process. A VM snapshot is not a complete backup unless the recovery design has been tested.

## 13. Run post-upgrade validation

After the operator completes the upgrade and confirms the host has rebooted, reconnect and verify the release manually:

~~~bash
ssh automation@<LAB_RHEL_HOST>
cat /etc/redhat-release
uname -r
exit
~~~

Run the standard post-upgrade playbook:

~~~bash
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml --limit rhel-lab-01
~~~

Or the role-based version:

~~~bash
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_role.yml --limit rhel-lab-01
~~~

The included validation collects OS release, kernel, failed systemd units, and root filesystem usage. It is not a substitute for application acceptance testing.

Also validate with service owners:
- Critical application services and business transactions.
- DNS, routing, firewall rules, storage mounts, and time synchronization.
- Monitoring, logging, vulnerability/security agents, and backup agents.
- Satellite registration, content access, and repository configuration.
- Scheduled jobs, integrations, and application dependencies.

Capture output and record pass/fail results. If critical services fail, follow the approved recovery plan; do not improvise destructive fixes.

## 14. Generate a Markdown evidence report

Inspect the example input:

~~~bash
cat reports/example-input.json
~~~

Generate a local report:

~~~bash
python3 scripts/generate_report.py reports/example-input.json --output /tmp/upgrade-report.md
~~~

Read it:

~~~bash
less /tmp/upgrade-report.md
~~~

The example input and report are illustrative, not evidence that an upgrade was performed. Replace example values only with sanitized, verified lab evidence. Never publish secrets or unredacted logs.

## 15. Validate the repository locally

~~~bash
python3 scripts/generate_report.py --help
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_checks.yml
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_validation.yml
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/pre_upgrade_role.yml
ansible-playbook --syntax-check -i ansible/inventory/hosts.ini ansible/playbooks/post_upgrade_role.yml
~~~

If GitHub Actions is enabled, push a documentation or code change and inspect the repository's Actions tab. A successful workflow validates only the checks configured in CI; it does not test a live Satellite or RHEL host.

## 16. Commit only sanitized project changes

~~~bash
git status --short
git diff --check
git diff
~~~

Do not commit local inventory, secrets, logs, or real infrastructure identifiers. Review .gitignore and stage only intended files:

~~~bash
git add docs/ README.md
git status --short
git commit -m "Add detailed project implementation guide"
git push
~~~

If Git asks you to configure an identity, use your own Git author details:

~~~bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
~~~

Use GitHub authentication through an approved credential manager or SSH. Never put a personal access token in a command, script, or repository file.

## 17. Troubleshooting

| Symptom | What to check |
|---|---|
| UNREACHABLE | DNS/IP, route, firewall, SSH service, key path, username, and host-key verification. |
| Permission denied | Correct account, authorized key, file permissions, and SSH server logs. |
| sudo/become failure | Approved sudo policy; use --ask-become-pass only when appropriate. |
| Host not in inventory | Run ansible-inventory --graph; check group and hostname spelling. |
| Repository unavailable | Host registration, activation-key mapping, content view, lifecycle environment, repository sync, and Capsule reachability. |
| Leapp inhibitor | Read the full report, consult current Red Hat guidance, remediate, and reassess. |
| Failed service after reboot | Check systemctl status <service> and journalctl -u <service> --since "1 hour ago"; follow the service owner's recovery procedure. |

Useful read-only diagnostics on a RHEL host:

~~~bash
systemctl --failed
df -hP
free -h
ip -brief address
sudo subscription-manager identity
~~~

Do not disable security controls, ignore inhibitors, or make production changes as a troubleshooting shortcut.

## 18. Clean up the lab

1. Remove temporary cloud resources using the provider's approved process.
2. Revoke temporary credentials and remove temporary SSH access.
3. Unregister or delete the disposable host from Satellite only if required by the lab owner and documented cleanup process.
4. Retain only sanitized evidence needed for the portfolio.
5. Confirm no secrets or private infrastructure details were committed.

## 19. Describe the project accurately in your portfolio

Until you have completed and recorded a real lab execution, describe this as an **automation project design with implementation-ready Ansible templates and CI validation**, not as a completed production upgrade. You can accurately discuss architecture, safety controls, playbook design, reporting, and what you learned while building it.

When you later perform the lab, update the documentation with exact tested versions, sanitized commands, actual test results, and limitations. Never invent success output.
