"""Stub scraper source.

This source exists so the pipeline wiring (fetch → push to backend → schedule)
can be exercised end-to-end without yet committing to a specific public
upstream URL.

Replace with real sources by:

1. Creating a new module under ``scraper/sources/<source_id>.py`` that exposes
   an async ``fetch_<id>() -> list[ScrapedPrice]`` function.
2. Registering it in ``scraper/sources/__init__.py``.
3. Documenting the source URL and any rate-limit / ToS considerations at the
   top of the new module.
"""
from __future__ import annotations

from ..types import ScrapedPrice


async def fetch_stub() -> list[ScrapedPrice]:
    # Intentionally return zero rows — the backend already has a seed dataset
    # and we don't want to overwrite it with placeholder data by accident.
    return []


# Example skeleton for a real source (commented out intentionally):
#
# import httpx
# from bs4 import BeautifulSoup
#
# UPSTREAM = "https://example.majestic-rp.example/prices"
#
# async def fetch_example() -> list[ScrapedPrice]:
#     async with httpx.AsyncClient(timeout=30.0) as client:
#         resp = await client.get(UPSTREAM)
#         resp.raise_for_status()
#         soup = BeautifulSoup(resp.text, "html.parser")
#     rows: list[ScrapedPrice] = []
#     for node in soup.select("table.prices tr"):
#         # parse node -> server_slug, shop_slug, item_slug, amount, currency
#         ...
#     return rows


__all__ = ["fetch_stub"]
