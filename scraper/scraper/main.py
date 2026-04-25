"""Scraper entrypoint.

Runs once on startup and then on the schedule defined by ``SCRAPER_CRON``.
Each enabled source is fetched in parallel; the resulting rows are forwarded
to the backend's admin API.
"""
from __future__ import annotations

import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from .config import settings
from .pusher import push_to_backend
from .sources import SOURCES

logger = logging.getLogger("majestic.scraper")
logging.basicConfig(level=logging.INFO)


async def run_once() -> None:
    enabled = [s for s in settings.sources_list if s in SOURCES]
    if not enabled:
        logger.warning("No scraper sources enabled (SCRAPER_SOURCES=%s)", settings.scraper_sources)
        return

    logger.info("Running sources: %s", enabled)
    rows_lists = await asyncio.gather(
        *[SOURCES[s]() for s in enabled],
        return_exceptions=True,
    )

    flat = []
    for src, result in zip(enabled, rows_lists, strict=True):
        if isinstance(result, BaseException):
            logger.error("Source %s failed: %s", src, result)
            continue
        logger.info("Source %s produced %d rows", src, len(result))
        flat.extend(result)

    pushed = await push_to_backend(flat)
    logger.info("Pushed %d price rows to backend", pushed)


async def main() -> None:
    # Run once at startup so the backend has data as soon as possible.
    try:
        await run_once()
    except Exception:
        logger.exception("Initial scraper run failed")

    scheduler = AsyncIOScheduler()
    scheduler.add_job(run_once, CronTrigger.from_crontab(settings.scraper_cron))
    scheduler.start()
    logger.info("Scheduler started (cron=%s)", settings.scraper_cron)

    # Block forever.
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
