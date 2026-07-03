"""
Naabu integration: fast SYN-based port scanning (complements Nmap for speed).
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "naabu.jsonl"
    args = [settings.NAABU_BIN, "-host", target, "-json", "-o", str(out_file), "-silent"]
    if ports := options.get("ports"):
        args += ["-p", ports]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=900, cwd=workdir)
            raw = stdout
            if out_file.exists():
                for line in out_file.read_text(errors="replace").splitlines():
                    if not line.strip():
                        continue
                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    findings.append({
                        "scanner": "naabu",
                        "title": f"Open port {item.get('port')} on {item.get('host', item.get('ip', target))}",
                        "severity": "info",
                        "description": "Open TCP port identified via fast SYN scan.",
                        "evidence": f"{item.get('host', item.get('ip'))}:{item.get('port')}",
                        "recommendation": "Cross-reference with Nmap service detection; close unneeded ports.",
                        "references": [],
                        "metadata": {"host": item.get("host"), "ip": item.get("ip"), "port": item.get("port")},
                    })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="naabu", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
