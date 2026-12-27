# Architecture and workflow

## Objective

Create independently retrievable Phoenix recovery media for the supported Nutanix environments using a validated Foundation build environment. The project covers the media preparation and verification lifecycle, not a full datacentre or workload recovery implementation.

## Reference workflow

```mermaid
flowchart TD
  PC[Prism Central / Prism Element] --> INV[Cluster and host inventory]
  INV --> COMP[Compatibility validation]
  COMP --> DEC{Existing CVM suitable?}
  DEC -->|Yes| CVM[Method A: approved CVM build environment]
  DEC -->|No| FVM[Method B: temporary Foundation appliance]
  CVM --> GEN[Foundation Phoenix generator]
  FVM --> GEN
  AOS[AOS installer] --> GEN
  HYP[AHV or ESXi installer] --> GEN
  GEN --> ISO[Phoenix ISO per validated combination]
  ISO --> HASH[File and SHA-256 validation]
  HASH --> EXT[Approved external repository]
  EXT --> RET[Retrieve copy and compare checksum]
  RET --> TEST[Boot / recovery test on compatible lab hardware]
  TEST --> EVID[Manifest, evidence, owner, review date]
```

## Media-set selection

The number of ISO images is based on distinct validated software and hardware combinations, not simply the number of clusters or nodes.

The supplied project material shows these example AOS versions; they are **unconfirmed screenshot-derived values** and must be checked against the live inventory:

| Environment | Example AOS from source | Hypervisor | Planned media | Status |
|---|---|---|---|---|
| ESXi | 7.3.1.6 | VMware ESXi | Phoenix + AOS + appropriate ESXi installer | Needs confirmation |
| AHV | 7.3.1.9 | Nutanix AHV | Phoenix + AOS + appropriate AHV installer | Needs confirmation |

Do not use these example versions as download or generation inputs until the exact cluster build and supported package have been confirmed.

## Build methods

### Method A — existing CVM

Use only if the organization-approved procedure supports the CVM as the build location, the Foundation generator is present and compatible, and the CVM has adequate free capacity and health. Avoid changes to production services and avoid using data disks as scratch space.

### Method B — temporary Foundation appliance

Use when the CVM route is missing, incompatible, resource-constrained, or not approved. Download and preserve the correct Foundation appliance package, deploy it using the supported procedure for the selected hypervisor, allocate the documented resources, configure management networking, and validate the generator before use.

These are alternatives. Do not perform both by default.

## Data retained for every media set

- Target cluster and hardware model(s).
- AOS release and exact hypervisor build.
- Foundation appliance/tool version and build.
- Source installer filenames and vendor checksums/signature results.
- Phoenix ISO filename, size, SHA-256, and generation date.
- External repository path and retrieval test.
- Boot/recovery test level, date, hardware, operator, result, and evidence reference.
- Owner and next review date.

## Recovery boundary

Phoenix media supports specified node imaging and recovery operations. Keep these separate and protected through the organization's DR controls:

- VM and application data backups.
- Cluster configuration and network configuration.
- Encryption keys, recovery secrets, and identity dependencies.
- Hardware-specific firmware, driver, and boot configuration records.
- Recovery access credentials and out-of-band management procedures.
