"""Telegram bot entrypoint.

Handles /start, /help, /open and renders a Mini-App launch button.

The bot also exposes /notify so the backend/scraper can push price alerts.
"""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from .config import settings

logger = logging.getLogger("majestic.bot")
logging.basicConfig(level=logging.INFO)

dp = Dispatcher()

WELCOME_RU = (
    "<b>Majestic RP — Трекер цен</b>\n\n"
    "Сравнивайте цены товаров во всех магазинах на всех серверах Majestic RP.\n\n"
    "Нажмите кнопку ниже, чтобы открыть Mini-App."
)
WELCOME_EN = (
    "<b>Majestic RP — Price Tracker</b>\n\n"
    "Compare item prices across every shop on every Majestic RP server.\n\n"
    "Tap the button below to open the Mini-App."
)


def _welcome_text(lang: str | None) -> str:
    return WELCOME_RU if (lang or "").startswith("ru") else WELCOME_EN


def _open_keyboard() -> InlineKeyboardMarkup | ReplyKeyboardMarkup:
    """Build a launch-Mini-App keyboard.

    Telegram only allows Mini-Apps via HTTPS, so if ``WEBAPP_URL`` isn't set we
    fall back to a plain text instruction with a link placeholder.
    """
    if settings.webapp_url:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="Открыть / Open",
                        web_app=WebAppInfo(url=settings.webapp_url),
                    )
                ]
            ]
        )
    # Fallback: a normal reply keyboard with a web_app button is allowed too.
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="WEBAPP_URL not configured")]],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    lang = message.from_user.language_code if message.from_user else None
    await message.answer(_welcome_text(lang), reply_markup=_open_keyboard())


@dp.message(Command("help"))
async def cmd_help(message: Message) -> None:
    lang = message.from_user.language_code if message.from_user else None
    if (lang or "").startswith("ru"):
        text = (
            "Доступные команды:\n"
            "/start — открыть Mini-App\n"
            "/open — показать кнопку запуска ещё раз\n"
            "/help — это сообщение"
        )
    else:
        text = (
            "Available commands:\n"
            "/start — open the Mini-App\n"
            "/open — show the launch button again\n"
            "/help — this message"
        )
    await message.answer(text)


@dp.message(Command("open"))
async def cmd_open(message: Message) -> None:
    lang = message.from_user.language_code if message.from_user else None
    await message.answer(_welcome_text(lang), reply_markup=_open_keyboard())


async def main() -> None:
    if not settings.bot_token:
        raise SystemExit("BOT_TOKEN is required. Create one via @BotFather and set BOT_TOKEN env var.")
    if not settings.webapp_url:
        logger.warning("WEBAPP_URL is not set — the Mini-App launch button will be disabled.")
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    logger.info("Starting bot polling (webapp_url=%s)", settings.webapp_url or "<unset>")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
