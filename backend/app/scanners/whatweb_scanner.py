"""
WhatWeb integration: web technology fingerprinting.
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "whatweb.json"
    args = [settings.WHATWEB_BIN, "--log-json", str(out_file), "-a", "3", target]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=300, cwd=workdir)
            raw = stdout
            if out_file.exists():
                text = out_file.read_text(errors="replace").strip()
                entries = [json.loads(l) for l in text.splitlines() if l.strip()] if text else []
                techs = set()
                for entry in entries:
                    for plugin_name in (entry.get("plugins", {}) or {}).keys():
                        techs.add(plugin_name)
                if techs:
                    findings.append({
                        "scanner": "whatweb",
                        "title": f"Web technologies detected on {target}",
                        "severity": "info",
                        "description": "Technology fingerprinting identified the following components: "
                                        + ", ".join(sorted(techs)),
                        "evidence": target,
                        "recommendation": "Ensure all identified frameworks/CMS/libraries are kept patched and "
                                           "version banners are minimized where possible.",
                        "references": [],
                        "metadata": {"technologies": sorted(techs)},
                    })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="whatweb", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
