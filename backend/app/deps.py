from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from . import models
from .auth import InitDataError, TelegramUser, verify_init_data
from .config import settings
from .db import get_session

Session = Annotated[AsyncSession, Depends(get_session)]


async def current_telegram_user(
    x_telegram_init_data: Annotated[str | None, Header(alias="X-Telegram-Init-Data")] = None,
) -> TelegramUser:
    if not x_telegram_init_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Telegram-Init-Data header",
        )
    try:
        parsed = verify_init_data(
            x_telegram_init_data,
            settings.bot_token,
            max_age_seconds=settings.initdata_max_age_seconds,
        )
    except InitDataError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc
    if not parsed.user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="initData has no user"
        )
    return parsed.user


TgUser = Annotated[TelegramUser, Depends(current_telegram_user)]


async def ensure_db_user(session: Session, tg: TgUser) -> models.User:
    res = await session.execute(
        select(models.User).where(models.User.telegram_id == tg.id)
    )
    user = res.scalar_one_or_none()
    if user is None:
        user = models.User(
            telegram_id=tg.id,
            username=tg.username,
            first_name=tg.first_name,
            language_code=tg.language_code,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return user


DbUser = Annotated[models.User, Depends(ensure_db_user)]


async def require_admin(
    authorization: Annotated[str | None, Header()] = None,
) -> None:
    token = (authorization or "").removeprefix("Bearer ").strip()
    if not token or token not in settings.admin_tokens_set:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="admin only")
