"""Калимаҳо: ёд гирифтани калимаҳои нав ва такрори фосилавӣ."""
import html

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

import utils
from database import models
from keyboards.menus import ikb
from locales import tg
from services import content
from services import spaced_repetition as srs
from utils import safe_edit

router = Router()
NEW_PER_SESSION = 5


async def _menu_view(uid: int):
    due = await models.count_due(uid)
    total = await models.count_words(uid)
    rows = [[(tg.BTN_REVIEW.format(n=due), "vr")]]
    for t in content.TOPICS.values():
        rows.append([(f"{t['emoji']} {t['title']} · {t['level']}", f"vt:{t['id']}")])
    return tg.V_MENU.format(due=due, total=total), ikb(rows)


async def _card_view(uid: int):
    while True:
        rows = await models.due_words(uid, 1)
        if not rows:
            return tg.V_NO_DUE, ikb([[(tg.BTN_BACK, "vm")]])
        row = rows[0]
        w = content.WORD_BY_KEY.get(row["word_key"])
        if w is None:  # калима аз мундариҷа нест шудааст
            await models.delete_user_word(row["id"])
            continue
        text = tg.V_REVIEW_FRONT.format(en=html.escape(w["en"]))
        kb = ikb([
            [(tg.BTN_SHOW_ANSWER, f"vs:{row['id']}")],
            [(tg.BTN_SAY.format(w=w["en"]), f"say:{w['en']}")],
        ])
        return text, kb


@router.message(F.text == tg.BTN_VOCAB)
async def vocab_menu(message: Message):
    text, kb = await _menu_view(message.from_user.id)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "vm")
async def vocab_back(cb: CallbackQuery):
    text, kb = await _menu_view(cb.from_user.id)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("vt:"))
async def vocab_topic(cb: CallbackQuery):
    topic = content.TOPICS.get(cb.data.split(":", 1)[1])
    if not topic:
        await cb.answer(tg.NOT_FOUND, show_alert=True)
        return
    uid = cb.from_user.id
    known = await models.known_word_keys(uid)
    fresh = [w for w in topic["words"] if w["key"] not in known][:NEW_PER_SESSION]
    if not fresh:
        await safe_edit(cb.message, tg.V_TOPIC_DONE, ikb([[(tg.BTN_BACK, "vm")]]))
        await cb.answer()
        return
    await models.add_user_words(uid, [w["key"] for w in fresh])
    await models.add_xp(uid, len(fresh) * 2)
    text = tg.V_TOPIC_HEAD.format(emoji=topic["emoji"], title=topic["title"])
    text += "".join(
        tg.V_WORD_LINE.format(
            en=html.escape(w["en"]), tg=html.escape(w["tg"]),
            ex=html.escape(w["example"]), ex_tg=html.escape(w["example_tg"]),
        )
        for w in fresh
    )
    rows = [[(tg.BTN_SAY.format(w=w["en"]), f"say:{w['en']}") for w in fresh[i:i + 2]]
            for i in range(0, len(fresh), 2)]
    rows.append([(tg.BTN_REVIEW_NOW, "vr")])
    rows.append([(tg.BTN_BACK, "vm")])
    await safe_edit(cb.message, text, ikb(rows))
    await cb.answer()


@router.callback_query(F.data == "vr")
async def vocab_review(cb: CallbackQuery):
    text, kb = await _card_view(cb.from_user.id)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("vs:"))
async def vocab_show(cb: CallbackQuery):
    row = await models.get_user_word(int(cb.data.split(":")[1]))
    w = content.WORD_BY_KEY.get(row["word_key"]) if row else None
    if not row or row["user_id"] != cb.from_user.id or not w:
        await cb.answer()
        return
    uwid = row["id"]
    text = tg.V_ANSWER.format(
        en=html.escape(w["en"]), tg=html.escape(w["tg"]),
        ex=html.escape(w["example"]), ex_tg=html.escape(w["example_tg"]),
    )
    kb = ikb([
        [(tg.BTN_FORGOT, f"vq:{uwid}:1"), (tg.BTN_HARD, f"vq:{uwid}:3")],
        [(tg.BTN_KNEW, f"vq:{uwid}:5")],
        [(tg.BTN_SAY.format(w=w["en"]), f"say:{w['en']}")],
    ])
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("vq:"))
async def vocab_rate(cb: CallbackQuery):
    _, uwid, q = cb.data.split(":")
    row = await models.get_user_word(int(uwid))
    quality = int(q)
    if not row or row["user_id"] != cb.from_user.id or quality not in (1, 3, 5):
        await cb.answer()
        return
    ease, interval, reps = srs.review(row["ease"], row["interval"], row["reps"], quality)
    await models.update_user_word(row["id"], ease, interval, reps, utils.add_days(interval))
    await models.add_xp(cb.from_user.id, 1 if quality < 3 else 2)
    text, kb = await _card_view(cb.from_user.id)
    await safe_edit(cb.message, text, kb)
    await cb.answer()
