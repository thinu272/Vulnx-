"""
Gobuster integration: directory/file brute-forcing for hidden web content.
"""
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings

DEFAULT_WORDLIST = "/usr/share/wordlists/dirb/common.txt"


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "gobuster.txt"
    wordlist = options.get("wordlist", DEFAULT_WORDLIST)
    args = [settings.GOBUSTER_BIN, "dir", "-u", target, "-w", wordlist, "-o", str(out_file), "-q"]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=1800, cwd=workdir)
            raw = stdout
            hits = []
            if out_file.exists():
                hits = [l.strip() for l in out_file.read_text(errors="replace").splitlines() if l.strip()]
            if hits:
                findings.append({
                    "scanner": "gobuster",
                    "title": f"{len(hits)} accessible path(s) discovered on {target}",
                    "severity": "low",
                    "description": "Directory/file brute-force revealed accessible paths that may expose "
                                    "unintended content (admin panels, backups, debug endpoints).",
                    "evidence": "\n".join(hits[:30]) + ("..." if len(hits) > 30 else ""),
                    "recommendation": "Review each discovered path; remove or restrict access to anything not "
                                       "meant to be publicly reachable.",
                    "references": [],
                    "metadata": {"paths": hits},
                })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="gobuster", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
