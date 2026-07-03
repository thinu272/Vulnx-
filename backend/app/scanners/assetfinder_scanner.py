"""
Assetfinder integration: alternate-source subdomain/asset discovery
(complements Subfinder using a different data-source set).
"""
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    args = [settings.ASSETFINDER_BIN, "--subs-only", target]
    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=300, cwd=workdir)
            raw = stdout
            subs = sorted({l.strip() for l in stdout.splitlines() if l.strip()})
            if subs:
                findings.append({
                    "scanner": "assetfinder",
                    "title": f"{len(subs)} asset(s) discovered for {target}",
                    "severity": "info",
                    "description": "Additional asset/subdomain discovery cross-checking Subfinder results.",
                    "evidence": ", ".join(subs[:25]) + ("..." if len(subs) > 25 else ""),
                    "recommendation": "Cross-reference with the Subfinder results and your asset inventory; "
                                       "investigate any unrecognized hosts.",
                    "references": [],
                    "metadata": {"assets": subs},
                })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="assetfinder", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
