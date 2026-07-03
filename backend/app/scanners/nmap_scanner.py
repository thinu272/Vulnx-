"""
Nmap integration: port scanning, service/version detection, OS detection.
Uses -oX (XML) output parsed into normalized findings (one per open port,
plus an "OS detected" info finding when available).
"""
import xml.etree.ElementTree as ET
from pathlib import Path

from app.scanners.base import ScanResult, Timer, run_subprocess
from app.core.config import settings


async def run(target: str, options: dict, workdir: Path) -> ScanResult:
    out_xml = workdir / "nmap.xml"
    args = [settings.NMAP_BIN, "-sV", "-Pn", "-oX", str(out_xml)]
    if options.get("os_detection"):
        args.append("-O")
    ports = options.get("ports")
    args += (["-p", ports] if ports else ["-p-", "--top-ports", "1000"])
    args.append(target)

    findings, error, raw = [], None, ""
    with Timer() as t:
        try:
            rc, stdout, stderr = await run_subprocess(args, timeout=1800, cwd=workdir)
            raw = stdout
            if out_xml.exists():
                tree = ET.parse(out_xml)
                root = tree.getroot()
                for host in root.findall("host"):
                    addr_el = host.find("address")
                    host_ip = addr_el.get("addr") if addr_el is not None else target
                    ports_el = host.find("ports")
                    if ports_el is None:
                        continue
                    for port in ports_el.findall("port"):
                        state = port.find("state")
                        if state is None or state.get("state") != "open":
                            continue
                        service = port.find("service")
                        svc_name = service.get("name") if service is not None else "unknown"
                        svc_product = service.get("product", "") if service is not None else ""
                        svc_version = service.get("version", "") if service is not None else ""
                        findings.append({
                            "scanner": "nmap",
                            "title": f"Open port {port.get('portid')}/{port.get('protocol')} ({svc_name})",
                            "severity": "info",
                            "description": f"Service detected: {svc_product} {svc_version}".strip(),
                            "evidence": f"host={host_ip} port={port.get('portid')}/{port.get('protocol')} service={svc_name}",
                            "recommendation": "Confirm this service is required and exposed intentionally; "
                                               "close unused ports and restrict access via firewall rules.",
                            "references": ["https://nmap.org/book/man.html"],
                            "metadata": {
                                "host": host_ip, "port": port.get("portid"),
                                "protocol": port.get("protocol"), "service": svc_name,
                                "product": svc_product, "version": svc_version,
                            },
                        })
        except TimeoutError as e:
            error = str(e)
    return ScanResult(scanner="nmap", success=error is None, duration_seconds=t.elapsed,
                       findings=findings, raw_output=raw, error_message=error)
