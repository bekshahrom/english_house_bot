"""Санҷиши сатҳ (A1–C2): 18 савол, бе ҷавоби фаврӣ. Ҳолат дар callback_data (маска) нигоҳ дошта мешавад."""
import html
import math

from aiogram import F, Router
from aiogram.types import CallbackQuery

import config
from database import models
from keyboards import menus
from keyboards.menus import ikb
from locales import tg
from services import content
from utils import safe_edit

router = Router()


def _render(idx: int, mask: int):
    q = content.PLACEMENT[idx]
    text = tg.PL_Q.format(i=idx + 1, n=len(content.PLACEMENT), q=html.escape(q["q"]))
    rows = [[(opt, f"pl:{idx}:{c}:{mask}")] for c, opt in enumerate(q["options"])]
    rows.append([(tg.BTN_DONT_KNOW, f"pl:{idx}:9:{mask}")])
    return text, ikb(rows)


def _level_from_mask(mask: int) -> str:
    totals: dict[str, int] = {}
    right: dict[str, int] = {}
    for i, q in enumerate(content.PLACEMENT):
        lv = q["level"]
        totals[lv] = totals.get(lv, 0) + 1
        if (mask >> i) & 1:
            right[lv] = right.get(lv, 0) + 1
    level = "A1"
    for lv in config.LEVELS:
        need = math.ceil(totals.get(lv, 0) * 0.6)
        if totals.get(lv) and right.get(lv, 0) >= need:
            level = lv
        else:
            break
    return level


@router.callback_query(F.data.startswith("pl:"))
async def placement(cb: CallbackQuery):
    if not content.PLACEMENT:
        await cb.answer(tg.NOT_FOUND, show_alert=True)
        return
    parts = cb.data.split(":")
    if parts[1] == "start":
        text, kb = _render(0, 0)
        await safe_edit(cb.message, text, kb)
        await cb.answer()
        return

    idx, choice, mask = int(parts[1]), int(parts[2]), int(parts[3])
    if idx >= len(content.PLACEMENT):
        await cb.answer()
        return
    if choice == content.PLACEMENT[idx]["answer"]:
        mask |= 1 << idx
    nxt = idx + 1
    if nxt < len(content.PLACEMENT):
        text, kb = _render(nxt, mask)
        await safe_edit(cb.message, text, kb)
        await cb.answer()
        return

    level = _level_from_mask(mask)
    uid = cb.from_user.id
    await models.set_level(uid, level)
    await models.add_xp(uid, 20)
    text = tg.PL_RESULT.format(
        score=bin(mask).count("1"), n=len(content.PLACEMENT),
        level=level, name=tg.LEVEL_NAMES[level],
    )
    await safe_edit(cb.message, text)
    await cb.message.answer(tg.MENU_HINT, reply_markup=menus.main_menu())
    await cb.answer()
