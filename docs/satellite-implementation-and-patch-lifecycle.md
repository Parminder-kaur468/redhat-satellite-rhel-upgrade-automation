# Red Hat Satellite 6.19, Capsule deployment, content management, and patch lifecycle

> **Implementation status:** This is a detailed implementation record and lab runbook based on the project design notes. Example hostnames, addresses, organization names, repository IDs, and patch results are placeholders. Do not describe any phase as completed unless you performed it and retained sanitized evidence. Check every procedure against the installed Satellite 6.19 maintenance release and supported RHEL release.

## 1. Project objective and scope

Design a central Red Hat Satellite environment with two regional Capsules, manage RHEL content through repositories and Content Views, register managed hosts, and operate a controlled DEV → QA → PROD patch lifecycle. Ansible provides supplementary pre-change checks, post-change validation, and reporting.

Workstreams:
1. Satellite Server installation and health verification.
2. Two Capsule deployments, certificates, feature verification, and content synchronization.
3. Subscription manifest, Red Hat repositories, custom products, Content Views, filters, and lifecycle environments.
4. Activation Keys and RHEL host registration.
5. Errata review, monthly content publication, staged patching, reboot checks, compliance, and recovery.
6. Ansible evidence collection and reporting.
7. Optional separate RHEL major-version upgrade readiness using Leapp.

**Important separation:** Satellite patch lifecycle management updates packages within a supported RHEL release. A RHEL major-version upgrade is a separate controlled workflow. Content View promotion does not perform an OS upgrade, and the Ansible playbooks in this repository do not run Leapp.

## 2. Reference architecture

The example is a central Satellite site with two remote sites. All names and addresses are documentation-only.

| Component | Example FQDN | Example address | Responsibility |
|---|---|---:|---|
| Satellite Server | satellite01.example.com | 192.168.10.10 | Central content and host management |
| Capsule 1 | capsule01.example.com | 192.168.20.10 | Branch 1 content and services |
| Capsule 2 | capsule02.example.com | 192.168.30.10 | Branch 2 content and services |
| DEV host | rhel-dev01.example.com | 192.168.20.21 | Development validation |
| QA host | rhel-qa01.example.com | 192.168.30.21 | QA validation |
| PROD host | rhel-prod01.example.com | 192.168.30.31 | Production workload |

~~~mermaid
flowchart TD
  CDN[Red Hat CDN] --> SAT[Satellite Server]
  SAT --> C1[Capsule 1 - Branch 1]
  SAT --> C2[Capsule 2 - Branch 2]
  C1 --> DEV[DEV RHEL hosts]
  C2 --> QA[QA and PROD RHEL hosts]
  SAT --> CV[Repositories and Content Views]
  CV --> LE[Library to DEV to QA to PROD]
  ANS[Ansible control node] --> PRE[Read-only pre-checks]
  ANS --> POST[Post-change validation]
  PRE --> EVID[Evidence and report]
  POST --> EVID
~~~

### Component responsibilities

- **Satellite Server:** central authority for organizations, locations, subscriptions, repository synchronization, Content Views, lifecycle environments, host registration, errata, and remote execution.
- **Capsule:** provides configured Satellite services closer to remote hosts and distributes assigned content. It does not independently approve patch content.
- **RHEL host:** consumes approved content and installs packages during an approved maintenance window.
- **Ansible:** gathers evidence and validates host state. It does not replace Satellite, DNF, or Leapp.

### Why use Capsules?

For geographically distributed systems, Capsules can reduce repeated WAN downloads and provide local services. Assign only the required lifecycle environments/content to each Capsule. The correct design depends on site connectivity, host count, content volume, enabled services, and supported topology.

## 3. Prerequisites and planning

### 3.1 Infrastructure checklist

Before installation, confirm:
- Supported RHEL operating system and exact Satellite 6.19 maintenance release combination.
- FQDN for Satellite and each Capsule.
- Forward and reverse DNS for every infrastructure component.
- Required firewall paths from the official port matrix; do not open all ports.
- Time synchronization using Chrony/NTP.
- Storage sized for repository content, Pulp, database, logs, and retention.
- Supported CPU, memory, swap, and storage sizing for the workload.
- Red Hat subscription and Satellite manifest/entitlement access.
- Root or approved sudo access.
- Backup, recovery, monitoring, and administrative access plans.

Satellite and Capsule are resource-intensive. Do not use a small 8 GB workstation as a substitute for a supported topology. Use an approved lab or remote environment.

### 3.2 Example sizing note

The project notes use Satellite 6.19 planning guidance and describe a Capsule baseline of 4 CPU cores, 12 GB RAM, and 4 GB swap. Treat this only as an initial planning reference, not a universal sizing recommendation. Confirm current sizing for the exact Satellite release, enabled features, host count, and content workload in Red Hat's official planning guide.

### 3.3 Security and change controls

- Use placeholders in public documentation.
- Never commit manifest files, activation keys, private keys, certificates, passwords, or tokens.
- Use least-privilege access and an approved secret manager.
- Keep SELinux and the host firewall enabled and configured per the supported guide.
- Do not run installation, registration, patching, or upgrade commands against production without approval.
- Retain Capsule certificate archives securely for supported maintenance/recovery needs.

## 4. Phase 1 — Prepare the Satellite Server operating system

Perform these steps on a newly provisioned, supported RHEL server.

### Step 1: Set and verify the FQDN

~~~bash
sudo hostnamectl set-hostname satellite01.example.com
hostnamectl
hostname -f
~~~

**Why:** Satellite certificates and service communication depend on a stable FQDN. The name must agree with DNS and certificate configuration.

### Step 2: Verify forward and reverse DNS

~~~bash
getent hosts satellite01.example.com
nslookup satellite01.example.com
nslookup 192.168.10.10
~~~

Replace the example address with the actual lab address. Confirm forward and reverse records agree. getent is useful because it checks the host's configured name-service resolution path.

### Step 3: Configure time synchronization

~~~bash
sudo dnf install -y chrony
sudo systemctl enable --now chronyd
chronyc tracking
timedatectl
~~~

**Why:** Large clock differences can cause certificate validation and authentication failures between Satellite, Capsules, and clients.

### Step 4: Register the operating system

Use the registration workflow and entitlement model provided by your Red Hat administrator. A generic registration command may look like this:

~~~bash
sudo subscription-manager register
sudo subscription-manager identity
~~~

Satellite's own subscription manifest/entitlement management is distinct from simply registering a RHEL host. Do not assume subscription-manager attach --auto is appropriate for every Satellite deployment.

### Step 5: Validate storage and filesystems

~~~bash
lsblk
df -hT
sudo pvs
sudo vgs
sudo lvs
free -h
nproc
~~~

**Why:** Satellite stores repository metadata, RPM content, Content View versions, application data, and database information. Insufficient capacity can break synchronization, publication, or service operations. Use the official storage layout and sizing guide for the selected release; do not improvise partition sizes.

## 5. Phase 1 continued — Install Satellite 6.19

> **Version gate:** The following repository IDs and package names are examples for a Satellite 6.19 on RHEL 9 x86_64 workflow. Confirm the exact supported combination and repository IDs in current Red Hat documentation and your subscription account before executing. Do not use these commands for another Satellite release or OS combination without checking.

### Step 1: Enable Satellite installation repositories

Example for Satellite 6.19 on RHEL 9 x86_64:

~~~bash
sudo subscription-manager repos \
  --enable=satellite-6.19-for-rhel-9-x86_64-rpms \
  --enable=satellite-maintenance-6.19-for-rhel-9-x86_64-rpms
sudo dnf repolist
~~~

If repository IDs are unavailable, stop and verify the manifest, entitlement, OS version, and architecture. Do not enable unrelated repositories as a workaround.

### Step 2: Install the Satellite package

~~~bash
sudo dnf install -y satellite
~~~

Installing RPMs alone does not complete deployment. The installer configures integrated services and their communication.

### Step 3: Run the installer

Example initial organization and location:

~~~bash
sudo satellite-installer \
  --scenario satellite \
  --foreman-initial-organization "Example_Organization" \
  --foreman-initial-location "Head_Office"
~~~

Use organization/location names approved for the lab. The installer can take considerable time. Capture its output securely and review errors before continuing.

Satellite integrates services including Foreman, Katello, Pulp, Candlepin, PostgreSQL, Apache, and Smart Proxy components. Understanding these responsibilities helps narrow troubleshooting.

### Step 4: Verify Satellite health

~~~bash
sudo satellite-maintain service status
systemctl --failed
~~~

Then open the Satellite web UI using the configured FQDN: https://satellite01.example.com

Confirm that the login page loads, certificates are valid, and the initial organization/location are present. Do not proceed to Capsule deployment while Satellite services are unhealthy.

## 6. Phase 2 — Prepare and install two Capsules

Repeat the preparation steps independently for each Capsule.

### Step 1: Set unique hostnames

On Capsule 1:

~~~bash
sudo hostnamectl set-hostname capsule01.example.com
hostname -f
~~~

On Capsule 2:

~~~bash
sudo hostnamectl set-hostname capsule02.example.com
hostname -f
~~~

Each Capsule needs a unique FQDN and certificate identity.

### Step 2: Verify DNS and connectivity

From each Capsule:

~~~bash
getent hosts satellite01.example.com
~~~

From Satellite:

~~~bash
getent hosts capsule01.example.com
getent hosts capsule02.example.com
~~~

Confirm required routes and firewall paths using the official Satellite 6.19 port matrix. Include only required ports and source/destination paths for enabled features.

### Step 3: Register each Capsule operating system

Use the appropriate Red Hat registration and entitlement process. Example:

~~~bash
sudo subscription-manager register
sudo subscription-manager identity
~~~

### Step 4: Enable Capsule repositories and install package

Example for Satellite 6.19 on RHEL 9 x86_64; verify exact repository IDs first:

~~~bash
sudo subscription-manager repos \
  --enable=satellite-capsule-6.19-for-rhel-9-x86_64-rpms \
  --enable=satellite-maintenance-6.19-for-rhel-9-x86_64-rpms
sudo dnf repolist
sudo dnf install -y satellite-capsule
~~~

The package installation does not finish Capsule configuration. The Capsule must be trusted and configured with generated certificates and installer parameters.

### Step 5: Generate a certificate archive on Satellite

Consult the installed utility's help because required arguments depend on Satellite configuration:

~~~bash
capsule-certs-generate --help
~~~

The following illustrates the shape of the operation only. Use all required options from the exact release documentation, including Satellite URL, organization/certificate settings, and Capsule FQDN:

~~~bash
sudo capsule-certs-generate \
  --foreman-proxy-fqdn capsule01.example.com \
  --certs-tar /root/capsule01-certs.tar
~~~

Repeat independently for Capsule 2, using a different FQDN and archive. Do not reuse one Capsule's certificate archive for another.

### Step 6: Transfer the archive securely

From Satellite, using a trusted SSH path:

~~~bash
scp /root/capsule01-certs.tar root@capsule01.example.com:/root/
~~~

Transfer the second archive separately. Keep the archives restricted and backed up securely; they contain sensitive certificate material.

### Step 7: Run the Capsule installer

Use the installer command generated by capsule-certs-generate for your release. A simplified form is shown below; do not omit additional parameters returned by the utility:

~~~bash
sudo satellite-installer \
  --scenario capsule \
  --certs-tar-file /root/capsule01-certs.tar
~~~

Repeat on Capsule 2 with its own archive and generated command.

### Step 8: Verify Capsule registration and features

On Satellite:

~~~bash
hammer capsule list
hammer capsule info --name capsule01.example.com
hammer capsule info --name capsule02.example.com
~~~

In the UI, inspect **Infrastructure → Capsules** and each Capsule's overview/features. Confirm expected services are installed, enabled, and communicating. Resolve certificate, DNS, firewall, or installer errors before synchronizing content.

### Step 9: Assign lifecycle environments and synchronize content

Assign only lifecycle environments required by hosts served by each Capsule. Example design:

| Capsule | Example lifecycle environments |
|---|---|
| Capsule 1 | Library, DEV, QA |
| Capsule 2 | Library, QA, PROD |

In the UI, inspect **Infrastructure → Capsules → [Capsule] → Overview** and use the supported synchronization action. Satellite 6.19 provides synchronization modes; choose the mode appropriate to routine updates or a full refresh according to release documentation.

## 7. Phase 3 — Configure subscriptions, products, and repositories

### Step 1: Import the subscription manifest

Obtain the correct manifest from the organization's Red Hat subscription allocation. In Satellite, select the intended organization and navigate to **Content → Subscriptions → Manage Manifest** (UI labels can vary by release).

Upload the manifest and verify expected subscriptions are visible.

Example Hammer query:

~~~bash
hammer subscription list --organization "Example_Organization"
~~~

Do not upload a real manifest to GitHub or include it in screenshots.

### Step 2: Enable the required Red Hat repositories

In the Satellite UI, navigate to **Content → Red Hat Repositories** and select the supported RHEL release and architecture.

Common RHEL 9 examples:
- BaseOS RPMs — core operating system packages.
- AppStream RPMs — additional applications, runtimes, and dependencies.

Enable only repositories required by the OS, applications, and approved upgrade/patch lifecycle. Repository names and availability depend on subscription, architecture, and Satellite release.

### Step 3: Synchronize repositories

Use **Content → Sync Status** to synchronize selected products/repositories.

Find repositories using Hammer:

~~~bash
hammer repository list --organization "Example_Organization"
~~~

After identifying the actual repository ID:

~~~bash
hammer repository synchronize \
  --id <REPOSITORY_ID> \
  --organization "Example_Organization"
hammer task list
~~~

Replace the placeholder with the ID returned by Satellite. Monitor the task until it completes. If synchronization fails, investigate CDN connectivity, manifest/entitlements, repository configuration, disk capacity, and task logs.

### Step 4: Create custom products only when needed

For internally approved RPMs such as monitoring agents or organization utilities, create a Product and repository using the UI or supported Hammer workflow for your release. Record upstream source, signing/trust model, ownership, and update process. Do not add untrusted RPMs to production content.

## 8. Phase 3 continued — Content Views and lifecycle environments

### Step 1: Create a Content View

In the UI, navigate to **Content → Lifecycle → Content Views** and create a standard Content View.

Example:
- Name: CV-RHEL9
- Label: CV-RHEL9
- Description: Standard RHEL 9 content
- Repositories: required RHEL 9 BaseOS, AppStream, and approved custom repositories.

A Content View is a versioned, controlled set of content. It defines what package content is available to hosts.

### Step 2: Configure filters carefully (optional)

Filters can include or exclude content by package, version, or errata, depending on the filter type supported by the release. Test dependencies carefully: excluding a package may make other packages unavailable. Avoid broad filters unless the impact is understood.

### Step 3: Publish a Content View version

After reviewing repository selection and filters:
1. Select **Publish New Version**.
2. Enter a meaningful description, such as Monthly security maintenance YYYY-MM.
3. Review the content and publish.
4. Record the published version.

A new version creates a controlled content release. It does not install packages on hosts.

### Step 4: Create lifecycle environments

Create environments in the intended promotion path, for example:

**Library → DEV → QA → PROD**

Library is the initial content environment. Create DEV, QA, and PROD in order under the correct organization.

Key distinction:
- **Content View:** what content is available?
- **Lifecycle Environment:** at what deployment stage is that content available?

### Step 5: Create Activation Keys

Create separate Activation Keys for each OS/environment combination. Example:

| Activation Key | Content View | Lifecycle environment |
|---|---|---|
| AK-RHEL9-DEV | CV-RHEL9 | DEV |
| AK-RHEL9-QA | CV-RHEL9 | QA |
| AK-RHEL9-PROD | CV-RHEL9 | PROD |

Activation Keys standardize initial registration settings. Changing an Activation Key later does not automatically reconfigure every already-registered host. Review host content assignment explicitly.

## 9. Phase 4 — Register RHEL clients

### Step 1: Install the Satellite/Capsule CA consumer package

Use the exact URL generated or documented for your Satellite/Capsule configuration. Example only:

~~~bash
sudo dnf install \
  https://capsule01.example.com/pub/katello-ca-consumer-latest.noarch.rpm
~~~

The CA consumer package establishes trust for Satellite infrastructure. Use the correct assigned Capsule or Satellite endpoint and verify TLS trust.

### Step 2: Register with the correct Activation Key

Example for a DEV host:

~~~bash
sudo subscription-manager register \
  --org="Example_Organization" \
  --activationkey="AK-RHEL9-DEV"
~~~

Use the exact organization and key created in Satellite. Do not put real activation keys in scripts, command logs, screenshots, or Git.

### Step 3: Verify host registration and content

~~~bash
sudo subscription-manager identity
sudo subscription-manager status
sudo dnf repolist
sudo dnf repolist -v
sudo subscription-manager config --list
~~~

In Satellite, navigate to **Hosts → All Hosts** and confirm the host appears with intended organization, lifecycle environment, Content View, and content source.

Inspect repository URLs from dnf repolist -v and verify they point to the expected Satellite/Capsule content source. Do not assume a host is using its regional Capsule until the URL and host configuration confirm it.

## 10. Phase 5 — Monthly patch lifecycle

The controlled patch lifecycle is:
1. Synchronize required repositories.
2. Review available errata and affected hosts.
3. Publish a new Content View version.
4. Promote that same version to DEV.
5. Patch DEV and validate.
6. Promote the same version to QA.
7. Patch QA and obtain approval.
8. Promote the same version to PROD.
9. Patch production in approved batches.
10. Reboot if required, validate, and report compliance.

### Step 1: Synchronize repositories

Use the sync process from Phase 3. Verify synchronization tasks completed successfully before publishing new content.

### Step 2: Review errata

In the Satellite UI, navigate to the errata view (menu path may vary by release) and review advisory ID, type, severity, issue date, packages, and applicable hosts.

Common advisory prefixes:
- RHSA — security advisory.
- RHBA — bug fix advisory.
- RHEA — enhancement advisory.

Example only, not a real advisory:

| Field | Illustrative value |
|---|---|
| Advisory | RHSA-YYYY-NNNN |
| Severity | Important |
| Package | openssl |
| Applicable hosts | 25 |

Use Satellite applicability data and current Red Hat advisory details to decide what is required. Do not treat illustrative advisory IDs or host counts as actual evidence.

### Step 3: Publish a new Content View version

For example, publish CV-RHEL9 with a description such as Monthly security patch release YYYY-MM. Review included repositories and errata before publishing.

### Step 4: Promote the same version to DEV

Promote the newly published version to DEV. Use the same Content View version as it moves through DEV, QA, and PROD so each environment validates the same release.

### Step 5: Patch DEV hosts

On a DEV host, inspect updates first:

~~~bash
sudo dnf check-update
sudo dnf updateinfo list --security
sudo dnf updateinfo list --available --security
~~~

After approval, install updates selected by the change plan. Examples:

~~~bash
sudo dnf update -y
~~~

For security-only updates, if that is the approved scope:

~~~bash
sudo dnf update --security -y
~~~

Do not run both commands indiscriminately; select the exact patch scope approved for the change. Satellite Remote Execution or errata-based host update workflows can be used for centrally controlled execution, with appropriate permissions and job templates.

After patching:

~~~bash
sudo dnf history
sudo systemctl --failed
df -h
uptime
~~~

Check application-specific services and business transactions with their owners. httpd and sshd are examples only, not universal application checks.

### Step 6: Promote the same Content View version to QA

Only after DEV validation passes, promote the exact same version to QA. QA validates application integration, databases, middleware, batch jobs, backup, monitoring, and security controls. Obtain documented QA approval.

### Step 7: Promote to PROD after approval

Promote the same tested version to PROD only after QA and change approvals. Content promotion makes packages available; it does not automatically install them.

### Step 8: Schedule and execute production patching

Before the maintenance window:
- Obtain change approval and notify stakeholders.
- Confirm backup/recovery and application-owner availability.
- Check disk space and package dependencies.
- Identify target hosts and batch order.
- Confirm cluster/application redundancy and health.
- Confirm reboot requirements and console access.
- Confirm the recovery procedure.

Use Satellite Remote Execution or approved host update workflows. Prefer errata-based jobs when the change is tied to specific approved advisories. A generic DNF update is broader and must match the approved change scope.

Patch in controlled batches rather than all critical servers simultaneously. Validate each batch before moving to the next. Batch sizes must reflect application redundancy and service capacity, not a generic fixed number.

### Step 9: Reboot and validate

Check whether a reboot is recommended (where the utility is available):

~~~bash
sudo needs-restarting -r
~~~

After an approved reboot:

~~~bash
uptime
uname -r
systemctl --failed
journalctl -p err -b
~~~

Confirm the running kernel is the intended kernel and review failed services and boot errors. Validate application health, monitoring, backup/security agents, storage mounts, network connectivity, and business transactions.

### Step 10: Validate patch compliance

On a host:

~~~bash
sudo dnf updateinfo list --installed
rpm -qa --last | head -30
sudo dnf history
~~~

In Satellite, review applicable/installed errata, failed remote execution jobs, hosts with outstanding updates, registration status, and content assignments. Capture sanitized evidence for the change record.

Any severity-to-SLA table must be treated as an organization-defined policy. There is no universal patch SLA implied by this project.

## 11. Phase 6 — Recovery and rollback planning

A Content View version controls available content; it does not automatically reverse packages already installed on a host. Satellite rollback of content availability is not the same as restoring an operating system or application.

### Step 1: Identify the DNF transaction

~~~bash
sudo dnf history
sudo dnf history info <TRANSACTION_ID>
~~~

Review exactly which packages were installed, upgraded, downgraded, or removed.

### Step 2: Select recovery with the service owner

Possible recovery mechanisms include:
- DNF downgrade when compatible older packages are available and dependencies permit.
- DNF history undo only after carefully reviewing the transaction and dependency implications.
- Restore from a tested VM snapshot or system backup using the approved recovery procedure.
- Application-level rollback for application-specific changes.

Example syntax only:

~~~bash
sudo dnf downgrade <PACKAGE_NAME>
~~~

Do not blindly run dnf history undo. It may be unsafe or impossible if older packages are unavailable or dependencies have changed. For critical workloads, a tested backup/recovery process is required before patching.

## 12. Example monthly maintenance cycle

Illustrative 100-host scenario:
- DEV: 10 hosts.
- QA: 20 hosts.
- PROD: 70 hosts.

| Stage | Activity | Gate |
|---|---|---|
| Day 1 | Synchronize required repositories | Sync tasks successful |
| Day 2 | Review errata and publish Content View version 2 | Content review |
| Day 3 | Patch DEV and validate | DEV owner approval |
| Days 4–5 | Promote same version to QA, patch and test | QA approval |
| Day 6 | Change review and production readiness | Change approval |
| Day 7 | Promote to PROD and patch in controlled batches | Per-batch validation |
| Day 8 | Compliance and closeout report | Evidence reviewed |

All host counts and day labels are examples, not actual results. Batch sizes must be based on service redundancy, business impact, and the approved change.

## 13. Troubleshooting reference

| Symptom | First checks |
|---|---|
| Satellite UI unavailable | satellite-maintain service status, DNS, firewall, certificates |
| Capsule not listed/healthy | hammer capsule list, hammer capsule info, certificate trust, ports |
| Host registration fails | subscription-manager identity, DNS, CA package, Activation Key, organization |
| Repository unavailable | dnf repolist -v, manifest, repository enablement, Content View, lifecycle assignment |
| Sync fails | hammer task list, CDN access, manifest, storage, repository/task logs |
| Updates not visible | Sync completion, Content View publication, lifecycle promotion, host assignment |
| Remote Execution fails | SSH/proxy configuration, credentials, job template, host reachability |
| Kernel update not active | uname -r, reboot status, maintenance-window completion |
| Service fails after patching | systemctl status <service>, journalctl -u <service>, application-owner recovery plan |

Useful commands:

On Satellite:

~~~bash
sudo satellite-maintain service status
hammer host list
hammer capsule list
hammer task list
hammer repository list
hammer content-view list
~~~

On a Capsule:

~~~bash
systemctl --failed
df -h
journalctl -p err -b
~~~

On a RHEL client:

~~~bash
sudo subscription-manager identity
sudo dnf repolist
sudo dnf check-update
sudo dnf history
systemctl --failed
~~~

Avoid indiscriminate service restarts and do not disable security controls to bypass a failure.

## 14. Operations best practices

| Area | Practice |
|---|---|
| DNS | Maintain forward and reverse records |
| Certificates | Protect CA material and retain Capsule certificate archives securely |
| Storage | Monitor Pulp, database, and filesystem capacity |
| Capsules | Assign only required content/lifecycle environments |
| Repositories | Enable only approved sources |
| Content Views | Publish versioned, reviewable releases |
| Lifecycle | Promote the same tested version DEV → QA → PROD |
| Activation Keys | Separate by OS/environment and protect key values |
| Patching | Use approved windows, host groups, and controlled batches |
| Backups | Test Satellite recovery and managed-host recovery separately |
| Security | Restrict admin access and keep secrets out of Git |
| Monitoring | Track sync tasks, Capsule health, host status, and failed jobs |

**Satellite backup and RHEL backup are different:** Satellite backup protects the management platform and its data according to the backup design. RHEL host/application backups protect managed workloads. Both recovery plans are needed.

## 15. Implementation checklist

### Infrastructure preparation
- [ ] Confirm supported Satellite/RHEL release matrix and sizing.
- [ ] Prepare Satellite host and storage.
- [ ] Configure FQDN, forward/reverse DNS, and time.
- [ ] Validate firewall paths and subscriptions.
- [ ] Confirm backup and administrative access.

### Satellite installation
- [ ] Enable supported Satellite repositories.
- [ ] Install Satellite package.
- [ ] Run Satellite installer.
- [ ] Verify services and web UI.

### Capsule deployment
- [ ] Prepare Capsule 1 and Capsule 2.
- [ ] Configure DNS, network, and subscriptions.
- [ ] Install Capsule packages.
- [ ] Generate separate certificate archives.
- [ ] Run each Capsule installer.
- [ ] Verify Capsule features and connectivity.
- [ ] Assign lifecycle environments and synchronize content.

### Content management
- [ ] Import subscription manifest.
- [ ] Enable required BaseOS/AppStream repositories.
- [ ] Synchronize repositories.
- [ ] Create approved custom products if needed.
- [ ] Create Content Views and optional filters.
- [ ] Publish Content View versions.
- [ ] Create DEV, QA, and PROD lifecycle environments.
- [ ] Create Activation Keys for each environment.

### Host management
- [ ] Install correct CA consumer package on clients.
- [ ] Register DEV, QA, and PROD hosts.
- [ ] Verify host organization/content assignments.
- [ ] Verify expected Capsule content URLs.

### Patch lifecycle
- [ ] Synchronize monthly content.
- [ ] Review errata and applicability.
- [ ] Publish a new Content View version.
- [ ] Promote to DEV, patch, and validate.
- [ ] Promote the same version to QA, patch, and validate.
- [ ] Obtain production change approval.
- [ ] Promote to PROD and patch in batches.
- [ ] Reboot where required and validate.
- [ ] Review compliance and retain sanitized evidence.

### Operations and recovery
- [ ] Configure and test Satellite backups.
- [ ] Confirm managed-host/application backups.
- [ ] Monitor disk capacity and sync tasks.
- [ ] Review failed remote execution jobs.
- [ ] Document recovery and cleanup.

## 16. Optional separate workstream — RHEL major-version upgrade readiness

The repository also contains Ansible pre-upgrade and post-upgrade checks for a separate RHEL major-version upgrade scenario. This is not part of routine monthly patching.

Before any major upgrade:
1. Confirm the exact source/target release and architecture are supported.
2. Confirm Satellite exposes the required supported content.
3. Complete Leapp assessment and resolve every inhibitor.
4. Verify application compatibility, backups, recovery, console access, and change approval.
5. Execute only the official supported Red Hat procedure for that exact path.
6. Run the repository's post-upgrade validation and application acceptance checks.

Do not assume RHEL 8.8 can upgrade directly to RHEL 9.8. Confirm the supported path in current Red Hat documentation. The Ansible playbooks in this repository do not execute Leapp.

## 17. Portfolio evidence and project status

The architecture, commands, checklists, and sample reports in this repository are implementation guidance. They are not proof of a deployed Satellite or patched server.

When a lab is actually performed, add sanitized evidence:
- Exact Satellite and Capsule versions.
- Supported RHEL versions and architecture.
- Satellite service status and Capsule feature verification.
- Repository synchronization and Content View publication/promotion results.
- Host registration and content-source verification.
- Ansible syntax and execution results.
- Patch transaction, reboot, application validation, and compliance results.
- Limitations, failures encountered, and remediation.

Do not invent successful outputs. Remove hostnames, addresses, subscription IDs, activation keys, certificate details, and organization information before publishing evidence.

## 18. Official documentation to consult

Use official Red Hat documentation for the exact installed release:
- Satellite 6.19 installation planning and installation.
- Satellite 6.19 Capsule installation and certificate generation.
- Satellite content management, repositories, and synchronization.
- Content Views, filters, and lifecycle environment management.
- Activation Keys and host registration.
- Errata management, host updates, and Remote Execution.
- Satellite backup and recovery.
- Leapp upgrade planning for the exact RHEL source and target releases.

Documentation menu names, commands, supported platforms, and options can change between maintenance releases. Treat this guide as a project runbook, not a replacement for version-matched Red Hat documentation.
