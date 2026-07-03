"""
SSLyze integration: TLS/SSL configuration, certificate, and weak cipher analysis.
Uses --json_out for structured output.
"""
import json
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings

WEAK_PROTOCOLS = {"ssl_2_0", "ssl_3_0", "tls_1_0", "tls_1_1"}


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_file = workdir / "sslyze.json"
    host = target.split("://")[-1].split("/")[0]
    args = [settings.SSLYZE_BIN, "--json_out", str(out_file), host]

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=600, cwd=workdir)
            raw = stdout
            if out_file.exists():
                data = json.loads(out_file.read_text(errors="replace"))
                for server in data.get("server_scan_results", []):
                    commands = server.get("scan_result", {})
                    for proto in WEAK_PROTOCOLS:
                        proto_result = commands.get(proto, {})
                        result = proto_result.get("result", {}) if isinstance(proto_result, dict) else {}
                        accepted = result.get("accepted_cipher_suites", [])
                        if accepted:
                            findings.append({
                                "scanner": "sslyze",
                                "title": f"Weak TLS protocol enabled: {proto.replace('_', '.').upper()}",
                                "severity": "high",
                                "description": f"The server accepts connections using {proto}, which is "
                                                "considered cryptographically weak or deprecated.",
                                "evidence": f"{len(accepted)} cipher suite(s) accepted under {proto}",
                                "recommendation": "Disable legacy TLS/SSL protocol versions and enforce TLS 1.2+.",
                                "references": ["https://www.ssllabs.com/projects/best-practices/"],
                                "metadata": {"host": host, "protocol": proto},
                            })
                    cert_info = commands.get("certificate_info", {}).get("result", {})
                    if cert_info.get("certificate_deployments"):
                        for deployment in cert_info["certificate_deployments"]:
                            if not deployment.get("leaf_certificate_is_ev", True):
                                continue
                    findings.append({
                        "scanner": "sslyze",
                        "title": f"TLS/SSL configuration report for {host}",
                        "severity": "info",
                        "description": "Baseline TLS configuration captured for this host.",
                        "evidence": host,
                        "recommendation": "Review full SSLyze JSON output in scan artifacts for certificate chain "
                                           "and cipher suite details.",
                        "references": [],
                        "metadata": {"host": host},
                    })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="sslyze", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
