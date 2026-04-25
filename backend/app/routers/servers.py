from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .. import crud, schemas
from ..deps import Session, TgUser

router = APIRouter(prefix="/servers", tags=["servers"])


@router.get("", response_model=list[schemas.ServerOut])
async def get_servers(session: Session, _: TgUser) -> list[schemas.ServerOut]:
    rows = await crud.list_servers(session)
    return [schemas.ServerOut.model_validate(r) for r in rows]


@router.get("/{server_id}/shops", response_model=list[schemas.ShopOut])
async def get_server_shops(server_id: int, session: Session, _: TgUser) -> list[schemas.ShopOut]:
    rows = await crud.list_shops_for_server(session, server_id)
    if not rows:
        # either empty server or doesn't exist — differentiate for 404 UX
        servers = await crud.list_servers(session)
        if not any(s.id == server_id for s in servers):
            raise HTTPException(status_code=404, detail="server not found")
    return [schemas.ShopOut.model_validate(r) for r in rows]
