from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import Base, SessionLocal, engine
from .routers import admin, compare, favorites, search, servers, shops
from .seed import seed_demo_data

logger = logging.getLogger("majestic.backend")
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if settings.auto_seed:
        async with SessionLocal() as session:
            await seed_demo_data(session, force=False)
    yield


app = FastAPI(
    title="Majestic RP Prices API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(servers.router)
app.include_router(shops.router)
app.include_router(search.router)
app.include_router(compare.router)
app.include_router(favorites.router)
app.include_router(admin.router)
