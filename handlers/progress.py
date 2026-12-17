"""Пешрафт, ҷадвали беҳтаринҳо ва танзимот."""
import html

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

import utils
from database import models
from keyboards.menus import ikb, level_kb
from locales import tg
from utils import safe_edit

router = Router()
HOURS = [8, 12, 18, 21]


@router.message(F.text == tg.BTN_PROGRESS)
async def progress(message: Message):
    uid = message.from_user.id
    u = await models.get_user(uid)
    streak = u["streak"] if u["last_active"] in (utils.today(), utils.yesterday()) else 0
    text = tg.PROGRESS.format(
        name=html.escape(u["first_name"] or ""),
        level=u["level"], lname=tg.LEVEL_NAMES[u["level"]],
        xp=u["xp"], streak=streak,
        words=await models.count_words(uid), due=await models.count_due(uid),
        done=await models.count_done(uid), rank=await models.user_rank(uid),
    )
    await message.answer(text, reply_markup=ikb([[(tg.BTN_LEADERBOARD, "lb")]]))


@router.callback_query(F.data == "lb")
async def leaderboard(cb: CallbackQuery):
    rows = await models.top_users(10)
    if not rows:
        text = tg.LEADERBOARD_HEAD + "\n\n" + tg.LEADERBOARD_EMPTY
    else:
        medals = ["🥇", "🥈", "🥉"]
        lines = [
            f"{medals[i] if i < 3 else str(i + 1) + '.'} {html.escape(r['first_name'] or '—')} — <b>{r['xp']}</b> XP"
            for i, r in enumerate(rows)
        ]
        text = tg.LEADERBOARD_HEAD + "\n\n" + "\n".join(lines)
    await cb.message.answer(text)
    await cb.answer()


# ---------- Танзимот ----------
async def _settings_view(uid: int):
    u = await models.get_user(uid)
    text = tg.SETTINGS.format(
        level=u["level"], rem=tg.REM_ON if u["reminders"] else tg.REM_OFF, hour=u["reminder_hour"]
    )
    kb = ikb([
        [(tg.BTN_ST_LEVEL, "st:level")],
        [(tg.BTN_ST_REM_ON if u["reminders"] else tg.BTN_ST_REM_OFF, "st:rem")],
        [(tg.BTN_ST_HOUR, "st:hour")],
    ])
    return text, kb


@router.message(F.text == tg.BTN_SETTINGS)
async def settings(message: Message):
    text, kb = await _settings_view(message.from_user.id)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "st:level")
async def st_level(cb: CallbackQuery, user):
    kb = level_kb("setlvl", user["level"], extra=[[(tg.BTN_PLACEMENT, "pl:start")]])
    await safe_edit(cb.message, tg.PICK_LEVEL, kb)
    await cb.answer()


@router.callback_query(F.data == "st:rem")
async def st_rem(cb: CallbackQuery):
    u = await models.get_user(cb.from_user.id)
    await models.set_reminders(cb.from_user.id, on=not u["reminders"])
    text, kb = await _settings_view(cb.from_user.id)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data == "st:hour")
async def st_hour(cb: CallbackQuery):
    kb = ikb([[(f"{h}:00", f"sh:{h}") for h in HOURS]])
    await safe_edit(cb.message, tg.HOUR_PICK, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("sh:"))
async def st_hour_set(cb: CallbackQuery):
    hour = int(cb.data.split(":")[1])
    if hour in HOURS:
        await models.set_reminders(cb.from_user.id, hour=hour)
    text, kb = await _settings_view(cb.from_user.id)
    await safe_edit(cb.message, text, kb)
    await cb.answer()
