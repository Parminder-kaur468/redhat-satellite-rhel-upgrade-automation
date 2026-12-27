# Detailed Step-by-Step Procedure: Red Hat Satellite and RHEL Patch Automation

> Documentation and automation templates only; no live deployment is claimed. Confirm commands against your installed Satellite, RHEL and Ansible versions. Use approved credentials, backups and change windows.

## 1. Understand the workflow
Satellite synchronizes repositories, publishes Content Views and promotes them through DEV → QA → PROD. Activation keys register clients into the correct lifecycle environment. Ansible performs readiness checks, approved patching and post-patch validation.

## 2. Prepare the control node
On a supported RHEL control node:
    
    cat /etc/redhat-release
    python3 --version
    sudo dnf install -y git python3 ansible-core
    ansible --version
    git --version

Clone and inspect:
    
    git clone https://github.com/Parminder-kaur468/redhat-satellite-rhel-upgrade-automation.git
    cd redhat-satellite-rhel-upgrade-automation
    find . -maxdepth 3 -type f -print | sort
    cat ansible.cfg

## 3. Configure inventory
Edit inventory/hosts.ini with lab hosts:
    
    [rhel_dev]
    dev-rhel-01.example.invalid
    
    [rhel_qa]
    qa-rhel-01.example.invalid
    
    [rhel_prod]
    prod-rhel-01.example.invalid
    
    [rhel:children]
    rhel_dev
    rhel_qa
    rhel_prod

Validate:
    
    ansible-inventory -i inventory/hosts.ini --graph
    ansible-inventory -i inventory/hosts.ini --list

Do not commit production hostnames, IPs or credentials.

## 4. Prepare SSH and Ansible access
Verify approved SSH and sudo access to one DEV client:
    
    ssh USER@dev-rhel-01.example.invalid
    sudo -v
    exit

Then:
    
    ansible rhel_dev -i inventory/hosts.ini -m ping
    ansible rhel_dev -i inventory/hosts.ini -m command -a 'hostnamectl'

Use a dedicated least-privilege automation account. Store secrets with Ansible Vault or an approved secret manager:
    
    ansible-vault create group_vars/all/vault.yml
    ansible-vault view group_vars/all/vault.yml

## 5. Configure Satellite content
In the Satellite UI:
1. Verify organization, location and manifest/subscription status.
2. Enable repositories matching RHEL version, architecture and required add-ons.
3. Synchronize repositories and confirm successful sync.
4. Create a Content View and add approved repositories.
5. Publish a Content View version.
6. Create lifecycle environments DEV, QA and PROD.
7. Promote the same published version through each environment after testing and approval.
8. Create activation keys scoped to the correct organization, Content View and lifecycle environment.
9. Protect activation keys; never commit them to Git.

Read-only Hammer discovery (syntax varies by Satellite release):
    
    hammer --version
    hammer --help
    hammer organization list
    hammer lifecycle-environment list --organization "YOUR_ORG"
    hammer content-view list --organization "YOUR_ORG"

Run hammer subcommand --help before any create, publish or promote operation. Do not copy write commands from another Satellite release without checking.

## 6. Register one DEV client
Check existing registration:
    
    subscription-manager identity
    subscription-manager status
    subscription-manager repos --list-enabled

Use the organization's approved registration method. Example only:
    
    sudo subscription-manager register --org="ORG_LABEL" --activationkey="ACTIVATION_KEY"
    sudo subscription-manager identity
    sudo dnf clean all
    sudo dnf makecache
    sudo dnf repolist

Do not expose activation keys in shell history. Confirm the host appears in Satellite with the intended Content View and lifecycle environment.

## 7. Validate project playbooks
    
    ansible-playbook -i inventory/hosts.ini --syntax-check playbooks/pre_upgrade_checks.yml
    ansible-playbook -i inventory/hosts.ini --syntax-check playbooks/post_upgrade_validation.yml
    ansible-playbook -i inventory/hosts.ini --syntax-check playbooks/satellite_client_health.yml
    ansible rhel_dev -i inventory/hosts.ini -m ping

## 8. Run pre-patch checks
Start with one DEV client:
    
    ansible-playbook -i inventory/hosts.ini playbooks/pre_upgrade_checks.yml --limit dev-rhel-01.example.invalid

Review disk space, repositories, pending updates, services, kernel and reboot status. Stop if a prerequisite fails.

## 9. Review updates and errata
On the client:
    
    sudo dnf repolist
    sudo dnf check-update
    sudo dnf updateinfo list security

dnf check-update can return exit code 100 when updates are available. Review the package list and errata with the system owner.

## 10. Apply approved patches in DEV
Verify backups and obtain change approval. Example task for a separately reviewed playbook:
    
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

Validate and run only after approval:
    
    ansible-playbook -i inventory/hosts.ini --syntax-check playbooks/approved_patch.yml
    ansible-playbook -i inventory/hosts.ini playbooks/approved_patch.yml --limit dev-rhel-01.example.invalid --ask-vault-pass

Do not patch QA/PROD until DEV is signed off. Do not reboot without explicit approval.

## 11. Post-patch validation
    
    ansible-playbook -i inventory/hosts.ini playbooks/post_upgrade_validation.yml --limit dev-rhel-01.example.invalid
    ansible dev-rhel-01.example.invalid -i inventory/hosts.ini -m command -a 'uname -r'
    ansible dev-rhel-01.example.invalid -i inventory/hosts.ini -m command -a 'systemctl --failed'
    ansible dev-rhel-01.example.invalid -i inventory/hosts.ini -m command -a 'df -h'
    ansible dev-rhel-01.example.invalid -i inventory/hosts.ini -m command -a 'uptime'

Have application owners validate endpoints, databases, jobs and monitoring. Promote the same Content View version to QA and then PROD only after approval.

## 12. Reports and troubleshooting
    
    bash scripts/system_health_check.sh
    python3 scripts/generate_report.py
    journalctl -p err -b --no-pager
    sudo tail -100 /var/log/dnf.log
    sudo tail -100 /var/log/rhsm/rhsm.log
    sudo dnf history

Sanitize reports before publishing. Package downgrade is not universally safe; follow workload-specific recovery/restore procedures. Record errata, Content View version, approvals and validation evidence.
