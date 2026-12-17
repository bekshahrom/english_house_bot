"""/start, хушомадед, интихоби сатҳ ва менюи асосӣ."""
import html

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

import config
from database import models
from keyboards import menus
from keyboards.menus import ikb
from locales import tg
from utils import safe_edit

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, user):
    name = html.escape(message.from_user.first_name or "")
    if not user["onboarded"]:
        kb = ikb([
            [(tg.BTN_PLACEMENT, "pl:start")],
            [(tg.BTN_PICK_LEVEL, "pick")],
            [(tg.BTN_FROM_ZERO, "setlvl:A1")],
        ])
        await message.answer(tg.WELCOME_NEW.format(name=name), reply_markup=kb)
    else:
        await message.answer(
            tg.WELCOME_BACK.format(name=name, level=user["level"]),
            reply_markup=menus.main_menu(),
        )


@router.message(Command("menu"))
@router.message(F.text == tg.BTN_HOME)
async def cmd_menu(message: Message):
    await message.answer(tg.MENU_HINT, reply_markup=menus.main_menu())


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(tg.HELP, reply_markup=menus.main_menu())


@router.callback_query(F.data == "pick")
async def pick_level(cb: CallbackQuery):
    await safe_edit(cb.message, tg.PICK_LEVEL, menus.level_kb("setlvl"))
    await cb.answer()


@router.callback_query(F.data.startswith("setlvl:"))
async def set_level(cb: CallbackQuery):
    level = cb.data.split(":")[1]
    if level not in config.LEVELS:
        await cb.answer()
        return
    await models.set_level(cb.from_user.id, level)
    await safe_edit(cb.message, tg.LEVEL_SET.format(level=level, name=tg.LEVEL_NAMES[level]))
    await cb.message.answer(tg.MENU_HINT, reply_markup=menus.main_menu())
    await cb.answer()


@router.message(F.text)
async def fallback(message: Message):
    await message.answer(tg.FALLBACK, reply_markup=menus.main_menu())
