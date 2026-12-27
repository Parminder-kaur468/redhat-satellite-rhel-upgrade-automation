#!/usr/bin/env bash
# Read-only helper: verify that an ISO exists, is non-empty, and record SHA-256.
# Usage: bash verify_phoenix_iso.sh /path/to/generated-phoenix.iso [output-directory]
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: $0 /path/to/generated-phoenix.iso [output-directory]" >&2
  exit 2
fi

iso_path=$1
output_dir=${2:-.}

if [[ ! -f "$iso_path" ]]; then
  echo "ERROR: File not found: $iso_path" >&2
  exit 1
fi

if [[ ! -s "$iso_path" ]]; then
  echo "ERROR: File is empty: $iso_path" >&2
  exit 1
fi

mkdir -p "$output_dir"
base_name=$(basename "$iso_path")
timestamp=$(date -u +%Y%m%dT%H%M%SZ)
report_path="$output_dir/${base_name}.${timestamp}.sha256.txt"

{
  echo "Phoenix ISO verification record"
  echo "UTC timestamp: $(date -u -Is)"
  echo "File: $iso_path"
  echo "Size bytes: $(wc -c < "$iso_path" | tr -d ' ')"
  echo "File type: $(file -b "$iso_path")"
  echo
  sha256sum "$iso_path"
} | tee "$report_path"

echo
echo "Verification record written to: $report_path"
echo "Note: this confirms file readability and records a checksum; it does not prove bootability or recovery success."
