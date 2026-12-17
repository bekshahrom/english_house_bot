"""Тугмаҳои бот."""
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

import config
from locales import tg

MENU_ROWS = [
    [tg.BTN_LESSONS, tg.BTN_VOCAB],
    [tg.BTN_GRAMMAR, tg.BTN_SPEAKING],
    [tg.BTN_PRONUNCIATION, tg.BTN_LISTENING],
    [tg.BTN_READING, tg.BTN_WRITING],
    [tg.BTN_PHRASES, tg.BTN_WORKTRAVEL],
    [tg.BTN_GAMES, tg.BTN_TUTOR],
    [tg.BTN_PROGRESS, tg.BTN_LIBRARY],
    [tg.BTN_COURSE, tg.BTN_SETTINGS],
]
MENU_TEXTS = {b for row in MENU_ROWS for b in row} | {tg.BTN_HOME, tg.BTN_EXIT}


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t) for t in row] for row in MENU_ROWS],
        resize_keyboard=True,
    )


def chat_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=tg.BTN_EXIT)]], resize_keyboard=True
    )


def ikb(rows) -> InlineKeyboardMarkup:
    """rows: [[(матн, callback_data), ...], ...]"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows
        ]
    )


def level_kb(prefix: str, current: str | None = None, extra=None) -> InlineKeyboardMarkup:
    buttons = [
        (f"{'🎯 ' if lv == current else ''}{lv} · {tg.LEVEL_NAMES[lv]}", f"{prefix}:{lv}")
        for lv in config.LEVELS
    ]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    if extra:
        rows.extend(extra)
    return ikb(rows)
