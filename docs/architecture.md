# Architecture and component responsibilities

## Reference topology

The design uses one central Satellite Server and two regional Capsules. All names and addresses are examples only.

| Component | Example FQDN | Example address | Responsibility |
|---|---|---:|---|
| Satellite Server | satellite01.example.com | 192.168.10.10 | Central content and host management |
| Capsule 1 | capsule01.example.com | 192.168.20.10 | Branch 1 content and services |
| Capsule 2 | capsule02.example.com | 192.168.30.10 | Branch 2 content and services |
| DEV host | rhel-dev01.example.com | 192.168.20.21 | Development validation |
| QA host | rhel-qa01.example.com | 192.168.30.21 | QA validation |
| PROD host | rhel-prod01.example.com | 192.168.30.31 | Production workload |

```mermaid
flowchart TD
  CDN[Red Hat CDN] --> SAT[Satellite Server]
  SAT --> C1[Capsule 1]
  SAT --> C2[Capsule 2]
  C1 --> DEV[DEV RHEL hosts]
  C2 --> QA[QA and PROD RHEL hosts]
  SAT --> CONTENT[Repositories and Content Views]
  CONTENT --> LIFE[Library to DEV to QA to PROD]
  ANS[Ansible control node] --> PRE[Pre-change checks]
  ANS --> POST[Post-change validation]
  PRE --> REPORT[Evidence report]
  POST --> REPORT
```

## Responsibilities

- **Satellite Server:** organization/location management, subscription manifest, repository synchronization, Products, Content Views, filters, lifecycle environments, Activation Keys, host registration, errata, and Remote Execution.
- **Capsule:** configured Satellite services and regional content delivery. A Capsule does not independently approve content; Satellite remains the central content authority.
- **RHEL clients:** consume content from their assigned Satellite/Capsule configuration and install approved package updates.
- **Ansible control node:** performs supplementary read-only pre-checks, post-change validation, and report generation.
- **Leapp:** handles a supported RHEL in-place major-version upgrade. This is separate from routine package patching.

## Content and patch flow

1. Satellite synchronizes approved repository content from Red Hat CDN or configured custom sources.
2. Administrators select repositories and publish a versioned Content View.
3. The Content View version is promoted through Library → DEV → QA → PROD.
4. Capsules receive the content/lifecycle environments required by their managed sites.
5. Hosts register using the appropriate Activation Key and consume their assigned content source.
6. Administrators review errata, patch DEV, validate, then promote the same content version to QA and PROD.
7. Production patching occurs in approved maintenance windows and controlled batches.
8. Operators validate services, reboot status, and compliance; Ansible can collect supplementary evidence.

## Important distinctions

- **Content View:** defines what content is available.
- **Lifecycle Environment:** defines the deployment stage where that content is available.
- **Promotion:** makes a Content View version available in the next environment; it does not install packages.
- **Remote Execution:** runs an approved job on selected hosts; it is not the same as content promotion.
- **Routine patching:** updates packages within a supported RHEL release.
- **Major-version upgrade:** a separate Leapp workflow with its own compatibility assessment, inhibitors, backups, and change approval.

## Design principles

- Keep example infrastructure details sanitized.
- Use exact version-matched Red Hat documentation for product installation and command syntax.
- Separate read-only discovery from disruptive change execution.
- Treat Satellite backup and managed-host/application backup as separate recovery requirements.
- The included Ansible playbooks are templates; they do not install Satellite, deploy Capsules, patch production, or execute Leapp.
