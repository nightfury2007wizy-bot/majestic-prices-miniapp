"""Scraper source for https://fletcher-wiki.com/

Findings after hands-on investigation (2026-04):

fletcher-wiki.com is a fan wiki for Majestic RP. It contains:
  - Real server list (top monitoring bar): Orlando, Portland, Phoenix,
    Denver, Seattle, Detroit, San Francisco, Los Angeles.
  - A full item catalogue at ``/items`` (~1000+ items with RU name,
    numeric ID, weight, stack size, properties, buffs/debuffs, obtain
    methods).
  - Clothing / transport / case-rewards / raffles catalogues.

It **does not publish per-shop prices.** The ``По рынку`` filter on the
items page only toggles "tradable on market" visibility, not a price
value. The profit calculator at ``/profit`` is gated behind a user
account.

So this source is only useful as a *catalogue* source (servers + items),
not a *price* source. When wired up it would populate ``servers`` and
``items`` tables but leave ``prices`` empty until a real price feed is
connected.

Implementation notes for when you actually enable it:

  - The items list is exposed via a Next.js Server Action (POST
    ``/items`` with header ``next-action: 40aed5456e08b74635296c67258e12ae392d7a2d4b``
    and body ``[{"skip": "0", "limit": "16"}]``). The response is an
    encoded RSC stream, not plain JSON, so parsing it is brittle.
  - The robust path is to drive the page with Playwright, scroll through
    the pagination, and extract items from the DOM (cards at
    ``a[href^="/items/"]``).
  - For item detail (weights, properties, bafs) navigate to
    ``/items/{numeric_id}`` and read the list items under the detail
    card.

This stub returns an empty list so CI / docker compose still start
cleanly. Replace ``fetch_fletcher_wiki`` with the real implementation
when a price source is available and you want to cross-reference
catalogue entries.
"""
from __future__ import annotations

from ..types import ScrapedPrice


async def fetch_fletcher_wiki() -> list[ScrapedPrice]:
    """Return scraped prices from fletcher-wiki.com.

    Currently a stub: the wiki does not expose per-shop prices, so there
    is nothing to push. Returns an empty list so the pipeline keeps
    running.
    """
    return []
