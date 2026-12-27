# Evidence reporting

The report generator converts an operator-prepared JSON record into Markdown. It does not query hosts, infer pass/fail status, or validate evidence.

## Generate a report
From the repository root:
```bash
python3 scripts/generate_report.py reports/example-input.json --output reports/upgrade-report.md
```

Replace all illustrative values in the input JSON with approved, observed evidence before generating a real report. Review the generated Markdown before attaching it to a change record. Do not commit sensitive host details or internal infrastructure information.
