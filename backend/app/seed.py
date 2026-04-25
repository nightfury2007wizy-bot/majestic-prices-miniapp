"""Demo seed data.

This module ships a realistic-but-fictional set of servers, shops and items so
the Mini-App is immediately demoable. Every assumption about Majestic RP's
server/shop/item catalogue is listed in the repository README and in this file
so a maintainer can correct or replace it.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from . import crud, models


@dataclass(frozen=True)
class SeedServer:
    slug: str
    name: str
    name_ru: str
    tag: str
    sort_order: int


@dataclass(frozen=True)
class SeedShop:
    server_slug: str
    slug: str
    name: str
    name_ru: str
    category: str


@dataclass(frozen=True)
class SeedItem:
    slug: str
    name: str
    name_ru: str
    category: str


@dataclass(frozen=True)
class SeedPrice:
    server_slug: str
    shop_slug: str
    item_slug: str
    amount: Decimal
    currency: str = "cash"


# NOTE: Server names mirror the public pattern "Server #N" used by Majestic RP.
# Replace / extend these as the maintainer confirms the real list.
SEED_SERVERS: list[SeedServer] = [
    SeedServer("srv1", "Server #1", "Сервер #1", "01", 1),
    SeedServer("srv2", "Server #2", "Сервер #2", "02", 2),
    SeedServer("srv3", "Server #3", "Сервер #3", "03", 3),
    SeedServer("srv4", "Server #4", "Сервер #4", "04", 4),
]

SHOP_BLUEPRINT: list[tuple[str, str, str, str]] = [
    # (slug, name, name_ru, category)
    ("247", "24/7", "24/7", "convenience"),
    ("clothing", "Clothing Store", "Магазин одежды", "clothing"),
    ("tools", "Tool Shop", "Магазин инструментов", "tools"),
    ("gas", "Gas Station", "АЗС", "gas"),
    ("ammunation", "Ammu-Nation", "Ammu-Nation", "weapons"),
    ("tuning", "Tuning Shop", "Тюнинг-шоп", "tuning"),
    ("barber", "Barbershop", "Барбершоп", "barber"),
    ("furniture", "Furniture", "Мебельный магазин", "furniture"),
    ("fishing", "Fishing Supplies", "Рыболовные товары", "fishing"),
]

SEED_ITEMS: list[SeedItem] = [
    SeedItem("water", "Water", "Вода", "convenience"),
    SeedItem("sandwich", "Sandwich", "Сэндвич", "convenience"),
    SeedItem("cola", "Cola", "Кола", "convenience"),
    SeedItem("tshirt", "T-Shirt", "Футболка", "clothing"),
    SeedItem("jeans", "Jeans", "Джинсы", "clothing"),
    SeedItem("sneakers", "Sneakers", "Кроссовки", "clothing"),
    SeedItem("hammer", "Hammer", "Молоток", "tools"),
    SeedItem("lockpick", "Lockpick", "Отмычка", "tools"),
    SeedItem("gas_canister", "Gas Canister", "Канистра", "tools"),
    SeedItem("petrol_95", "Petrol 95", "Бензин 95", "gas"),
    SeedItem("petrol_98", "Petrol 98", "Бензин 98", "gas"),
    SeedItem("diesel", "Diesel", "Дизель", "gas"),
    SeedItem("pistol_ammo", "Pistol Ammo (box)", "Патроны к пистолету", "weapons"),
    SeedItem("shotgun_ammo", "Shotgun Shells", "Дробовые патроны", "weapons"),
    SeedItem("body_armor", "Body Armor", "Бронежилет", "weapons"),
    SeedItem("tuning_sport", "Sport Engine", "Спорт-двигатель", "tuning"),
    SeedItem("tuning_brakes", "Sport Brakes", "Спорт-тормоза", "tuning"),
    SeedItem("haircut_short", "Short Haircut", "Короткая стрижка", "barber"),
    SeedItem("chair", "Chair", "Стул", "furniture"),
    SeedItem("sofa", "Sofa", "Диван", "furniture"),
    SeedItem("fishing_rod", "Fishing Rod", "Удочка", "fishing"),
    SeedItem("bait", "Bait", "Наживка", "fishing"),
]

# Base prices per item (cash). Each server applies a small multiplier so the
# compare view is meaningful.
BASE_PRICES: dict[str, Decimal] = {
    "water": Decimal("15"),
    "sandwich": Decimal("35"),
    "cola": Decimal("20"),
    "tshirt": Decimal("250"),
    "jeans": Decimal("500"),
    "sneakers": Decimal("800"),
    "hammer": Decimal("150"),
    "lockpick": Decimal("400"),
    "gas_canister": Decimal("180"),
    "petrol_95": Decimal("4.2"),
    "petrol_98": Decimal("5.1"),
    "diesel": Decimal("3.8"),
    "pistol_ammo": Decimal("600"),
    "shotgun_ammo": Decimal("900"),
    "body_armor": Decimal("3500"),
    "tuning_sport": Decimal("28000"),
    "tuning_brakes": Decimal("9500"),
    "haircut_short": Decimal("250"),
    "chair": Decimal("1200"),
    "sofa": Decimal("7500"),
    "fishing_rod": Decimal("1500"),
    "bait": Decimal("40"),
}

# Which shop sells which item.
ITEM_TO_SHOP: dict[str, str] = {
    "water": "247",
    "sandwich": "247",
    "cola": "247",
    "tshirt": "clothing",
    "jeans": "clothing",
    "sneakers": "clothing",
    "hammer": "tools",
    "lockpick": "tools",
    "gas_canister": "tools",
    "petrol_95": "gas",
    "petrol_98": "gas",
    "diesel": "gas",
    "pistol_ammo": "ammunation",
    "shotgun_ammo": "ammunation",
    "body_armor": "ammunation",
    "tuning_sport": "tuning",
    "tuning_brakes": "tuning",
    "haircut_short": "barber",
    "chair": "furniture",
    "sofa": "furniture",
    "fishing_rod": "fishing",
    "bait": "fishing",
}

# Per-server multiplier so prices differ across servers.
SERVER_MULTIPLIERS: dict[str, Decimal] = {
    "srv1": Decimal("1.00"),
    "srv2": Decimal("1.05"),
    "srv3": Decimal("0.95"),
    "srv4": Decimal("1.10"),
}


async def _count(session: AsyncSession, model: type) -> int:
    res = await session.execute(select(func.count()).select_from(model))
    return int(res.scalar_one())


async def seed_demo_data(session: AsyncSession, *, force: bool = False) -> None:
    """Populate the database with demo data.

    If ``force`` is False and any server already exists, this is a no-op.
    """
    existing = await _count(session, models.Server)
    if existing and not force:
        return

    if force:
        # Remove existing data so re-seeding yields a deterministic set.
        from sqlalchemy import delete
        for m in (models.Favorite, models.Price, models.Item, models.Shop, models.Server):
            await session.execute(delete(m))
        await session.commit()

    server_by_slug: dict[str, models.Server] = {}
    for s in SEED_SERVERS:
        srv_row = models.Server(
            slug=s.slug, name=s.name, name_ru=s.name_ru, tag=s.tag,
            sort_order=s.sort_order, is_active=True,
        )
        session.add(srv_row)
        server_by_slug[s.slug] = srv_row
    await session.flush()

    shop_by_key: dict[tuple[str, str], models.Shop] = {}
    for server in SEED_SERVERS:
        for slug, name, name_ru, category in SHOP_BLUEPRINT:
            shop_row = models.Shop(
                server_id=server_by_slug[server.slug].id,
                slug=slug,
                name=name,
                name_ru=name_ru,
                category=category,
            )
            session.add(shop_row)
            shop_by_key[(server.slug, slug)] = shop_row
    await session.flush()

    item_by_slug: dict[str, models.Item] = {}
    for item in SEED_ITEMS:
        item_row = models.Item(
            slug=item.slug, name=item.name, name_ru=item.name_ru, category=item.category
        )
        session.add(item_row)
        item_by_slug[item.slug] = item_row
    await session.flush()

    for item in SEED_ITEMS:
        base = BASE_PRICES[item.slug]
        shop_slug = ITEM_TO_SHOP[item.slug]
        for server in SEED_SERVERS:
            mult = SERVER_MULTIPLIERS[server.slug]
            amount = (base * mult).quantize(Decimal("0.01"))
            await crud.upsert_price(
                session,
                shop_id=shop_by_key[(server.slug, shop_slug)].id,
                item_id=item_by_slug[item.slug].id,
                currency="cash",
                amount=amount,
                in_stock=True,
                source="seed",
            )
    await session.commit()
