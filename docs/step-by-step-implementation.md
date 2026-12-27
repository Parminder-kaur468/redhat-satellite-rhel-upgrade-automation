# Red Hat Satellite and RHEL Patch Automation — Step-by-Step Runbook

> This is an implementation guide, not evidence of a live deployment. Confirm Satellite, Capsule, RHEL and Ansible versions against the supported compatibility matrix. Use approved credentials and change controls. Never commit activation keys, passwords, private keys or production inventories.

## Contents
1. Objective and architecture
2. Prerequisites
3. Prepare Ansible control node
4. Configure Satellite content
5. Register RHEL clients
6. Configure and validate Ansible
7. Pre-patch checks
8. Controlled patching
9. Post-patch validation
10. Reporting, rollback and security

## 1. Objective and architecture
Automate RHEL fleet readiness checks, controlled patching, post-patch validation and reporting. Satellite manages subscriptions, repository synchronization, Content Views, activation keys and lifecycle promotion. Ansible runs checks and approved maintenance tasks. Recommended lifecycle: Library → DEV → QA → PROD.

## 2. Prerequisites
- Supported Satellite deployment, valid Red Hat manifest/subscriptions and supported RHEL clients.
- DNS, NTP, firewall and routing connectivity per the exact Satellite release documentation.
- Ansible Core, Python 3, Git and approved SSH/sudo access.
- Change ticket, maintenance window, tested backups and application-owner approval.

On the control node, inspect tools:
    
    cat /etc/redhat-release
    python3 --version
    git --version
    ansible --version

On RHEL, install packages from an approved repository if needed:
    
    sudo dnf install -y ansible-core git python3
    ansible --version

## 3. Prepare Ansible control node
Clone and inspect the project:
    
    git clone https://github.com/Parminder-kaur468/redhat-satellite-rhel-upgrade-automation.git
    cd redhat-satellite-rhel-upgrade-automation
    find . -maxdepth 3 -type f -print | sort
    cat ansible.cfg
    cat inventory/hosts.ini

Edit inventory with approved hostnames only. Example structure:
    
    [rhel_dev]
    rhel-dev-01.example.invalid
    
    [rhel_qa]
    rhel-qa-01.example.invalid
    
    [rhel_prod]
    rhel-prod-01.example.invalid
    
    [rhel:children]
    rhel_dev
    rhel_qa
    rhel_prod

Do not commit real production hostnames/IPs. Test connectivity:
    
    ansible all -i inventory/hosts.ini -m ping

## 4. Configure Satellite content
In the Satellite UI with an authorized administrator:
1. Verify manifest and subscription status.
2. Verify Organization and Locations.
3. Enable the required repositories for each RHEL version and architecture.
4. Synchronize repositories and verify sync status.
5. Create a Content View with the approved repositories and publish a version.
6. Create lifecycle environments DEV, QA and PROD.
7. Promote the same published Content View version through environments only after approval.
8. Create activation keys scoped to the correct organization, lifecycle environment and Content View.
9. Store activation key values in an approved secret manager, never in Git.

Check CLI availability and exact options for your installed release:
    
    hammer --version
    hammer --help
    hammer organization list
    hammer lifecycle-environment list --organization "YOUR_ORG"
    hammer content-view list --organization "YOUR_ORG"

Hammer syntax can vary by Satellite release; verify help before using write operations.

## 5. Register RHEL clients
Check current registration first:
    
    subscription-manager identity
    subscription-manager status

Use the organization's approved registration method. Example only; do not expose activation key in shell history:
    
    sudo subscription-manager register --org="YOUR_ORG_LABEL" --activationkey="YOUR_ACTIVATION_KEY"
    sudo subscription-manager identity
    sudo subscription-manager repos --list-enabled
    sudo dnf clean all
    sudo dnf makecache
    sudo dnf repolist

Do not unregister/re-register production systems as a troubleshooting shortcut.

## 6. Configure and validate Ansible
    
    ansible-inventory -i inventory/hosts.ini --graph
    ansible all -i inventory/hosts.ini -m ping
    ansible-playbook -i inventory/hosts.ini --syntax-check playbooks/pre_upgrade_checks.yml
    ansible all -i inventory/hosts.ini -m setup -a 'filter=ansible_distribution*'

Use Ansible Vault for secrets:
    
    ansible-vault create group_vars/all/vault.yml
    ansible-vault view group_vars/all/vault.yml

## 7. Pre-patch checks
Start with a non-production host:
    
    ansible-playbook -i inventory/hosts.ini playbooks/pre_upgrade_checks.yml --limit rhel-dev-01.example.invalid

Review disk space, repository health, pending updates, service state, kernel and reboot requirements. Resolve blockers before patching.

## 8. Controlled patching
Patching is a change-controlled action. Confirm backup, owner approval, maintenance window and rollback plan. Preview package updates:
    
    ansible rhel_dev -i inventory/hosts.ini -b -m command -a 'dnf check-update'

An approved security-update task can use Ansible's dnf module:
    
    - name: Apply approved security updates
      hosts: rhel_dev
      become: true
      serial: 1
      tasks:
        - name: Apply security errata
          ansible.builtin.dnf:
            name: '*'
            security: true
            state: latest
            update_cache: true

Save this as an approved playbook after adapting it, then execute only after approval:
    
    ansible-playbook -i inventory/hosts.ini playbooks/approved_patch.yml --limit rhel_dev --ask-vault-pass

Do not run blanket updates or reboot production without explicit approval and application-aware planning.

## 9. Post-patch validation
    
    ansible-playbook -i inventory/hosts.ini playbooks/post_upgrade_validation.yml --limit rhel_dev
    ansible rhel_dev -i inventory/hosts.ini -m command -a 'uname -r'
    ansible rhel_dev -i inventory/hosts.ini -m command -a 'systemctl --failed'
    ansible rhel_dev -i inventory/hosts.ini -m command -a 'df -h'

Also validate application endpoints, databases, jobs and monitoring with service owners. Promote to QA/PROD only after sign-off.

## 10. Reporting, rollback and security
Run repository reporting scripts after reviewing their options:
    
    bash scripts/system_health_check.sh
    python3 scripts/generate_report.py
    git status --short

Sanitize reports before publishing. If health checks fail, stop rollout and follow the workload-specific backup/restore or package recovery plan; package downgrade is not universally safe. Review /var/log/rhsm/rhsm.log, journalctl -p err -b and dnf history. Keep least-privilege access, Vault secrets, Satellite backups and tested restore procedures. The repository CI validates files; it does not patch servers.
