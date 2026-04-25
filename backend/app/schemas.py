from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Currency = Literal["cash", "virtual", "donate"]


class ServerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    name_ru: str | None = None
    tag: str | None = None
    is_active: bool
    sort_order: int


class ShopOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    server_id: int
    slug: str
    name: str
    name_ru: str | None = None
    category: str
    icon: str | None = None


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    name_ru: str | None = None
    icon: str | None = None
    category: str | None = None


class PriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shop_id: int
    item_id: int
    currency: Currency
    amount: Decimal
    in_stock: bool
    source: str | None = None
    valid_from: datetime
    valid_to: datetime | None = None


class ShopPriceRow(BaseModel):
    """Price row enriched with item data for shop detail views."""

    item: ItemOut
    price: PriceOut


class SearchHit(BaseModel):
    item: ItemOut
    shop: ShopOut
    server: ServerOut
    price: PriceOut


class CompareRow(BaseModel):
    server: ServerOut
    shop: ShopOut
    price: PriceOut
    diff_abs: Decimal = Field(..., description="Absolute diff vs cheapest")
    diff_pct: float = Field(..., description="Percentage diff vs cheapest")
    is_min: bool
    is_max: bool


class CompareResult(BaseModel):
    item: ItemOut
    currency: Currency
    rows: list[CompareRow]


class FavoriteIn(BaseModel):
    item_id: int
    threshold: Decimal | None = None


class FavoriteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    threshold: Decimal | None = None
    created_at: datetime


class AdminPriceIn(BaseModel):
    shop_id: int
    item_id: int
    currency: Currency = "cash"
    amount: Decimal
    in_stock: bool = True
    source: str | None = "manual"
