# Nutanix Doomsday Backup — management overview

## 1. Project objective

The objective is to prepare Nutanix Phoenix recovery media for the existing ESXi and AHV environments before a major datacentre outage or node replacement event. The team will validate the correct software and hardware combinations, generate the media, store copies outside both datacentres, and document how the media was verified and tested.

The business value is preparedness: administrators should not need to locate installers or assemble imaging tools during an emergency.

## 2. What Phoenix is — and is not

Phoenix is a Nutanix-provided bootable imaging and recovery environment used for supported node installation and recovery-related operations.

It is not a complete disaster recovery backup. It does not automatically preserve virtual machines, application data, all cluster configuration, network configuration, or encryption recovery material. Those require separate backup and recovery controls.

## 3. Why separate ESXi and AHV media sets

The supplied project material identifies two example environments:

| Environment | AOS version shown in supplied screenshots | Hypervisor | Status |
|---|---|---|---|
| ESXi | 7.3.1.6 | VMware ESXi | Needs confirmation |
| AHV | 7.3.1.9 | Nutanix AHV | Needs confirmation |

These versions are not verified live inventory. Confirm exact AOS and hypervisor builds, hardware, boot mode, Secure Boot, and OEM driver requirements before selecting installers. One ISO must not be assumed to work for every cluster or server model.

## 4. How we will create the media

Two alternative build methods are documented:

**Method A — existing CVM:** Assess whether an approved CVM already has compatible Foundation tooling and sufficient capacity. Use it only if the current vendor procedure supports this approach and production impact is acceptable.

**Method B — temporary Foundation appliance:** If the CVM route is unsuitable, download and preserve the supported Foundation appliance, deploy it using the vendor procedure for the selected hypervisor, configure its resources and management network, then validate the installed generator.

We will assess Method A first. We will not install unapproved software or force changes on a production CVM.

## 5. Verification and external storage

For each generated ISO:
1. Confirm the file exists and is non-empty.
2. Record filename, size, generator version, source installer versions, and SHA-256.
3. Transfer it to an approved repository outside both datacentres.
4. Retrieve a copy and compare SHA-256 values.
5. Where possible, boot and test the media on compatible spare or lab hardware.

A matching checksum demonstrates file integrity across transfer; it does not prove the ISO boots or completes a recovery workflow.

The repository should also retain source installers, Foundation appliance package, manifest, runbook, hardware recovery instructions, and evidence. Access must remain possible during a production identity or datacentre outage.

## 6. Project phases

1. **Infrastructure assessment:** confirm cluster, AOS, hypervisor, hardware, boot settings, and compatibility.
2. **Foundation preparation:** assess existing CVM tooling or deploy a temporary appliance.
3. **Installer collection:** obtain supported AOS and hypervisor packages and preserve integrity records.
4. **Phoenix generation:** build one image at a time and record command/output.
5. **Verification and external storage:** calculate SHA-256, upload, retrieve, and compare.
6. **Testing and handover:** perform agreed hardware tests, document gaps, assign an owner, and set a review date.

## 7. Key risks and mitigations

| Risk | Mitigation |
|---|---|
| Foundation tooling missing or incompatible | Use the temporary Foundation appliance method |
| Wrong AOS or hypervisor installer | Confirm exact builds and compatibility before download |
| Hardware/driver mismatch | Validate hardware model, boot mode, Secure Boot, and OEM media |
| Insufficient build space | Check all relevant filesystems before transfer and generation |
| ISO corrupted during transfer | Compare SHA-256 at source, destination, and after retrieval |
| External storage inaccessible during disaster | Use independent storage and validate recovery access |
| ISO does not boot | Test on representative compatible hardware |
| Destructive recovery action targets a production node | Require approved change, target verification, backups, and vendor procedure |

## 8. Approvals and dependencies

The project requires:
- Administrative access to Prism Central, Prism Element, and the selected build environment.
- Nutanix Support Portal access for Foundation, AOS, hypervisor downloads, and current documentation.
- Approval to use an existing CVM or deploy a temporary Foundation VM.
- Approved external repository and disaster-time access method.
- Compatible spare/lab hardware for boot/recovery validation.
- Assigned project owner and operations handover.

## 9. Current status statement

The supplied material establishes the proposed design and procedure. It does not establish that the exact cluster builds, hardware combinations, Foundation version, generated ISOs, external storage, or physical tests have been verified. Those are execution tasks and must be recorded in the manifest and evidence pack.

## 10. Suggested meeting script

“We are preparing Nutanix Phoenix recovery media for our ESXi and AHV environments so that the recovery team has the required node imaging tools available before a major incident. We will first confirm the exact software and hardware combinations. We will assess whether existing CVM Foundation tooling is suitable; if not, we will use a supported temporary Foundation appliance.

“Once the correct AOS and hypervisor installers are staged, we will generate one media set for each validated configuration. We will record SHA-256 checksums, store copies outside both datacentres, retrieve a copy to prove transfer integrity, and arrange boot or recovery testing on compatible hardware where available.

“We will not call the solution fully recovery-tested based only on ISO creation or a checksum. We will report the exact validation level, outstanding dependencies, and ownership.”
