"""Debugpy integration for remote debugging.

Enables debugging in Docker containers or remote environments.
"""

from __future__ import annotations

from python_template.config import get_settings
from python_template.logging import get_logger


def setup_debugpy() -> None:
    """Start debugpy listener if enabled in settings.

    Call this early in application startup (before FastAPI app creation).
    """
    settings = get_settings()
    if not settings.debugpy:
        return

    log = get_logger(__name__)

    try:
        import debugpy

        debugpy.listen((settings.debugpy_host, settings.debugpy_port))
        log.info(
            "Debugpy listening on %s:%d", settings.debugpy_host, settings.debugpy_port
        )

        if settings.debugpy_wait:
            log.info("Waiting for debugger to attach...")
            debugpy.wait_for_client()
            log.info("Debugger attached")

    except ImportError:
        log.warning("debugpy not installed. Install with: uv sync")
    except Exception:
        log.exception("Failed to start debugpy")
