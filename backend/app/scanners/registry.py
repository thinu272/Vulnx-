"""
Central registry mapping each ScannerName to its `run(target, options, workdir)` coroutine.
This is the single extension point: adding a new scanner means writing a
module with a `run()` function matching the ScanResult contract, then
registering it here.
"""
from app.models.scan import ScannerName
from app.scanners import (
    nmap_scanner, nuclei_scanner, zap_scanner, openvas_scanner, sslyze_scanner,
    whatweb_scanner, subfinder_scanner, assetfinder_scanner, httpx_scanner,
    dnsx_scanner, naabu_scanner, nikto_scanner, gobuster_scanner,
)

SCANNER_REGISTRY = {
    ScannerName.NMAP: nmap_scanner.run,
    ScannerName.NUCLEI: nuclei_scanner.run,
    ScannerName.ZAP: zap_scanner.run,
    ScannerName.OPENVAS: openvas_scanner.run,
    ScannerName.SSLYZE: sslyze_scanner.run,
    ScannerName.WHATWEB: whatweb_scanner.run,
    ScannerName.SUBFINDER: subfinder_scanner.run,
    ScannerName.ASSETFINDER: assetfinder_scanner.run,
    ScannerName.HTTPX: httpx_scanner.run,
    ScannerName.DNSX: dnsx_scanner.run,
    ScannerName.NAABU: naabu_scanner.run,
    ScannerName.NIKTO: nikto_scanner.run,
    ScannerName.GOBUSTER: gobuster_scanner.run,
}
