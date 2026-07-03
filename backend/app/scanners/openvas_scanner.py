"""
OpenVAS / Greenbone integration via GVM's GMP (XML over TLS socket), using
the python-gvm library convention. Kept intentionally thin: creates a target
+ task, starts it, polls for completion, and pulls back the report mapped
to normalized findings. Requires GVM_PASSWORD/host reachable from the worker.
"""
from pathlib import Path

from app.scanners.base import ScanResult, Timer
from app.core.config import settings

SEVERITY_BANDS = [(9.0, "critical"), (7.0, "high"), (4.0, "medium"), (0.1, "low")]


def _severity_from_cvss(score: float) -> str:
    for threshold, label in SEVERITY_BANDS:
        if score >= threshold:
            return label
    return "info"


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    """
    NOTE: Full GMP session handling (python-gvm's Gmp class, TLS connection,
    XML request building) is environment-specific to the GVM deployment.
    This wrapper defines the normalized contract and a working polling loop;
    wire `_gvm_session()` to your GVM instance's connection details
    (settings.OPENVAS_HOST/PORT/USER/PASSWORD) to go live.
    """
    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            from gvm.connections import TLSConnection
            from gvm.protocols.gmp import Gmp
            from gvm.transforms import EtreeCheckCommandTransform

            connection = TLSConnection(hostname=settings.OPENVAS_HOST, port=settings.OPENVAS_PORT)
            with Gmp(connection, transform=EtreeCheckCommandTransform()) as gmp:
                gmp.authenticate(settings.OPENVAS_USER, settings.OPENVAS_PASSWORD)
                target_resp = gmp.create_target(name=f"vulnx-{target}", hosts=[target], port_list_id=None)
                target_id = target_resp.get("id")
                task_resp = gmp.create_task(name=f"vulnx-scan-{target}", config_id=options.get(
                    "scan_config_id", "daba56c8-73ec-11df-a475-002264764cea"), target_id=target_id,
                    scanner_id=options.get("scanner_id", "08b69003-5fc2-4037-a479-93b440211c73"))
                task_id = task_resp.get("id")
                gmp.start_task(task_id)

                import time
                report_id = None
                for _ in range(720):  # poll up to ~1h
                    status = gmp.get_task(task_id)
                    state = status.find(".//status").text if status.find(".//status") is not None else ""
                    if state == "Done":
                        report_id = status.find(".//last_report/report").get("id")
                        break
                    time.sleep(5)

                if report_id:
                    report = gmp.get_report(report_id, details=True)
                    for result in report.findall(".//result"):
                        name = result.findtext("name", "OpenVAS finding")
                        cvss = float(result.findtext("severity", "0") or 0)
                        nvt = result.find("nvt")
                        cve = nvt.findtext("cve") if nvt is not None else None
                        findings.append({
                            "scanner": "openvas",
                            "title": name,
                            "severity": _severity_from_cvss(cvss),
                            "cvss_score": cvss,
                            "cve": cve if cve and cve != "NOCVE" else None,
                            "description": result.findtext("description", ""),
                            "evidence": result.findtext("host", target),
                            "recommendation": "Apply the vendor patch referenced by the associated NVT/CVE.",
                            "references": [f"https://nvd.nist.gov/vuln/detail/{cve}"] if cve and cve != "NOCVE" else [],
                            "metadata": {"host": result.findtext("host", target)},
                        })
        except ImportError:
            error = "python-gvm not installed in worker image; OpenVAS scan skipped."
        except Exception as e:
            error = f"OpenVAS scan error: {e}"
    return ScanResult(scanner="openvas", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
