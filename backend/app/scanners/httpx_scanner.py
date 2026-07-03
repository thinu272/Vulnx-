"""
httpx integration: HTTP probing, status codes, titles, tech stack, headers.
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "httpx.jsonl"
    args = [settings.HTTPX_BIN, "-u", target, "-json", "-o", str(out_file), "-silent",
            "-title", "-tech-detect", "-status-code"]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=300, cwd=workdir)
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
                        "scanner": "httpx",
                        "title": f"Live host: {item.get('url', target)} [{item.get('status_code')}]",
                        "severity": "info",
                        "description": f"Title: {item.get('title', 'N/A')} | "
                                        f"Tech: {', '.join(item.get('tech', []) or [])}",
                        "evidence": item.get("url", target),
                        "recommendation": "Verify this is an intended, hardened production endpoint.",
                        "references": [],
                        "metadata": {
                            "status_code": item.get("status_code"), "title": item.get("title"),
                            "tech": item.get("tech", []), "webserver": item.get("webserver"),
                        },
                    })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="httpx", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
