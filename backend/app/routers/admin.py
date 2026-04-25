from __future__ import annotations

from fastapi import APIRouter, Depends, status

from .. import crud, schemas
from ..deps import Session, require_admin
from ..seed import seed_demo_data

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)],
)


@router.post("/prices", response_model=schemas.PriceOut, status_code=status.HTTP_201_CREATED)
async def set_price(body: schemas.AdminPriceIn, session: Session) -> schemas.PriceOut:
    row = await crud.upsert_price(
        session,
        shop_id=body.shop_id,
        item_id=body.item_id,
        currency=body.currency,
        amount=body.amount,
        in_stock=body.in_stock,
        source=body.source,
    )
    await session.commit()
    return schemas.PriceOut.model_validate(row)


@router.post("/seed", status_code=status.HTTP_202_ACCEPTED)
async def reseed(session: Session) -> dict[str, str]:
    await seed_demo_data(session, force=True)
    return {"status": "ok"}
