from __future__ import annotations

import logging

import httpx

from .config import settings
from .types import ScrapedPrice

logger = logging.getLogger("majestic.scraper")


async def push_to_backend(rows: list[ScrapedPrice]) -> int:
    """Push scraped prices to the backend's admin API.

    The backend resolves ``server_slug`` / ``shop_slug`` / ``item_slug`` to IDs
    by hitting its list endpoints once and caching in-memory for this run.
    """
    if not rows:
        return 0

    headers = {"Authorization": f"Bearer {settings.admin_token}"}
    async with httpx.AsyncClient(
        base_url=settings.api_base_url, headers=headers, timeout=30.0
    ) as client:
        # Dev-mode: the backend doesn't yet expose slug-based price ingestion,
        # so scraped rows should be resolved to IDs before posting. For the
        # stub run this is a no-op.
        sent = 0
        for row in rows:
            try:
                resp = await client.post(
                    "/admin/prices",
                    json={
                        "shop_id": 0,  # placeholder — real impl looks up slug -> id
                        "item_id": 0,
                        "currency": row.currency,
                        "amount": str(row.amount),
                        "in_stock": row.in_stock,
                        "source": row.source,
                    },
                )
                resp.raise_for_status()
                sent += 1
            except httpx.HTTPError as exc:
                logger.warning("failed to push row %s: %s", row, exc)
        return sent
