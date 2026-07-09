"""Request context middleware: request IDs and structured access logging.

Every response carries an X-Request-ID header (honoring one supplied by the
client), and every request emits a single access-log line with structured
fields — visible as JSON keys when PYTHON_TEMPLATE_LOG_FORMAT=json.
"""

from __future__ import annotations

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from python_template.logging import get_logger

log = get_logger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign a request ID and emit one access-log line per request."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex[:12]
        start = time.perf_counter()

        try:
            response = await call_next(request)
        except Exception:
            self._log(request, request_id, 500, start)
            raise

        response.headers[REQUEST_ID_HEADER] = request_id
        self._log(request, request_id, response.status_code, start)
        return response

    @staticmethod
    def _log(request: Request, request_id: str, status_code: int, start: float) -> None:
        duration_ms = (time.perf_counter() - start) * 1000
        log.info(
            "%s %s -> %d (%.1fms)",
            request.method,
            request.url.path,
            status_code,
            duration_ms,
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": status_code,
                "duration_ms": round(duration_ms, 2),
            },
        )
