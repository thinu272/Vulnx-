"""
dnsx integration: DNS enumeration / record resolution.
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "dnsx.jsonl"
    args = [settings.DNSX_BIN, "-d", target, "-json", "-o", str(out_file), "-silent",
            "-a", "-aaaa", "-cname", "-mx", "-ns", "-txt"]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=300, cwd=workdir)
            raw = stdout
            records = []
            if out_file.exists():
                for line in out_file.read_text(errors="replace").splitlines():
                    if not line.strip():
                        continue
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
            if records:
                findings.append({
                    "scanner": "dnsx",
                    "title": f"DNS records enumerated for {target}",
                    "severity": "info",
                    "description": f"{len(records)} DNS record set(s) resolved (A/AAAA/CNAME/MX/NS/TXT).",
                    "evidence": target,
                    "recommendation": "Review TXT/SPF/DMARC records for misconfiguration and confirm all "
                                       "resolved hosts are expected.",
                    "references": [],
                    "metadata": {"records": records},
                })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="dnsx", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
