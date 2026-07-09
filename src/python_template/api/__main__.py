"""Run the API server: `python -m python_template.api` (or `make dev`).

All server options come from Settings, so configuration lives in one place
(environment variables / .env) instead of being duplicated in shell flags.
"""

from __future__ import annotations

import uvicorn

from python_template.config import get_settings


def main() -> None:
    """Start uvicorn with settings-driven host/port/reload."""
    settings = get_settings()
    uvicorn.run(
        "python_template.api.asgi:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        reload_dirs=["src"] if settings.reload else None,
        log_level=settings.log_level,
    )


if __name__ == "__main__":
    main()
