from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

import pytest

from app.auth import InitDataError, verify_init_data

BOT_TOKEN = "123456:ABCDEFghijklmnopqrstuvwxyz"


def _make_init_data(
    *,
    bot_token: str = BOT_TOKEN,
    auth_date: int | None = None,
    user: dict | None = None,
) -> str:
    auth_date = auth_date if auth_date is not None else int(time.time())
    user = user or {"id": 42, "username": "tester", "first_name": "T", "language_code": "ru"}
    fields = {
        "auth_date": str(auth_date),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": json.dumps(user, separators=(",", ":"), ensure_ascii=False),
    }
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    sig = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
    fields["hash"] = sig
    return urlencode(fields)


def test_verify_ok():
    data = _make_init_data()
    parsed = verify_init_data(data, BOT_TOKEN)
    assert parsed.user is not None
    assert parsed.user.id == 42
    assert parsed.user.username == "tester"


def test_verify_bad_hash():
    data = _make_init_data()
    # Flip one hex char in the signature.
    mangled = data.replace("hash=", "hash=0", 1)
    with pytest.raises(InitDataError):
        verify_init_data(mangled, BOT_TOKEN)


def test_verify_wrong_token():
    data = _make_init_data()
    with pytest.raises(InitDataError):
        verify_init_data(data, "999999:SOMETHING_ELSE")


def test_verify_expired():
    data = _make_init_data(auth_date=int(time.time()) - 10_000)
    with pytest.raises(InitDataError):
        verify_init_data(data, BOT_TOKEN, max_age_seconds=1_000)


def test_verify_empty():
    with pytest.raises(InitDataError):
        verify_init_data("", BOT_TOKEN)


def test_verify_missing_hash():
    data = urlencode({"auth_date": str(int(time.time())), "user": json.dumps({"id": 1})})
    with pytest.raises(InitDataError):
        verify_init_data(data, BOT_TOKEN)
