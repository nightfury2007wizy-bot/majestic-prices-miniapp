from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from .. import crud, schemas
from ..compare import ComparisonInput, compare_prices
from ..deps import Session, TgUser

router = APIRouter(prefix="/compare", tags=["compare"])


@router.get("/{item_id}", response_model=schemas.CompareResult)
async def compare_item(
    item_id: int,
    session: Session,
    _: TgUser,
    currency: schemas.Currency = Query("cash"),
) -> schemas.CompareResult:
    item, rows = await crud.compare_item_across_servers(session, item_id, currency=currency)
    if item is None:
        raise HTTPException(status_code=404, detail="item not found")

    inputs = [ComparisonInput(key=str(price.id), amount=price.amount) for _s, _sh, price in rows]
    comparisons = {c.key: c for c in compare_prices(inputs)}

    compare_rows: list[schemas.CompareRow] = []
    for server, shop, price in rows:
        c = comparisons[str(price.id)]
        compare_rows.append(
            schemas.CompareRow(
                server=schemas.ServerOut.model_validate(server),
                shop=schemas.ShopOut.model_validate(shop),
                price=schemas.PriceOut.model_validate(price),
                diff_abs=c.diff_abs,
                diff_pct=c.diff_pct,
                is_min=c.is_min,
                is_max=c.is_max,
            )
        )

    return schemas.CompareResult(
        item=schemas.ItemOut.model_validate(item),
        currency=currency,
        rows=compare_rows,
    )
