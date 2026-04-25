from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter, Query

from .. import crud, schemas
from ..deps import Session, TgUser

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=list[schemas.SearchHit])
async def search(
    session: Session,
    _: TgUser,
    q: str = Query("", description="Free-text query matched against item name / slug"),
    server_id: int | None = None,
    category: str | None = None,
    currency: str | None = None,
    min_amount: Decimal | None = None,
    max_amount: Decimal | None = None,
    in_stock_only: bool = False,
    limit: int = Query(200, ge=1, le=1000),
) -> list[schemas.SearchHit]:
    rows = await crud.search_items(
        session,
        q,
        server_id=server_id,
        category=category,
        currency=currency,
        min_amount=min_amount,
        max_amount=max_amount,
        in_stock_only=in_stock_only,
        limit=limit,
    )
    return [
        schemas.SearchHit(
            item=schemas.ItemOut.model_validate(item),
            shop=schemas.ShopOut.model_validate(shop),
            server=schemas.ServerOut.model_validate(server),
            price=schemas.PriceOut.model_validate(price),
        )
        for item, shop, server, price in rows
    ]
