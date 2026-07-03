"""
Subfinder integration: passive subdomain enumeration.
"""
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "subfinder.txt"
    args = [settings.SUBFINDER_BIN, "-d", target, "-o", str(out_file), "-silent"]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=600, cwd=workdir)
            raw = stdout
            subs = []
            if out_file.exists():
                subs = [l.strip() for l in out_file.read_text(errors="replace").splitlines() if l.strip()]
            if subs:
                findings.append({
                    "scanner": "subfinder",
                    "title": f"{len(subs)} subdomain(s) discovered for {target}",
                    "severity": "info",
                    "description": "Passive subdomain enumeration via certificate transparency logs, DNS "
                                    "aggregators, and public sources.",
                    "evidence": ", ".join(subs[:25]) + ("..." if len(subs) > 25 else ""),
                    "recommendation": "Review discovered subdomains for unintended exposure (staging/dev "
                                       "environments, forgotten assets) and decommission or secure them.",
                    "references": [],
                    "metadata": {"subdomains": subs},
                })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="subfinder", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
