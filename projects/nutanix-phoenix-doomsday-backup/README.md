# Nutanix Phoenix Doomsday Backup

A documented recovery-readiness project to prepare, verify, retain, and periodically test Nutanix Phoenix recovery media for validated ESXi and AHV environments.

> **Status:** This repository contains the project plan, administrator runbook, command examples, checklists, and templates. It does not claim that Foundation was deployed, Phoenix ISOs were generated, files were uploaded to external storage, or hardware recovery tests passed. Complete the evidence fields and record actual results during execution.

## Business objective

Prepare recovery media before a datacentre outage so administrators do not need to locate installers or assemble imaging tools during an emergency. Maintain independently accessible copies outside both datacentres, with checksums, a manifest, hardware coverage details, and documented test status.

Phoenix media is one part of disaster recovery. It is not a replacement for VM/application backups, cluster configuration backups, network documentation, encryption recovery material, or a complete workload recovery plan.

## Target deliverables

- Validated Phoenix media set for each distinct supported AOS + hypervisor + hardware combination.
- Original AOS and hypervisor installation inputs.
- Original Foundation appliance package and deployment details.
- SHA-256 checksums and a completed media manifest.
- Copies in an approved repository independent of both datacentres.
- Retrieval evidence and (where possible) boot/recovery test evidence.
- Named owner and next review date.

## Project contents

| Path | Purpose |
|---|---|
| [Administrator runbook](docs/implementation-runbook.md) | End-to-end assessment, Foundation methods A/B, commands, ISO generation, export, checksums, external retention, validation |
| [Architecture and workflow](docs/architecture.md) | Project flow and media-set selection |
| [Manager overview](docs/manager-overview.md) | Business explanation, phases, risks, approvals, and meeting script |
| [Execution checklist](checklists/execution-checklist.md) | Track each preparation, build, storage, and test gate |
| [Media manifest template](templates/media-manifest.csv) | Record exact versions, hardware, checksums, storage, and test status |
| [ISO verification script](scripts/verify_phoenix_iso.sh) | Read-only ISO file checks and SHA-256 generation |

## High-level execution sequence

1. Inventory Prism Central / Prism Element clusters and hardware.
2. Confirm exact AOS, hypervisor, server model, boot mode, Secure Boot, and OEM driver requirements.
3. Validate the compatibility combination and select the intended recovery workflow.
4. Assess an existing CVM for Foundation tooling (Method A).
5. If Method A is unsuitable, deploy a supported temporary Foundation appliance (Method B).
6. Obtain approved AOS and hypervisor installers and preserve their original files.
7. Confirm Foundation version and the installed generator's actual help output.
8. Generate one Phoenix ISO per validated combination using the command syntax supported by that Foundation release.
9. Verify output, calculate SHA-256, and populate the manifest.
10. Transfer to approved external storage, retrieve a copy, and compare checksums.
11. Perform boot/recovery testing on compatible spare or lab hardware where approved.
12. Record evidence, gaps, ownership, and review date.

## Critical compatibility and safety notes

- Do not infer compatibility from a Foundation version number alone. Validate the exact AOS release, hypervisor build, hardware, and Foundation/Phoenix combination using current Nutanix documentation and the authenticated support knowledge base applicable to your entitlement.
- The command examples in the runbook are patterns, not universal syntax. Run the installed generator's help and follow the current release-specific procedure before executing generation.
- Do not stop or kill Foundation services unless the exact vendor procedure for that release requires it. The older `pkill -9 foundation` example is deliberately not part of the recommended default workflow.
- Do not use production CVM data disks or improvise dependencies to force a build.
- Phoenix operations can be destructive. Never boot or run an installation/recovery action against a production node without an approved change, correct target confirmation, backups, and the vendor-supported procedure.
- A matching checksum proves file integrity across a transfer; it does not prove bootability or successful recovery.
- Keep credentials, tokens, private keys, subscription details, and confidential infrastructure identifiers out of Git.

## Status and evidence

Use the checklist and CSV manifest to record actual execution. Use explicit statuses such as `Not started`, `In progress`, `Blocked`, `File verified`, `Retrieved and checksum matched`, `Boot tested`, and `Recovery tested`. Do not mark a test as passed without recorded evidence.

## References

- [Nutanix Support Portal](https://portal.nutanix.com/)
- [Nutanix Compatibility and Interoperability Matrix](https://portal.nutanix.com/page/compatibility-interoperability-matrix)
- [Nutanix Foundation API documentation](https://www.nutanix.dev/api_reference/apis/foundation.html)
- [Lenovo: Creating a Phoenix ISO or AHV ISO from a CVM or Foundation VM](https://support.lenovo.com/solutions/ht516981)
- [Nutanix Phoenix guide (reference copy)](https://s3.amazonaws.com/ntnx-portal/documentation/kb/Phoenix.pdf)

Some Nutanix knowledge-base articles and downloads require authenticated support-portal access. Confirm current documentation and release applicability before execution.
