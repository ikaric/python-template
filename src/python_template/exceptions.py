"""Domain exceptions.

These are transport-agnostic: they carry a stable machine-readable code and a
human-readable message, but no HTTP semantics. The API layer maps them to
status codes in `python_template.api.exceptions`.
"""

from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base class for all domain errors.

    Attributes:
        code: Stable machine-readable error code (snake_case).
        message: Human-readable error description.
        details: Optional structured context for the error.
    """

    code: str = "app_error"

    def __init__(
        self,
        message: str,
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(AppError):
    """Requested resource does not exist."""

    code = "not_found"

    def __init__(
        self,
        resource: str,
        identifier: str | None = None,
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        message = f"{resource} not found"
        if identifier:
            message = f"{resource} with id '{identifier}' not found"
        super().__init__(message, details=details)


class ConflictError(AppError):
    """Resource conflict (e.g., duplicate unique key)."""

    code = "conflict"


class ValidationError(AppError):
    """Business-rule validation failure.

    Distinct from schema validation, which FastAPI/Pydantic handle at the
    request boundary before the service layer is reached.
    """

    code = "validation_error"
