from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ScrapedPrice:
    server_slug: str
    shop_slug: str
    item_slug: str
    currency: str
    amount: Decimal
    in_stock: bool = True
    source: str = "scraper"
