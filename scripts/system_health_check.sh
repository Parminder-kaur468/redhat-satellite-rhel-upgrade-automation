#!/usr/bin/env bash
set -euo pipefail

echo "=== Host ==="
hostnamectl 2>/dev/null || hostname
echo
echo "=== OS ==="
cat /etc/redhat-release 2>/dev/null || cat /etc/os-release
echo
echo "=== Kernel ==="
uname -r
echo
echo "=== Uptime ==="
uptime
echo
echo "=== Filesystems ==="
df -hP
echo
echo "=== Memory ==="
free -h
echo
echo "=== Failed systemd units ==="
if command -v systemctl >/dev/null 2>&1; then
  systemctl --failed --no-legend || true
else
  echo "systemctl not available"
fi
