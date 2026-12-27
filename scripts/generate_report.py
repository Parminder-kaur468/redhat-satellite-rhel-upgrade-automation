#!/usr/bin/env python3
"""Generate a Markdown upgrade evidence report from a JSON input file.

Input is an operator-supplied data file. This utility does not connect to hosts.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def clean(value: Any) -> str:
    """Render a value safely as one Markdown table cell."""
    if value is None or value == "":
        return "Not provided"
    return str(value).replace("|", "\\|").replace("\\n", " ").replace("\n", " ")


def build_report(data: dict[str, Any]) -> str:
    fields = [
        ("Change ID", data.get("change_id")),
        ("Host", data.get("host")),
        ("Source release", data.get("source_release")),
        ("Target release", data.get("target_release")),
        ("Pre-check result", data.get("precheck_result")),
        ("Leapp assessment", data.get("leapp_assessment")),
        ("Backup verified", data.get("backup_verified")),
        ("Post-check result", data.get("postcheck_result")),
        ("Operator", data.get("operator")),
        ("Recorded at (UTC)", data.get("recorded_at") or datetime.now(timezone.utc).isoformat()),
    ]
    lines = [
        "# RHEL Upgrade Evidence Report",
        "",
        "> Generated from supplied JSON. This report does not independently verify the supplied claims.",
        "",
        "| Field | Value |",
        "|---|---|",
    ]
    lines.extend(f"| {name} | {clean(value)} |" for name, value in fields)
    lines.extend(["", "## Findings", ""])
    findings = data.get("findings") or []
    if findings:
        lines.extend(f"- {clean(item)}" for item in findings)
    else:
        lines.append("- No findings supplied.")
    lines.append("")
    return "\\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Path to input JSON")
    parser.add_argument("--output", type=Path, default=Path("reports/upgrade-report.md"))
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        parser.error("Input JSON must contain an object at the top level.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(build_report(payload), encoding="utf-8")
    print(f"Report written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
