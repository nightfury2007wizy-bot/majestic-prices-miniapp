from __future__ import annotations

from collections.abc import Awaitable, Callable

from ..types import ScrapedPrice
from .fletcher_wiki import fetch_fletcher_wiki
from .stub import fetch_stub

# Registry mapping source id -> async fetch function returning ScrapedPrice rows.
# Add new sources here once the maintainer has confirmed the upstream URL and
# documented it in sources/<source>.py.
SOURCES: dict[str, Callable[[], Awaitable[list[ScrapedPrice]]]] = {
    "stub": fetch_stub,
    "fletcher_wiki": fetch_fletcher_wiki,
}
