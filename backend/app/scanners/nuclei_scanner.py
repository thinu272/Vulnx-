"""
Nuclei integration: CVE & misconfiguration template-based scanning.
Nuclei natively emits JSON-lines output (-jsonl) which we parse directly.
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings

SEVERITY_MAP = {"critical": "critical", "high": "high", "medium": "medium", "low": "low",
                "info": "info", "unknown": "info"}


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "nuclei.jsonl"
    args = [settings.NUCLEI_BIN, "-u", target, "-jsonl", "-o", str(out_file), "-silent"]
    if severity := options.get("severity"):
        args += ["-severity", severity]
    if tags := options.get("tags"):
        args += ["-tags", tags]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=3600, cwd=workdir)
            raw = stdout
            if out_file.exists():
                for line in out_file.read_text(errors="replace").splitlines():
                    if not line.strip():
                        continue
                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    info = item.get("info", {})
                    classification = info.get("classification", {}) or {}
                    findings.append({
                        "scanner": "nuclei",
                        "title": info.get("name", item.get("template-id", "Nuclei finding")),
                        "severity": SEVERITY_MAP.get(info.get("severity", "info"), "info"),
                        "cvss_score": (classification.get("cvss-score")),
                        "cwe": ",".join(classification.get("cwe-id", []) or []) or None,
                        "cve": ",".join(classification.get("cve-id", []) or []) or None,
                        "description": info.get("description", ""),
                        "evidence": item.get("matched-at", item.get("host", "")),
                        "recommendation": info.get("remediation", "Review the matched template and apply the "
                                                                    "recommended vendor patch or configuration fix."),
                        "references": info.get("reference", []) or [],
                        "metadata": {"template_id": item.get("template-id"), "matcher": item.get("matcher-name")},
                    })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="nuclei", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
