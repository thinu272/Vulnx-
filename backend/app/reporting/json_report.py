"""
JSON report generator: machine-readable full export (scan + asset + findings),
suitable for ingestion by SIEMs or other tooling.
"""
import json
from datetime import datetime


def _default(o):
    if isinstance(o, datetime):
        return o.isoformat()
    return str(o)


def build_json_report(scan: dict, asset: dict, findings: list[dict]) -> bytes:
    payload = {"scan": scan, "asset": asset, "findings": findings, "generated_by": "VulnX Security Platform"}
    return json.dumps(payload, default=_default, indent=2).encode("utf-8")
