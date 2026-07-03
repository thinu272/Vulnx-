"""
CSV report generator: flat list of findings, suitable for spreadsheet import
or ticketing-system bulk upload.
"""
import csv
import io

FIELDS = ["scanner", "title", "severity", "cvss_score", "cwe", "cve",
          "description", "evidence", "recommendation", "status"]


def build_csv_report(findings: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    for f in findings:
        writer.writerow({k: f.get(k, "") for k in FIELDS})
    return buf.getvalue().encode("utf-8")
