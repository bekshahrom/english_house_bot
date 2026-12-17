"""Муҳаррики умумии мундариҷа: дарсҳо, грамматика, хондан, шунидан, талаффуз, ибораҳо, кор ва сафар."""
import config
from aiogram import F, Router
from aiogram.types import CallbackQuery, FSInputFile, Message

from database import models
from keyboards.menus import ikb, level_kb
from locales import tg
from services import content, tts
from utils import safe_edit

router = Router()

SECTION_BY_BUTTON = {
    tg.BTN_GRAMMAR: "grammar",
    tg.BTN_READING: "reading",
    tg.BTN_LISTENING: "listening",
    tg.BTN_PRONUNCIATION: "pronunciation",
    tg.BTN_PHRASES: "phrases",
    tg.BTN_WORKTRAVEL: "worktravel",
}


def render_item(item: dict, reveal: bool = False):
    hidden = bool(item.get("hide_text")) and not reveal
    parts = [f"{item.get('emoji', '📘')} <b>{item['title']}</b>"]
    if hidden:
        parts.append(tg.LISTEN_HINT)
    elif item.get("body"):
        parts.append(item["body"])
    if item.get("tricks") and not hidden:
        parts.append(tg.TRICKS_TITLE + "\n" + "\n".join(f"• {t}" for t in item["tricks"]))
    if item.get("examples") and not hidden:
        title = item.get("examples_title") or tg.EXAMPLES_TITLE
        lines = "\n".join(f"• <b>{e['en']}</b> — {e['tg']}" for e in item["examples"])
        parts.append(f"{title}\n{lines}")
    text = "\n\n".join(parts)

    key = item["key"]
    rows = []
    if item.get("audio_text"):
        rows.append([(tg.BTN_LISTEN, f"au:{key}")])
    words = item.get("audio_words") or []
    for i in range(0, len(words), 2):
        rows.append([(tg.BTN_SAY.format(w=w), f"say:{w}") for w in words[i:i + 2]])
    if hidden:
        rows.append([(tg.BTN_SHOW_TEXT, f"tr:{key}")])
    if item.get("quiz"):
        rows.append([(tg.BTN_QUIZ.format(n=len(item["quiz"])), f"qs:{key}")])
    rows.append([(tg.BTN_BACK, content.back_target(item))])
    return text, ikb(rows)


async def _items_kb(uid: int, items: list[dict], back: str | None = None):
    done = await models.done_keys(uid)
    rows = [[(("✅ " if it["key"] in done else "") + it["title"], f"item:{it['key']}")] for it in items]
    if back:
        rows.append([(tg.BTN_BACK, back)])
    return ikb(rows) if rows else None


async def _section_view(uid: int, section: str):
    items = content.items_for_section(section)
    text = tg.SECTION_HEAD[section]
    if not items:
        text += "\n\n" + tg.EMPTY_SECTION
    return text, await _items_kb(uid, items)


async def _level_view(uid: int, level: str):
    items = content.lessons_for_level(level)
    text = tg.LESSONS_LIST.format(level=level, name=tg.LEVEL_NAMES[level])
    if not items:
        text += "\n\n" + tg.EMPTY_SECTION
    return text, await _items_kb(uid, items, back="lvls")


# ---------- Менюҳо ----------
@router.message(F.text == tg.BTN_LESSONS)
async def lessons_menu(message: Message, user):
    await message.answer(tg.LESSONS_PICK_LEVEL, reply_markup=level_kb("lvl", user["level"]))


@router.callback_query(F.data == "lvls")
async def lessons_levels(cb: CallbackQuery, user):
    await safe_edit(cb.message, tg.LESSONS_PICK_LEVEL, level_kb("lvl", user["level"]))
    await cb.answer()


@router.callback_query(F.data.startswith("lvl:"))
async def lessons_level(cb: CallbackQuery):
    level = cb.data.split(":")[1]
    if level not in config.LEVELS:
        await cb.answer()
        return
    text, kb = await _level_view(cb.from_user.id, level)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.message(F.text.in_(set(SECTION_BY_BUTTON)))
async def section_menu(message: Message):
    text, kb = await _section_view(message.from_user.id, SECTION_BY_BUTTON[message.text])
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("sec:"))
async def section_back(cb: CallbackQuery):
    section = cb.data.split(":")[1]
    if section not in tg.SECTION_HEAD:
        await cb.answer()
        return
    text, kb = await _section_view(cb.from_user.id, section)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


# ---------- Дарс ----------
@router.callback_query(F.data.startswith("item:"))
async def show_item(cb: CallbackQuery):
    item = content.ITEMS.get(cb.data.split(":", 1)[1])
    if not item:
        await cb.answer(tg.NOT_FOUND, show_alert=True)
        return
    text, kb = render_item(item)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("tr:"))
async def show_transcript(cb: CallbackQuery):
    item = content.ITEMS.get(cb.data.split(":", 1)[1])
    if not item:
        await cb.answer(tg.NOT_FOUND, show_alert=True)
        return
    text, kb = render_item(item, reveal=True)
    await safe_edit(cb.message, text, kb)
    await cb.answer()


# ---------- Овоз ----------
async def _send_audio(message: Message, text: str):
    try:
        path = await tts.speak(text)
    except Exception:
        await message.answer(tg.TTS_ERROR)
        return
    await message.answer_audio(FSInputFile(path), title=text[:60], performer="English House")


@router.callback_query(F.data.startswith("au:"))
async def item_audio(cb: CallbackQuery):
    item = content.ITEMS.get(cb.data.split(":", 1)[1])
    await cb.answer()
    if item and item.get("audio_text"):
        await _send_audio(cb.message, item["audio_text"])


@router.callback_query(F.data.startswith("say:"))
async def say_word(cb: CallbackQuery):
    await cb.answer()
    await _send_audio(cb.message, cb.data.split(":", 1)[1])
