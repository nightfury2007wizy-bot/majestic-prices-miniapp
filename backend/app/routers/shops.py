from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .. import crud, schemas
from ..deps import Session, TgUser

router = APIRouter(prefix="/shops", tags=["shops"])


@router.get("/{shop_id}/prices", response_model=list[schemas.ShopPriceRow])
async def get_shop_prices(shop_id: int, session: Session, _: TgUser) -> list[schemas.ShopPriceRow]:
    rows = await crud.list_current_prices_for_shop(session, shop_id)
    if not rows:
        from .. import models
        shop = await session.get(models.Shop, shop_id)
        if shop is None:
            raise HTTPException(status_code=404, detail="shop not found")
    return [
        schemas.ShopPriceRow(
            item=schemas.ItemOut.model_validate(item),
            price=schemas.PriceOut.model_validate(price),
        )
        for price, item in rows
    ]
