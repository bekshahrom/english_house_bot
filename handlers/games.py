"""Бозиҳои калимаҳо ва мусобиқа."""
import html
import random

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from database import models
from keyboards.menus import ikb
from locales import tg
from services import content
from utils import safe_edit

router = Router()
ROUNDS = 10


def _round_view(kind: str, rnd: int, score: int):
    words = content.WORDS
    widx = random.randrange(len(words))
    w = words[widx]
    # kind "e": англисӣ -> тоҷикӣ, kind "t": тоҷикӣ -> англисӣ
    ask_f, ans_f = ("en", "tg") if kind == "e" else ("tg", "en")
    pool = {x[ans_f] for i, x in enumerate(words) if i != widx and x[ans_f] != w[ans_f]}
    options = [(w[ans_f], 1)] + [(o, 0) for o in random.sample(sorted(pool), 3)]
    random.shuffle(options)
    tmpl = tg.G_ROUND_E if kind == "e" else tg.G_ROUND_T
    text = tmpl.format(r=rnd, n=ROUNDS, w=html.escape(w[ask_f]))
    rows = [[(opt, f"ga:{kind}:{rnd}:{score}:{flag}:{widx}")] for opt, flag in options]
    return text, ikb(rows)


@router.message(F.text == tg.BTN_GAMES)
async def games_menu(message: Message):
    kb = ikb([[(tg.BTN_G_ET, "gs:e")], [(tg.BTN_G_TE, "gs:t")], [(tg.BTN_LEADERBOARD, "lb")]])
    await message.answer(tg.G_MENU, reply_markup=kb)


@router.callback_query(F.data.startswith("gs:"))
async def game_start(cb: CallbackQuery):
    kind = cb.data.split(":")[1]
    if kind not in ("e", "t") or len(content.WORDS) < 5:
        await cb.answer(tg.G_NOT_ENOUGH, show_alert=True)
        return
    text, kb = _round_view(kind, 1, 0)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("ga:"))
async def game_answer(cb: CallbackQuery):
    _, kind, rnd, score, flag, widx = cb.data.split(":")
    rnd, score, flag, widx = int(rnd), int(score), int(flag), int(widx)
    if kind not in ("e", "t") or widx >= len(content.WORDS):
        await cb.answer()
        return
    w = content.WORDS[widx]
    score += flag
    head = (tg.G_ROUND_E if kind == "e" else tg.G_ROUND_T).format(
        r=rnd, n=ROUNDS, w=html.escape(w["en"] if kind == "e" else w["tg"])
    )
    result = tg.G_RIGHT if flag else tg.G_WRONG.format(en=html.escape(w["en"]), tg=html.escape(w["tg"]))
    if rnd < ROUNDS:
        kb = ikb([[(tg.BTN_NEXT, f"gn:{kind}:{rnd + 1}:{score}")]])
    else:
        kb = ikb([[(tg.BTN_FINISH, f"gf:{kind}:{score}")]])
    await safe_edit(cb.message, head + "\n\n" + result, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("gn:"))
async def game_next(cb: CallbackQuery):
    _, kind, rnd, score = cb.data.split(":")
    if kind not in ("e", "t"):
        await cb.answer()
        return
    text, kb = _round_view(kind, int(rnd), int(score))
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("gf:"))
async def game_finish(cb: CallbackQuery):
    _, kind, score = cb.data.split(":")
    score = max(0, min(int(score), ROUNDS))
    xp = score * 3
    await models.add_xp(cb.from_user.id, xp)
    kb = ikb([[(tg.BTN_AGAIN, f"gs:{kind}")], [(tg.BTN_LEADERBOARD, "lb")]])
    await safe_edit(cb.message, tg.G_RESULT.format(score=score, n=ROUNDS, xp=xp), kb)
    await cb.answer()
