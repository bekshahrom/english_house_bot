"""Машқҳо (тестҳо): ҳолат дар callback_data нигоҳ дошта мешавад, бинобар ин пас аз restart ҳам кор мекунад."""
import html

from aiogram import F, Router
from aiogram.types import CallbackQuery

from database import models
from keyboards.menus import ikb
from locales import tg
from services import content
from utils import safe_edit

router = Router()


def _question(key: str, i: int, score: int):
    quiz = content.ITEMS[key]["quiz"]
    q = quiz[i]
    text = tg.Q_HEADER.format(i=i + 1, n=len(quiz)) + "\n\n" + html.escape(q["q"])
    rows = [[(opt, f"qa:{key}:{i}:{c}:{score}")] for c, opt in enumerate(q["options"])]
    return text, ikb(rows)


@router.callback_query(F.data.startswith("qs:"))
async def quiz_start(cb: CallbackQuery):
    key = cb.data.split(":", 1)[1]
    item = content.ITEMS.get(key)
    if not item or not item.get("quiz"):
        await cb.answer(tg.NOT_FOUND, show_alert=True)
        return
    text, kb = _question(key, 0, 0)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("qa:"))
async def quiz_answer(cb: CallbackQuery):
    _, key, i, c, s = cb.data.split(":")
    i, c, s = int(i), int(c), int(s)
    item = content.ITEMS.get(key)
    if not item or i >= len(item["quiz"]):
        await cb.answer()
        return
    quiz = item["quiz"]
    q = quiz[i]
    ok = c == q["answer"]
    score = s + int(ok)
    text = tg.Q_HEADER.format(i=i + 1, n=len(quiz)) + "\n\n" + html.escape(q["q"]) + "\n\n"
    text += tg.Q_RIGHT if ok else tg.Q_WRONG.format(ans=html.escape(q["options"][q["answer"]]))
    if q.get("explain"):
        text += "\n💡 " + html.escape(q["explain"])
    if i + 1 < len(quiz):
        kb = ikb([[(tg.BTN_NEXT, f"qn:{key}:{i + 1}:{score}")]])
    else:
        kb = ikb([[(tg.BTN_FINISH, f"qf:{key}:{score}")]])
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("qn:"))
async def quiz_next(cb: CallbackQuery):
    _, key, i, s = cb.data.split(":")
    if key not in content.ITEMS or int(i) >= len(content.ITEMS[key]["quiz"]):
        await cb.answer()
        return
    text, kb = _question(key, int(i), int(s))
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("qf:"))
async def quiz_finish(cb: CallbackQuery):
    _, key, s = cb.data.split(":")
    item = content.ITEMS.get(key)
    if not item:
        await cb.answer()
        return
    n = len(item["quiz"])
    score = max(0, min(int(s), n))
    uid = cb.from_user.id
    prev = await models.get_result(uid, key)
    xp = score * 5 if prev is None else score
    if score == n and (prev is None or prev["best"] < n):
        xp += 10
    await models.save_result(uid, key, score, n)
    await models.add_xp(uid, xp)
    kind = "perfect" if score == n else "good" if score * 2 >= n else "try"
    text = tg.Q_RESULT.format(score=score, n=n, comment=tg.Q_COMMENTS[kind], xp=xp)
    kb = ikb([[(tg.BTN_AGAIN, f"qs:{key}")], [(tg.BTN_BACK, content.back_target(item))]])
    await safe_edit(cb.message, text, kb)
    await cb.answer()
