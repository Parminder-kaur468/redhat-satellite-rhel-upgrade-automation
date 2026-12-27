# Nutanix Foundation and Phoenix ISO — administrator implementation runbook

**Purpose:** Build, export, verify, and retain Phoenix recovery media for the target Nutanix ESXi and AHV environments.

**Execution status:** Procedure only. Administrators must record actual versions, command output, checksums, transfer results, and test evidence. No live deployment or ISO generation is asserted by this document.

---

## 1. Scope and operating rules

This runbook covers:

1. Cluster and host inventory.
2. Compatibility and installer selection.
3. Foundation build environment selection:
   - Method A: an existing CVM, only when supported and approved.
   - Method B: a temporary Foundation appliance.
4. AOS and hypervisor installer staging.
5. Phoenix ISO generation using the installed release's supported syntax.
6. Export, SHA-256 verification, external retention, retrieval, and testing.

It does not perform node installation, CVM repair, cluster rebuild, VM restore, or workload recovery.

**Change control:** Obtain approvals before accessing production systems, transferring vendor software, deploying a VM, or using a production CVM for generation. Use an approved administrative access route and least-privilege account. Do not place credentials in shell history, scripts, Git, or the manifest.

**Version caution:** Nutanix Foundation command syntax and supported input combinations vary by release. The command examples below are discovery patterns and examples from the supplied source material. The exact installed generator's help and current vendor procedure take precedence.

## 2. Prerequisites and information to collect

Before downloading anything, collect and record:

- Cluster name and cluster identifier.
- AOS version and exact build.
- Hypervisor type and exact build (ESXi or AHV).
- Server vendor, model, and hardware generation.
- NIC and storage controller models / driver requirements.
- BIOS or UEFI mode and Secure Boot state.
- OEM-customized hypervisor installer requirements.
- Intended use: replacement-node recovery, fresh node installation, or support-directed repair.
- Approved Foundation version and deployment method.
- Working-space capacity for source installers, extraction, intermediate files, and final ISO.
- Approved external repository and independent retrieval route.
- Compatible spare/lab hardware and management-controller access for testing.

### 2.1 Prism inventory procedure

1. Sign in to Prism Central using approved access.
2. Navigate to **Infrastructure → Hardware → Clusters** (UI labels can vary by Prism release).
3. Record each target cluster name and AOS version.
4. Navigate to **Infrastructure → Hardware → Hosts**.
5. Select hosts representing each distinct hardware/software combination.
6. Record the associated cluster, CVM IP where displayed, hypervisor version/build, and hardware model.
7. Launch Prism Element for the cluster if more detail is required; inspect **Hardware → Table → Host** (menu labels can vary).
8. Confirm boot mode, Secure Boot, adapters, and OEM installer needs from approved hardware records or the server management console.
9. Repeat for every distinct combination.

Do not assume that all nodes in a datacentre use identical hardware or require the same ISO.

### 2.2 Compatibility gate

Use the Nutanix Compatibility and Interoperability Matrix and the release-specific Foundation/Phoenix documentation. Confirm all of the following:

- AOS release and installer package type.
- Hypervisor release/build and installer format.
- Hardware platform and required drivers.
- Foundation/Phoenix release supports the requested target combination.
- OEM-customized installer requirement, especially for ESXi.
- Intended Phoenix workflow is supported for the target task.

If any item is unknown, stop and resolve it with the platform owner or Nutanix Support before generation.

## 3. Prepare a controlled working directory

Use a supported build host and a filesystem approved for temporary installer content. Example paths:

```bash
mkdir -p /home/nutanix/recovery-build/{original-downloads,nos,isos/esx,isos/kvm,tmp,output,checksums}
chmod 700 /home/nutanix/recovery-build
df -h /home/nutanix/recovery-build
```

These paths are examples. Do not relocate or resize Foundation appliance virtual disks or use production data directories unless the release documentation explicitly permits it.

Check space on all relevant filesystems:

```bash
df -h
df -h /home/nutanix
du -sh /home/nutanix/foundation 2>/dev/null
```

Estimate the space required for all input files, extracted content, intermediate build data, and final ISO. Leave operational headroom based on current vendor requirements. Do not use an old free-space figure as a sizing standard.

## 4. Method A — assess an existing CVM

Use this method only if approved for the exact environment. Do not install packages or stop cluster services to force it.

### Step A1 — connect

From an approved administrative workstation:

```bash
ssh <approved-admin-user>@<CVM-IP>
```

Confirm the host:

```bash
hostname
date -Is
```

Confirm the intended cluster using the platform-approved read-only command for the installed AOS release. If permitted and available:

```bash
ncli cluster info
```

### Step A2 — check Foundation tooling

```bash
command -v foundation || true
ls -l /home/nutanix/foundation/bin/ 2>/dev/null
ls -l /home/nutanix/foundation/bin/generate_iso 2>/dev/null
ps -ef | grep -i '[f]oundation'
rpm -qa 2>/dev/null | grep -i foundation
```

No result does not prove the software is absent; it may be installed in another supported location or managed as an appliance component. Confirm using the release-specific inventory procedure.

### Step A3 — record version and help

If the documented version file exists:

```bash
cat /home/nutanix/foundation/foundation_version
```

Inspect the generator:

```bash
cd /home/nutanix/foundation/bin
./generate_iso --help
./generate_iso phoenix --help
```

Only run the help form that the installed utility supports. Capture output in the change record. Do not assume Foundation 3.7+ syntax or infer support from the version string alone.

### Step A4 — confirm capacity and health

```bash
df -h
df -h /home/nutanix
```

Check the approved cluster health dashboard and maintenance/change calendar. Schedule generation for an approved period and monitor resource usage. Do not use `allssh` or other cluster-wide commands unless explicitly approved and needed.

### Step A5 — decide

Proceed only when the platform owner confirms:
- Existing-CVM generation is supported for this release.
- The installed tool supports the exact AOS/hypervisor combination.
- There is sufficient approved capacity.
- The operation will not adversely affect production services.

Otherwise use Method B.

## 5. Method B — deploy a temporary Foundation appliance

Use this route if the CVM tooling is missing, incompatible, resource-constrained, or not approved for ISO generation.

### Step B1 — download and preserve Foundation

1. Sign in to the Nutanix Support Portal.
2. Open software downloads and locate Foundation.
3. Select the appliance package supported for the target environment and chosen deployment hypervisor.
4. Download the package and any vendor-provided checksum/signature information.
5. Preserve the original, unmodified download in the approved software repository.
6. Record filename, release, download date, and checksum.

On a Linux workstation, an example directory layout is:

```bash
mkdir -p ~/Nutanix-Recovery/{Original-Downloads,Installers/AOS,Installers/Hypervisor,Phoenix-ISO,Checksums}
sha256sum ~/Nutanix-Recovery/Original-Downloads/<Foundation-package>
```

Do not overwrite the original package with an extracted or modified copy.

### Step B2 — deploy using the supported hypervisor procedure

For VMware vSphere, the supplied source describes this UI workflow:

1. Sign in to vCenter.
2. Select the approved target ESXi host or cluster.
3. Choose **Deploy OVF Template**.
4. Browse to the Foundation OVF/OVA package.
5. Set a clear VM name, for example `Nutanix-Foundation-Recovery-Build`.
6. Select the approved datastore and management network.
7. Review the deployment summary.
8. Complete deployment, but do not power on until resource and network settings have been reviewed.

For AHV or another supported platform, use the matching Foundation deployment instructions. Do not apply VMware OVF steps to a different hypervisor.

### Step B3 — allocate resources

Use the CPU, memory, and disk requirements published for the exact Foundation release. Preserve the supplied virtual disk layout and firmware settings unless vendor documentation explicitly allows changes.

Record:
- vCPU and RAM assigned.
- Virtual disk layout and datastore.
- Network adapter and VLAN.
- Firmware mode.
- Foundation package version.

Do not invent a generic CPU/RAM/disk size; requirements vary by release and workload.

### Step B4 — configure management networking

Before powering on, reserve and document:
- IP address and subnet mask.
- Default gateway.
- DNS server(s).
- VLAN, if applicable.
- NTP server.
- Routes/firewall access needed to reach the administration workstation, target management interfaces, DNS/NTP, and approved installer transfer location.

Confirm the IP is not already in use using the organization's IPAM and network process.

### Step B5 — power on and verify

1. Power on the appliance.
2. Open its console.
3. Wait for boot to complete.
4. Log in using credentials documented for that Foundation release.
5. Confirm network configuration:

```bash
ip addr
ip route
```

6. Test required connectivity:

```bash
ping -c 4 <gateway-ip>
ping -c 4 <dns-server-ip>
nslookup portal.nutanix.com
```

If a utility is unavailable, use the approved network troubleshooting method. Do not assume default credentials from an older appliance release.

## 6. Verify Foundation and Phoenix generator

On the selected build environment, identify the installed version and supported commands.

Possible version file:

```bash
cat /home/nutanix/foundation/foundation_version
```

Inspect binaries:

```bash
cd /home/nutanix/foundation/bin
ls -lah
ls -l generate_iso
```

Inspect help:

```bash
./generate_iso --help
./generate_iso phoenix --help
```

The second command applies only to releases that expose this subcommand. If it is not recognized, stop and follow the installed release's documentation; do not guess a replacement command.

**Do not use `sudo pkill -9 foundation` as a routine preparation step.** The supplied material contains this legacy instruction for an older generator procedure, but force-killing services can interrupt work and is not a safe universal prerequisite. Only stop a service if the exact current vendor procedure for the installed release explicitly requires it, and obtain approval first.

## 7. Download and stage AOS and hypervisor installers

### Step 7.1 — obtain AOS

1. Sign in to the Nutanix Support Portal.
2. Open Downloads → AOS.
3. Select the exact AOS release confirmed in the cluster inventory.
4. Confirm compatibility and the intended use.
5. Download the installer package and vendor checksum/signature metadata if provided.
6. Preserve the original package.

The filename may resemble:

```text
nutanix_installer_package-<release>.tar.gz
```

This is a naming pattern only. Use the actual downloaded filename.

### Step 7.2 — obtain the hypervisor installer

| Target | Required input |
|---|---|
| AHV | The supported AHV bundle/input for the selected AOS and Foundation release |
| ESXi | Supported ESXi ISO; use OEM-customized media if required |
| Hyper-V | Only if explicitly in project scope and supported by the target Foundation/Phoenix workflow |

Do not assume that an AOS package always contains the correct AHV payload. Verify the required AHV input with the exact release documentation.

### Step 7.3 — create staging folders

On the Foundation build host, if these paths are approved:

```bash
mkdir -p /home/nutanix/foundation/nos
mkdir -p /home/nutanix/foundation/isos/hypervisor/esx
mkdir -p /home/nutanix/foundation/isos/hypervisor/kvm
mkdir -p /home/nutanix/foundation/tmp
mkdir -p /home/nutanix/foundation/output
```

### Step 7.4 — transfer installers

From the workstation, transfer the AOS package using SCP:

```bash
scp <AOS-package-file> <approved-user>@<FOUNDATION-IP>:/home/nutanix/foundation/nos/
```

Transfer the ESXi ISO if needed:

```bash
scp <ESXi-ISO-file> <approved-user>@<FOUNDATION-IP>:/home/nutanix/foundation/isos/hypervisor/esx/
```

Transfer the AHV bundle if the release requires a separate input:

```bash
scp <AHV-bundle-file> <approved-user>@<FOUNDATION-IP>:/home/nutanix/foundation/isos/hypervisor/kvm/
```

Use an approved SFTP client such as WinSCP if SCP is not available.

### Step 7.5 — verify transfer and checksums

On the build host:

```bash
ls -lh /home/nutanix/foundation/nos/
ls -lh /home/nutanix/foundation/isos/hypervisor/esx/
ls -lh /home/nutanix/foundation/isos/hypervisor/kvm/
sha256sum /home/nutanix/foundation/nos/<AOS-package-file>
sha256sum /home/nutanix/foundation/isos/hypervisor/esx/<ESXi-ISO-file>
```

Compare the SHA-256 values with the original workstation files and vendor-provided values where available. Do not proceed if the transfer is incomplete or a vendor integrity check fails.

## 8. Generate the Phoenix ISO

Generate one media set at a time. Confirm the exact command syntax against the installed generator's help and current vendor procedure before execution.

### 8.1 Newer command pattern (only if supported by installed release)

AOS-only example:

```bash
cd /home/nutanix/foundation/bin
./generate_iso phoenix \
  --aos-package=/home/nutanix/foundation/nos/<AOS-package-file>
```

ESXi example, only if the installed help explicitly documents `--esx`:

```bash
./generate_iso phoenix \
  --aos-package=/home/nutanix/foundation/nos/<AOS-package-file> \
  --esx=/home/nutanix/foundation/isos/hypervisor/esx/<ESXi-ISO-file>
```

AHV example, only if the installed help explicitly documents the AHV option and input format:

```bash
./generate_iso phoenix \
  --aos-package=/home/nutanix/foundation/nos/<AOS-package-file> \
  --kvm=<full-path-to-supported-AHV-input>
```

The option name and input type may vary. Do not run a guessed `--kvm` command.

### 8.2 Legacy command pattern

The supplied source references this legacy form for older Foundation 3.6-and-earlier releases:

```bash
./foundation --generate_phoenix \
  --nos_package=/home/nutanix/foundation/nos/<AOS-package-file>
```

Treat this strictly as a historical example. Use it only if the exact installed release's documentation and help identify it as the supported syntax. Do not run the newer and legacy commands sequentially.

### 8.3 Hypervisor-specific legacy example

The supplied material also references a separate legacy utility pattern:

```bash
./generate_iso_phoenix \
  --aos-package <AOS-package-path> \
  --esx <ESXi-ISO-path>
```

This is not interchangeable with the newer subcommand form. Confirm the actual executable and argument names on the installed release before use.

### 8.4 Monitor completion

Wait for the command to finish and capture its complete output in the change record. Do not interrupt the process unless the vendor procedure or support directs it.

Inspect candidate output directories:

```bash
find /home/nutanix/foundation -type f -name '*.iso' -printf '%TY-%Tm-%Td %TH:%TM %s %p\n' 2>/dev/null
ls -lh /home/nutanix/foundation/tmp/
ls -lh /home/nutanix/foundation/output/
```

The exact output path and filename are release-dependent. Confirm that the generated ISO corresponds to the intended AOS, hypervisor, and hardware coverage.

## 9. Validate the generated ISO locally

Set the actual generated ISO path:

```bash
ISO='/path/to/generated-phoenix.iso'
test -s "$ISO" && echo "ISO exists and is non-empty" || echo "ERROR: ISO missing or empty"
file "$ISO"
ls -lh "$ISO"
sha256sum "$ISO"
```

Record the exact filename, byte size, modification time, SHA-256, generator version, source installer names, command used, and operator.

If the vendor provides a checksum for the generated artifact, compare it. A locally generated checksum is a transfer-integrity reference; it is not proof that the ISO is bootable.

## 10. Export the ISO to the workstation

From the workstation, create a destination folder and retrieve the file:

Linux/macOS:

```bash
mkdir -p ~/Nutanix-Recovery/Phoenix-ISO
scp <approved-user>@<FOUNDATION-IP>:/path/to/generated-phoenix.iso ~/Nutanix-Recovery/Phoenix-ISO/
```

Windows PowerShell (if OpenSSH SCP is installed):

```powershell
New-Item -ItemType Directory -Force -Path 'D:\Nutanix\Phoenix-ISO'
scp <approved-user>@<FOUNDATION-IP>:/path/to/generated-phoenix.iso 'D:\Nutanix\Phoenix-ISO\'
```

Alternatively, use WinSCP over SFTP:
1. Connect to the Foundation management IP using an approved account.
2. Browse to the actual ISO output directory.
3. Download the ISO to the approved workstation folder.
4. Confirm the transfer completed.

Calculate the destination checksum:

Linux/macOS:

```bash
sha256sum ~/Nutanix-Recovery/Phoenix-ISO/<generated-phoenix.iso>
```

Windows PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 -Path 'D:\Nutanix\Phoenix-ISO\<generated-phoenix.iso>'
```

The source and destination SHA-256 values must match exactly. If they do not, discard the incomplete destination copy, transfer again, and repeat the check.

The supplied source also mentions MD5. Prefer SHA-256 for the project manifest and integrity comparison. Do not treat MD5 as the sole integrity control.

## 11. Store a copy outside both datacentres

Use only an organization-approved repository with access controls, retention, encryption, and disaster-time access. Azure Blob was suggested in the project material as one possible option, not as a confirmed storage decision.

Before upload, confirm:
- Repository is independent of both protected datacentres.
- Recovery team can authenticate if production identity services are unavailable.
- Access is least-privilege and audited.
- Retention and immutability settings meet policy.
- A second protected copy is considered where policy requires it.

Example generic Azure Blob workflow (only if Azure Blob is approved and Azure CLI is installed/configured):

```bash
az login
az account show
az storage blob upload \
  --account-name <storage-account> \
  --container-name <recovery-container> \
  --name 'Phoenix/<generated-phoenix.iso>' \
  --file '<local-path-to-generated-phoenix.iso>' \
  --auth-mode login
```

Use the organization's approved identity/authentication method. Do not put account keys, SAS tokens, or passwords in this repository or command history. Confirm the target subscription, storage account, container, and upload authorization before running.

After upload, retrieve a copy to a separate location using the approved process and calculate SHA-256 again. The retrieved value must match the original build-host value.

## 12. Testing and acceptance levels

| Level | Evidence | What it proves |
|---|---|---|
| 1 — file validation | ISO exists, non-zero size, SHA-256 recorded | File was created and can be read |
| 2 — external retrieval | Uploaded and downloaded copy has matching SHA-256 | Stored copy can be retrieved without content change |
| 3 — boot validation | ISO boots on compatible spare/lab hardware | Media can boot on the tested platform |
| 4 — recovery validation | Approved supported recovery workflow completed on representative hardware | The tested recovery scenario works on that hardware/configuration |

A checksum match does not prove bootability. A successful boot does not automatically prove a full recovery workflow. Record the exact test scope and outcome.

Do not test by installing to a production node. Use approved spare/lab hardware and the applicable Nutanix procedure. CVM repair and destructive recovery should be performed with Nutanix Support guidance where required.

## 13. Troubleshooting guide

| Symptom | Checks | Safe response |
|---|---|---|
| Generator not found | `command -v foundation`, inspect documented Foundation bin directory | Confirm appliance/tool installation and release; do not install random packages on a CVM |
| Phoenix subcommand unknown | Run installed utility's `--help` | Stop and locate the release-specific syntax |
| Insufficient space | `df -h`, `du -sh` on approved work directories | Use a supported larger build environment; do not delete unknown files or use data disks |
| Installer not recognized | Confirm exact filename, format, checksum, and documented input type | Re-download from approved source if corrupt; verify supported package type |
| Generation fails | Preserve complete output/logs, check versions and free space | Stop repeated attempts until compatibility and cause are understood |
| ISO missing | Inspect documented output location and generation output | Do not assume output path; use release documentation |
| Checksums differ | Compare source/destination file sizes and SHA-256 | Re-transfer; investigate storage/transfer errors |
| ISO does not boot | Check hardware model, boot mode, Secure Boot, drivers, and media selection | Stop and validate compatibility with vendor/platform owner |

## 14. Manifest and evidence

Use [the CSV manifest template](../templates/media-manifest.csv). Keep one row per distinct media set. Store evidence in the approved project/change repository, not in a public Git repository if it contains confidential infrastructure details.

Evidence to retain:
- Inventory extract with sensitive values redacted as required.
- Foundation package filename/version/checksum.
- Foundation deployment settings and network approval reference.
- Generator help output and Foundation version.
- AOS and hypervisor installer names and integrity records.
- Exact generation command with secrets/host-specific details removed.
- Generation logs and ISO filename/size/SHA-256.
- External upload reference and retrieval checksum.
- Boot/recovery test report, hardware tested, and approver.
- Owner and next review date.

## 15. Operational warnings

- Phoenix is a node imaging/recovery environment, not a complete backup product.
- Some Phoenix actions, including an action labelled **Install CVM**, can erase data. Confirm the exact target and approved procedure before use.
- Do not run installation or recovery actions on a node already participating in a cluster unless explicitly directed by an approved procedure.
- Do not perform CVM repair without the required vendor support and change approval.
- Preserve encryption recovery material separately under the organization's security controls.
- Respect third-party hypervisor licensing and redistribution restrictions.
- Never publish real cluster names, CVM/IPMI addresses, serial numbers, credentials, tokens, or proprietary installer files in this portfolio repository.

## 16. Completion criteria

The project is ready for handover only when the team has:
1. Confirmed the exact target hardware/software combinations.
2. Confirmed Foundation/Phoenix compatibility.
3. Generated the required media sets.
4. Verified each ISO locally using SHA-256.
5. Uploaded and retrieved the media from approved independent storage.
6. Compared the retrieved checksum with the original.
7. Recorded the test level and any gaps.
8. Completed the manifest and evidence pack.
9. Assigned an owner and next review date.

If hardware testing is unavailable, state that explicitly. Do not label the media as recovery-tested.
