# Troubleshooting checklist

- **SSH unreachable:** verify DNS, routing, firewall rules, SSH daemon, key permissions, and inventory address.
- **Privilege escalation fails:** confirm the automation account's approved sudo permissions; do not embed passwords in inventory.
- **Repository unavailable:** verify host registration, content view/lifecycle assignment, repository enablement, and Capsule reachability.
- **Leapp inhibitor present:** read the complete report, consult current Red Hat guidance, remediate the cause, and rerun assessment.
- **Post-upgrade service failure:** capture unit logs, application logs, dependency state, and network/DNS checks; follow the approved recovery plan.

Never disable security controls or ignore upgrade inhibitors as a troubleshooting shortcut.
