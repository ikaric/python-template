"""Item domain model and its create/update shapes.

The Create/Update models live next to the entity so that repositories and
services never depend on the API layer. The API layer reuses them directly;
if an endpoint ever needs a different wire format, add a schema under
`api/schemas/` and convert at the route boundary.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class Item(BaseModel):
    """Item entity model."""

    id: str = Field(description="Unique identifier")
    name: str = Field(description="Item name")
    description: str | None = Field(default=None, description="Item description")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")


class ItemCreate(BaseModel):
    """Payload for creating an item."""

    name: str = Field(min_length=1, max_length=255, description="Item name")
    description: str | None = Field(
        default=None, max_length=1000, description="Item description"
    )


class ItemUpdate(BaseModel):
    """Payload for partially updating an item.

    Only fields explicitly provided are applied (PATCH semantics); fields
    left unset keep their current values.
    """

    name: str | None = Field(
        default=None, min_length=1, max_length=255, description="Item name"
    )
    description: str | None = Field(
        default=None, max_length=1000, description="Item description"
    )
