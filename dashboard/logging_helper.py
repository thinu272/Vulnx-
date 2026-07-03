import logging
import json
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

# ----------------------------------------------------------------------
# 1. Resolve the log directory (already defined in app.py as LOGS_DIR)
#    If you import this module from app.py you can reuse that constant,
#    otherwise we fallback to a sibling "logs" folder.
# ----------------------------------------------------------------------
try:
    from .app import LOGS_DIR  # type: ignore  # noqa: F401
except Exception:
    # Fallback for independent import – works on Windows & Linux
    LOGS_DIR = Path(__file__).resolve().parents[1] / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------
# 2. Global logger configuration (runs once per interpreter)
# ----------------------------------------------------------------------
_LOG_FORMAT = (
    "%({asctime}s) | %(levelname)-8s | %(name)s | %(message)s"
)
_console_handler = logging.StreamHandler(stream=sys.stdout)
_console_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
_file_handler = RotatingFileHandler(
    filename=LOGS_DIR / "backend.log",
    maxBytes=5 * 1024 * 1024,   # 5 MiB per file
    backupCount=5,               # keep last 5 rotated files
    encoding="utf-8",
)
_file_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
_root_logger = logging.getLogger()
_root_logger.setLevel(logging.INFO)          # change to DEBUG for more verbosity
_root_logger.handlers.clear()                # remove any default handlers
_root_logger.addHandler(_console_handler)
_root_logger.addHandler(_file_handler)

# ----------------------------------------------------------------------
# 3. Helper – obtain a module‑scoped logger (recommended usage)
# ----------------------------------------------------------------------
def get_logger(name: str = __name__) -> logging.Logger:
    """Return a logger that already inherits the global configuration."""
    return logging.getLogger(name)

# ----------------------------------------------------------------------
# 4. Helper – structured event logging (optional)
# ----------------------------------------------------------------------
def log_event(
    level: int,
    message: str,
    *,
    extra: dict | None = None,
) -> None:
    """Log a message with optional JSON‑serialisable *extra* data.
    The extra payload is rendered as a compact JSON string appended to the log line.
    Example:
        log_event(
            logging.INFO,
            "Scan started",
            extra={"scan_id": scan.id, "user": user.username},
        )
    """
    logger = get_logger()
    if extra:
        try:
            json_payload = json.dumps(extra, separators=(",", ":"), ensure_ascii=False)
        except Exception:
            json_payload = "<non‑serialisable>"
        message = f"{message} | data={json_payload}"
    logger.log(level, message)
