"""
PDF report generator using ReportLab: cover page, executive summary, and a
findings table grouped by severity.
"""
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak)

SEVERITY_COLORS = {
    "critical": colors.HexColor("#7f1d1d"), "high": colors.HexColor("#b91c1c"),
    "medium": colors.HexColor("#d97706"), "low": colors.HexColor("#2563eb"), "info": colors.HexColor("#64748b"),
}


def build_pdf_report(scan: dict, asset: dict, findings: list[dict]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleBrand", parent=styles["Title"], textColor=colors.HexColor("#0f172a"))
    story = []

    story.append(Paragraph("VulnX Security Platform", title_style))
    story.append(Paragraph("Vulnerability Assessment Report", styles["Heading2"]))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(f"Asset: {asset.get('name')} ({asset.get('value')})", styles["Normal"]))
    story.append(Paragraph(f"Scan Type: {scan.get('scan_type')}", styles["Normal"]))
    story.append(Paragraph(f"Scanners: {', '.join(scan.get('scanners', []))}", styles["Normal"]))
    story.append(Paragraph(f"Generated: {scan.get('finished_at')}", styles["Normal"]))
    story.append(Spacer(1, 1 * cm))

    story.append(Paragraph("Executive Summary", styles["Heading2"]))
    summary = scan.get("findings_summary", {})
    sev_table_data = [["Severity", "Count"]] + [
        [s.capitalize(), str(summary.get(s, 0))] for s in ["critical", "high", "medium", "low", "info"]
    ]
    sev_table = Table(sev_table_data, colWidths=[8 * cm, 4 * cm])
    sev_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
    ]))
    story.append(sev_table)
    story.append(PageBreak())

    story.append(Paragraph("Detailed Findings", styles["Heading2"]))
    story.append(Spacer(1, 0.3 * cm))
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
    for f in sorted(findings, key=lambda x: severity_order.get(x.get("severity", "info"), 5)):
        badge_color = SEVERITY_COLORS.get(f.get("severity", "info"), colors.grey)
        header_style = ParagraphStyle("FindingHeader", parent=styles["Heading3"], textColor=badge_color)
        story.append(Paragraph(f"[{f.get('severity', '').upper()}] {f.get('title', '')}", header_style))
        meta_bits = []
        if f.get("cve"):
            meta_bits.append(f"CVE: {f['cve']}")
        if f.get("cwe"):
            meta_bits.append(f"CWE: {f['cwe']}")
        if f.get("cvss_score") is not None:
            meta_bits.append(f"CVSS: {f['cvss_score']}")
        meta_bits.append(f"Scanner: {f.get('scanner')}")
        story.append(Paragraph(" | ".join(meta_bits), styles["Normal"]))
        story.append(Paragraph(f"<b>Description:</b> {f.get('description', '')}", styles["Normal"]))
        story.append(Paragraph(f"<b>Evidence:</b> {f.get('evidence', '')}", styles["Normal"]))
        story.append(Paragraph(f"<b>Recommendation:</b> {f.get('recommendation', '')}", styles["Normal"]))
        story.append(Spacer(1, 0.4 * cm))

    doc.build(story)
    return buf.getvalue()
