from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from .. import crud, schemas
from ..deps import DbUser, Session

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=list[schemas.FavoriteOut])
async def list_my_favorites(session: Session, user: DbUser) -> list[schemas.FavoriteOut]:
    rows = await crud.list_favorites(session, user.id)
    return [schemas.FavoriteOut.model_validate(r) for r in rows]


@router.post("", response_model=schemas.FavoriteOut, status_code=status.HTTP_201_CREATED)
async def add_my_favorite(
    body: schemas.FavoriteIn, session: Session, user: DbUser
) -> schemas.FavoriteOut:
    fav = await crud.add_favorite(
        session, user_id=user.id, item_id=body.item_id, threshold=body.threshold
    )
    return schemas.FavoriteOut.model_validate(fav)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_my_favorite(item_id: int, session: Session, user: DbUser) -> None:
    ok = await crud.remove_favorite(session, user_id=user.id, item_id=item_id)
    if not ok:
        raise HTTPException(status_code=404, detail="favorite not found")
