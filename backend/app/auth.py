"""Telegram Web App ``initData`` HMAC verification.

Reference: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl


class InitDataError(ValueError):
    """Raised when the provided ``initData`` string is missing, malformed, or
    its HMAC signature does not match the bot token."""


@dataclass(frozen=True)
class TelegramUser:
    id: int
    username: str | None = None
    first_name: str | None = None
    language_code: str | None = None


@dataclass(frozen=True)
class InitData:
    user: TelegramUser | None
    auth_date: int
    query_id: str | None
    raw: dict[str, str]


def verify_init_data(
    init_data: str,
    bot_token: str,
    *,
    max_age_seconds: int = 86_400,
    now: float | None = None,
) -> InitData:
    """Validate a Telegram Mini-App ``initData`` query string.

    Returns the parsed :class:`InitData` on success, otherwise raises
    :class:`InitDataError`.
    """
    if not init_data:
        raise InitDataError("initData is empty")
    if not bot_token:
        raise InitDataError("bot token is not configured on the server")

    # Preserve duplicates and ordering so we can reconstruct the data_check_string.
    pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=False)
    data = dict(pairs)

    received_hash = data.pop("hash", None)
    if not received_hash:
        raise InitDataError("missing hash")

    # data_check_string: all fields except ``hash`` joined by \n, sorted by key.
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))

    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected, received_hash):
        raise InitDataError("hash mismatch")

    try:
        auth_date = int(data.get("auth_date", "0"))
    except ValueError as exc:
        raise InitDataError("invalid auth_date") from exc

    current = int(now if now is not None else time.time())
    if auth_date <= 0 or current - auth_date > max_age_seconds:
        raise InitDataError("auth_date expired")

    user: TelegramUser | None = None
    if raw_user := data.get("user"):
        try:
            u = json.loads(raw_user)
        except json.JSONDecodeError as exc:
            raise InitDataError("invalid user payload") from exc
        user = TelegramUser(
            id=int(u["id"]),
            username=u.get("username"),
            first_name=u.get("first_name"),
            language_code=u.get("language_code"),
        )

    return InitData(
        user=user,
        auth_date=auth_date,
        query_id=data.get("query_id"),
        raw=data,
    )
