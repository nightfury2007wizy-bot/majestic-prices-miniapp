from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from . import models


async def list_servers(session: AsyncSession) -> list[models.Server]:
    res = await session.execute(
        select(models.Server)
        .where(models.Server.is_active.is_(True))
        .order_by(models.Server.sort_order, models.Server.id)
    )
    return list(res.scalars().all())


async def list_shops_for_server(session: AsyncSession, server_id: int) -> list[models.Shop]:
    res = await session.execute(
        select(models.Shop)
        .where(models.Shop.server_id == server_id)
        .order_by(models.Shop.category, models.Shop.name)
    )
    return list(res.scalars().all())


async def list_current_prices_for_shop(
    session: AsyncSession, shop_id: int
) -> list[tuple[models.Price, models.Item]]:
    res = await session.execute(
        select(models.Price, models.Item)
        .join(models.Item, models.Item.id == models.Price.item_id)
        .where(and_(models.Price.shop_id == shop_id, models.Price.valid_to.is_(None)))
        .order_by(models.Item.name)
    )
    return [(row[0], row[1]) for row in res.all()]


async def search_items(
    session: AsyncSession,
    q: str,
    *,
    server_id: int | None = None,
    category: str | None = None,
    currency: str | None = None,
    min_amount: Decimal | None = None,
    max_amount: Decimal | None = None,
    in_stock_only: bool = False,
    limit: int = 200,
) -> list[tuple[models.Item, models.Shop, models.Server, models.Price]]:
    stmt = (
        select(models.Item, models.Shop, models.Server, models.Price)
        .join(models.Price, models.Price.item_id == models.Item.id)
        .join(models.Shop, models.Shop.id == models.Price.shop_id)
        .join(models.Server, models.Server.id == models.Shop.server_id)
        .where(models.Price.valid_to.is_(None))
    )
    if q:
        like = f"%{q.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(models.Item.name).like(like),
                func.lower(models.Item.name_ru).like(like),
                func.lower(models.Item.slug).like(like),
            )
        )
    if server_id is not None:
        stmt = stmt.where(models.Server.id == server_id)
    if category:
        stmt = stmt.where(models.Shop.category == category)
    if currency:
        stmt = stmt.where(models.Price.currency == currency)
    if min_amount is not None:
        stmt = stmt.where(models.Price.amount >= min_amount)
    if max_amount is not None:
        stmt = stmt.where(models.Price.amount <= max_amount)
    if in_stock_only:
        stmt = stmt.where(models.Price.in_stock.is_(True))

    stmt = stmt.order_by(models.Item.name, models.Price.amount).limit(limit)
    res = await session.execute(stmt)
    return [(r[0], r[1], r[2], r[3]) for r in res.all()]


async def compare_item_across_servers(
    session: AsyncSession, item_id: int, currency: str = "cash"
) -> tuple[models.Item | None, list[tuple[models.Server, models.Shop, models.Price]]]:
    item = await session.get(models.Item, item_id)
    if item is None:
        return None, []

    stmt = (
        select(models.Server, models.Shop, models.Price)
        .join(models.Shop, models.Shop.server_id == models.Server.id)
        .join(models.Price, models.Price.shop_id == models.Shop.id)
        .where(
            and_(
                models.Price.item_id == item_id,
                models.Price.currency == currency,
                models.Price.valid_to.is_(None),
            )
        )
        .order_by(models.Price.amount)
    )
    res = await session.execute(stmt)
    rows = [(r[0], r[1], r[2]) for r in res.all()]
    return item, rows


async def upsert_price(
    session: AsyncSession,
    *,
    shop_id: int,
    item_id: int,
    currency: str,
    amount: Decimal,
    in_stock: bool = True,
    source: str | None = None,
) -> models.Price:
    """Close out any currently-valid price row for this (shop, item, currency)
    if the amount or stock state changed, then insert a new row."""

    current_stmt = select(models.Price).where(
        and_(
            models.Price.shop_id == shop_id,
            models.Price.item_id == item_id,
            models.Price.currency == currency,
            models.Price.valid_to.is_(None),
        )
    )
    current = (await session.execute(current_stmt)).scalar_one_or_none()
    now = datetime.now(UTC)

    if current is not None:
        if current.amount == amount and current.in_stock == in_stock:
            return current
        await session.execute(
            update(models.Price)
            .where(models.Price.id == current.id)
            .values(valid_to=now)
        )

    new_row = models.Price(
        shop_id=shop_id,
        item_id=item_id,
        currency=currency,
        amount=amount,
        in_stock=in_stock,
        source=source,
        valid_from=now,
    )
    session.add(new_row)
    await session.flush()
    return new_row


async def list_favorites(session: AsyncSession, user_id: int) -> list[models.Favorite]:
    res = await session.execute(
        select(models.Favorite)
        .where(models.Favorite.user_id == user_id)
        .options(selectinload(models.Favorite.item))
        .order_by(models.Favorite.created_at.desc())
    )
    return list(res.scalars().all())


async def add_favorite(
    session: AsyncSession, *, user_id: int, item_id: int, threshold: Decimal | None = None
) -> models.Favorite:
    existing = await session.execute(
        select(models.Favorite).where(
            and_(models.Favorite.user_id == user_id, models.Favorite.item_id == item_id)
        )
    )
    fav = existing.scalar_one_or_none()
    if fav is not None:
        fav.threshold = threshold
        await session.commit()
        return fav
    fav = models.Favorite(user_id=user_id, item_id=item_id, threshold=threshold)
    session.add(fav)
    await session.commit()
    await session.refresh(fav)
    return fav


async def remove_favorite(session: AsyncSession, *, user_id: int, item_id: int) -> bool:
    res = await session.execute(
        select(models.Favorite).where(
            and_(models.Favorite.user_id == user_id, models.Favorite.item_id == item_id)
        )
    )
    fav = res.scalar_one_or_none()
    if fav is None:
        return False
    await session.delete(fav)
    await session.commit()
    return True
