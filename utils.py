"""Кумакчиён: вақт ва таҳрири бехатари паём."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram.exceptions import TelegramBadRequest

import config


def now() -> datetime:
    return datetime.now(ZoneInfo(config.TIMEZONE))


def today() -> str:
    return now().date().isoformat()


def yesterday() -> str:
    return (now().date() - timedelta(days=1)).isoformat()


def add_days(n: int) -> str:
    return (now().date() + timedelta(days=n)).isoformat()


def current_hour() -> int:
    return now().hour


async def safe_edit(message, text, reply_markup=None):
    """Паёмро таҳрир мекунад; агар матн тағйир накарда бошад, хато намедиҳад."""
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise
