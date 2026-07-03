"""
Excel workbook report generator: Executive Summary, Vulnerabilities, Open Ports,
SSL Report, Technologies, Subdomains, CVE Summary — one sheet each.
"""
import io
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def _write_header(ws, headers: list[str]):
    for col, title in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=title)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left")
        ws.column_dimensions[get_column_letter(col)].width = max(16, len(title) + 4)


def build_excel_report(scan: dict, asset: dict, findings: list[dict]) -> bytes:
    wb = Workbook()

    ws = wb.active
    ws.title = "Executive Summary"
    summary = scan.get("findings_summary", {})
    ws.append(["VulnX Security Platform — Executive Summary"])
    ws["A1"].font = Font(size=14, bold=True)
    ws.append([])
    ws.append(["Asset", asset.get("name")])
    ws.append(["Target", asset.get("value")])
    ws.append(["Scan Type", scan.get("scan_type")])
    ws.append(["Scanners Used", ", ".join(scan.get("scanners", []))])
    ws.append(["Started", str(scan.get("started_at"))])
    ws.append(["Finished", str(scan.get("finished_at"))])
    ws.append([])
    ws.append(["Severity", "Count"])
    for sev in ["critical", "high", "medium", "low", "info"]:
        ws.append([sev.capitalize(), summary.get(sev, 0)])

    ws2 = wb.create_sheet("Vulnerabilities")
    _write_header(ws2, ["Scanner", "Title", "Severity", "CVSS", "CWE", "CVE", "Description",
                        "Evidence", "Recommendation", "Status"])
    for f in findings:
        ws2.append([f.get("scanner"), f.get("title"), f.get("severity"), f.get("cvss_score"),
                    f.get("cwe"), f.get("cve"), f.get("description"), f.get("evidence"),
                    f.get("recommendation"), f.get("status")])

    ws3 = wb.create_sheet("Open Ports")
    _write_header(ws3, ["Host", "Port", "Protocol", "Service", "Product", "Version"])
    for f in findings:
        if f.get("scanner") in ("nmap", "naabu"):
            md = f.get("metadata", {})
            ws3.append([md.get("host"), md.get("port"), md.get("protocol", "tcp"),
                        md.get("service"), md.get("product"), md.get("version")])

    ws4 = wb.create_sheet("SSL Report")
    _write_header(ws4, ["Host", "Title", "Severity", "Description"])
    for f in findings:
        if f.get("scanner") == "sslyze":
            md = f.get("metadata", {})
            ws4.append([md.get("host"), f.get("title"), f.get("severity"), f.get("description")])

    ws5 = wb.create_sheet("Technologies")
    _write_header(ws5, ["Source", "Technology"])
    for f in findings:
        if f.get("scanner") in ("whatweb", "httpx"):
            techs = f.get("metadata", {}).get("technologies") or f.get("metadata", {}).get("tech") or []
            for tech in techs:
                ws5.append([f.get("scanner"), tech])

    ws6 = wb.create_sheet("Subdomains")
    _write_header(ws6, ["Source", "Subdomain"])
    for f in findings:
        if f.get("scanner") in ("subfinder", "assetfinder"):
            subs = f.get("metadata", {}).get("subdomains") or f.get("metadata", {}).get("assets") or []
            for sub in subs:
                ws6.append([f.get("scanner"), sub])

    ws7 = wb.create_sheet("CVE Summary")
    _write_header(ws7, ["CVE", "Occurrences", "Highest Severity", "Example Title"])
    cve_counter = Counter()
    cve_example = {}
    cve_sev = {}
    for f in findings:
        if f.get("cve"):
            for cve in str(f["cve"]).split(","):
                cve = cve.strip()
                if not cve:
                    continue
                cve_counter[cve] += 1
                cve_example.setdefault(cve, f.get("title"))
                cve_sev[cve] = f.get("severity")
    for cve, count in cve_counter.most_common():
        ws7.append([cve, count, cve_sev.get(cve), cve_example.get(cve)])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
