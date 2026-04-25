"""Helpers to push price-alert notifications via the bot.

Consumers (scraper, backend) call :func:`send_price_alert` after a price changes.
This module is intentionally simple — the backend tracks which favorites
should fire; this just performs the Bot API ``sendMessage`` call.
"""
from __future__ import annotations

import httpx

from .config import settings


async def send_price_alert(
    *,
    telegram_id: int,
    item_name: str,
    old_amount: float,
    new_amount: float,
    server_tag: str,
    currency: str,
) -> None:
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN is not configured")
    diff = new_amount - old_amount
    arrow = "⬇️" if diff < 0 else "⬆️"
    text = (
        f"{arrow} <b>{item_name}</b> — {server_tag}\n"
        f"Цена: <s>{old_amount:g}</s> → <b>{new_amount:g}</b> {currency}"
    )
    url = f"https://api.telegram.org/bot{settings.bot_token}/sendMessage"
    async with httpx.AsyncClient(timeout=10.0) as client:
        await client.post(
            url,
            json={
                "chat_id": telegram_id,
                "text": text,
                "parse_mode": "HTML",
            },
        )
