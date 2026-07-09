"""Common API schemas: error envelope, health, pagination."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Detailed error information."""

    code: str
    message: str
    details: dict[str, Any] | None = None


class ErrorResponse(BaseModel):
    """Standard error response wrapper."""

    error: ErrorDetail


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(description="Service status")
    version: str = Field(description="Application version")


class Page[T](BaseModel):
    """Paginated collection envelope."""

    items: list[T] = Field(description="Items on this page")
    total: int = Field(ge=0, description="Total number of items")
    skip: int = Field(ge=0, description="Number of items skipped")
    limit: int = Field(ge=1, description="Maximum items per page")
