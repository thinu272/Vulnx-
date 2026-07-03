"""
Shared utilities for scanner integrations: a safe subprocess runner with
timeout enforcement and a common return contract.

Every scanner module exposes:
    async def run(target: str, options: dict, workdir: Path) -> ScanResult

ScanResult.findings is a list of dicts matching the Finding model fields
(minus org_id/scan_id/asset_id, which the task layer fills in).
"""
import asyncio
import shlex
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from app.core.config import settings


@dataclass
class ScanResult:
    scanner: str
    success: bool
    duration_seconds: float
    findings: List[dict] = field(default_factory=list)
    raw_output: str = ""
    error_message: Optional[str] = None
    log_lines: List[str] = field(default_factory=list)


async def run_subprocess(cmd: List[str], timeout: int = 1800, cwd: Optional[Path] = None) -> tuple[int, str, str]:
    """Run a CLI scanner safely: no shell=True, hard timeout, captured output."""
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(cwd) if cwd else None,
    )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.communicate()
        raise TimeoutError(f"Scanner command timed out after {timeout}s: {' '.join(shlex.quote(c) for c in cmd)}")
    return proc.returncode, stdout.decode(errors="replace"), stderr.decode(errors="replace")


class Timer:
    def __enter__(self):
        self._start = time.monotonic()
        return self

    def __exit__(self, *exc):
        self.elapsed = time.monotonic() - self._start
