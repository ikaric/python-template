"""Exception handling for the API layer.

Maps domain errors (python_template.exceptions) to structured JSON responses.
This is the only place where domain errors acquire HTTP semantics.
"""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from python_template.api.schemas import ErrorDetail, ErrorResponse
from python_template.exceptions import (
    AppError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from python_template.logging import get_logger

log = get_logger(__name__)

# Most specific class wins; anything unmapped falls back to 400.
_STATUS_CODES: dict[type[AppError], int] = {
    NotFoundError: status.HTTP_404_NOT_FOUND,
    ConflictError: status.HTTP_409_CONFLICT,
    ValidationError: status.HTTP_422_UNPROCESSABLE_CONTENT,
}


def _status_code_for(exc: AppError) -> int:
    for cls in type(exc).__mro__:
        code = _STATUS_CODES.get(cls)
        if code is not None:
            return code
    return status.HTTP_400_BAD_REQUEST


def _error_response(exc: AppError) -> ErrorResponse:
    return ErrorResponse(
        error=ErrorDetail(code=exc.code, message=exc.message, details=exc.details)
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Convert a domain error into a structured JSON response."""
    return JSONResponse(
        status_code=_status_code_for(exc),
        content=_error_response(exc).model_dump(),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Log unexpected exceptions and return a generic 500 envelope."""
    log.exception("Unhandled error on %s %s", request.method, request.url.path)
    response = ErrorResponse(
        error=ErrorDetail(
            code="internal_error",
            message="An unexpected error occurred",
            details=None,
        )
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump(),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI app."""
    app.add_exception_handler(AppError, app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)
