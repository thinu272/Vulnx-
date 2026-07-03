"""
OWASP ZAP integration via its REST API (zap-api-python style HTTP calls,
implemented directly with httpx to avoid an extra heavy dependency).
Supports passive (spider + passive scan) and active scan modes.
"""
import asyncio
from pathlib import Path

import httpx as httpx_client

from app.scanners.base import ScanResult, Timer
from app.core.config import settings


async def _zap_call(client: httpx_client.AsyncClient, path: str, params: dict) -> dict:
    params = {**params, "apikey": settings.ZAP_API_KEY}
    resp = await client.get(f"{settings.ZAP_API_URL}{path}", params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    mode = options.get("mode", "passive")  # "passive" | "active"
    findings, error, raw = [], None, ""

    with Timer() as t:
        try:
            async with httpx_client.AsyncClient() as client:
                # Spider the target first
                spider = await _zap_call(client, "/JSON/spider/action/scan/", {"url": target})
                scan_id = spider.get("scan")
                for _ in range(120):  # poll up to ~10 min
                    status = await _zap_call(client, "/JSON/spider/view/status/", {"scanId": scan_id})
                    if int(status.get("status", "0")) >= 100:
                        break
                    await asyncio.sleep(5)

                if mode == "active":
                    active = await _zap_call(client, "/JSON/ascan/action/scan/", {"url": target})
                    ascan_id = active.get("scan")
                    for _ in range(360):  # poll up to ~30 min
                        status = await _zap_call(client, "/JSON/ascan/view/status/", {"scanId": ascan_id})
                        if int(status.get("status", "0")) >= 100:
                            break
                        await asyncio.sleep(5)

                alerts = await _zap_call(client, "/JSON/core/view/alerts/", {"baseurl": target})
                raw = str(alerts)[:5000]
                sev_map = {"High": "high", "Medium": "medium", "Low": "low", "Informational": "info"}
                for alert in alerts.get("alerts", []):
                    findings.append({
                        "scanner": "owasp_zap",
                        "title": alert.get("alert", "ZAP finding"),
                        "severity": sev_map.get(alert.get("risk"), "info"),
                        "cwe": str(alert.get("cweid")) if alert.get("cweid") not in (None, "-1") else None,
                        "description": alert.get("description", ""),
                        "evidence": alert.get("evidence", alert.get("url", target)),
                        "recommendation": alert.get("solution", ""),
                        "references": [r for r in alert.get("reference", "").split("\n") if r],
                        "metadata": {"url": alert.get("url"), "param": alert.get("param"),
                                     "confidence": alert.get("confidence")},
                    })
        except Exception as e:  # network/API errors against the ZAP daemon
            error = f"ZAP scan error: {e}"
    return ScanResult(scanner="owasp_zap", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
