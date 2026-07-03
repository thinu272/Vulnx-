"""
Nikto integration: web server misconfiguration & known-issue scanning.
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings

OSVDB_SEVERITY_DEFAULT = "medium"


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "nikto.json"
    args = [settings.NIKTO_BIN, "-h", target, "-Format", "json", "-output", str(out_file)]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=1800, cwd=workdir)
            raw = stdout
            if out_file.exists():
                data = json.loads(out_file.read_text(errors="replace") or "{}")
                for vuln in data.get("vulnerabilities", []):
                    findings.append({
                        "scanner": "nikto",
                        "title": vuln.get("msg", "Nikto finding")[:200],
                        "severity": OSVDB_SEVERITY_DEFAULT,
                        "description": vuln.get("msg", ""),
                        "evidence": vuln.get("url", target),
                        "recommendation": "Review the flagged web server configuration item and apply the "
                                           "appropriate hardening measure.",
                        "references": [f"https://cirt.net/osvdb/{vuln['OSVDB']}"] if vuln.get("OSVDB") else [],
                        "metadata": {"method": vuln.get("method"), "id": vuln.get("id")},
                    })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="nikto", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
