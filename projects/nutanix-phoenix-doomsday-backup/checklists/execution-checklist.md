# Nutanix Phoenix Doomsday Backup — execution checklist

Use this checklist during the approved change. Check an item only after recording the evidence.

## Phase 1 — inventory and compatibility

- [ ] Target cluster names and identifiers recorded in approved inventory.
- [ ] Exact AOS versions/builds confirmed.
- [ ] Exact ESXi/AHV hypervisor versions/builds confirmed.
- [ ] Hardware vendor/model and relevant NIC/storage controllers recorded.
- [ ] BIOS/UEFI mode and Secure Boot state confirmed.
- [ ] OEM/custom hypervisor installer requirement confirmed.
- [ ] Intended Phoenix use case confirmed.
- [ ] Foundation/Phoenix compatibility checked against current vendor documentation.
- [ ] Number of media sets determined from distinct validated combinations.

## Phase 2 — build environment

- [ ] Existing CVM route assessed using approved access.
- [ ] Foundation presence/version/help output recorded, or Method B selected.
- [ ] Build method approved by platform owner.
- [ ] Working filesystem capacity confirmed.
- [ ] Build window and monitoring plan approved.
- [ ] No unsupported service changes or production data-disk scratch usage planned.

## Phase 3 — Foundation appliance (if Method B)

- [ ] Supported Foundation package downloaded.
- [ ] Original package preserved unchanged.
- [ ] Vendor checksum/signature checked where available.
- [ ] Appliance deployed using the supported hypervisor-specific procedure.
- [ ] CPU, memory, disks, firmware, and network match release requirements.
- [ ] Management IP, gateway, DNS, VLAN, and NTP configured.
- [ ] Connectivity verified.
- [ ] Foundation version and generator help captured.

## Phase 4 — installer staging

- [ ] Correct AOS package downloaded.
- [ ] Correct AHV bundle or ESXi ISO downloaded as required.
- [ ] OEM installer requirement addressed.
- [ ] Source files preserved.
- [ ] Files transferred to approved build environment.
- [ ] Source and destination checksums match.
- [ ] Disk space rechecked before generation.

## Phase 5 — generation and file validation

- [ ] Exact generator syntax confirmed from installed help/current documentation.
- [ ] One media set generated at a time.
- [ ] Full command output/log captured.
- [ ] ISO filename and output path confirmed.
- [ ] ISO is non-empty and file type inspected.
- [ ] SHA-256 recorded.
- [ ] Manifest row completed.

## Phase 6 — external storage

- [ ] Approved external repository confirmed outside both datacentres.
- [ ] Recovery-time authentication/access path confirmed.
- [ ] ISO uploaded.
- [ ] Upload metadata/reference recorded.
- [ ] Copy retrieved to a separate location.
- [ ] Retrieved SHA-256 matches original.
- [ ] Second protected copy considered per retention policy.

## Phase 7 — testing and handover

- [ ] Compatible spare/lab hardware identified.
- [ ] Boot test completed or explicitly marked not available.
- [ ] Recovery test completed or explicitly marked not available.
- [ ] Test scope, date, operator, result, and evidence reference recorded.
- [ ] Known limitations and unresolved risks documented.
- [ ] Owner assigned.
- [ ] Next review date assigned.
- [ ] Operations handover completed.

## Completion status

Do not report “recovery tested” unless the approved recovery test actually completed. Use precise status labels:

- Not started
- In progress
- Blocked
- File generated
- File verified (SHA-256)
- External copy retrieved and checksum matched
- Boot tested
- Recovery tested
