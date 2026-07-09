"""Item CRUD endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Query, status

from python_template.api.dependencies import ItemServiceDep
from python_template.api.schemas import Page
from python_template.models import Item, ItemCreate, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


@router.get("")
async def list_items(
    service: ItemServiceDep,
    skip: Annotated[int, Query(ge=0, description="Records to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=1000, description="Max records")] = 100,
) -> Page[Item]:
    """List items with pagination."""
    items = await service.list(skip=skip, limit=limit)
    total = await service.count()
    return Page[Item](items=items, total=total, skip=skip, limit=limit)


@router.get("/{item_id}")
async def get_item(
    item_id: str,
    service: ItemServiceDep,
) -> Item:
    """Get a single item by ID."""
    return await service.get_or_raise(item_id)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_item(
    data: ItemCreate,
    service: ItemServiceDep,
) -> Item:
    """Create a new item."""
    return await service.create(data)


@router.patch("/{item_id}")
async def update_item(
    item_id: str,
    data: ItemUpdate,
    service: ItemServiceDep,
) -> Item:
    """Partially update an existing item."""
    return await service.update_or_raise(item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: str,
    service: ItemServiceDep,
) -> None:
    """Delete an item."""
    await service.delete_or_raise(item_id)
