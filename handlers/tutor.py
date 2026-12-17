"""Муаллими AI: савол, санҷиши ҷумла, тарҷума, гуфтор (ролевая сӯҳбат) ва навиштан."""
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

import config
import utils
from database import models
from keyboards import menus
from keyboards.menus import ikb
from locales import tg
from services import ai

router = Router()
STATELESS_MODES = {"check", "translate", "write"}  # таърихи сӯҳбат лозим нест


class AIState(StatesGroup):
    chat = State()


async def _respond(message: Message, uid: int, state: FSMContext, text: str):
    if not ai.is_configured():
        await message.answer(tg.AI_NOT_CONFIGURED)
        return
    day = utils.today()
    if await models.ai_count(uid, day) >= config.AI_DAILY_LIMIT:
        await message.answer(tg.AI_LIMIT.format(n=config.AI_DAILY_LIMIT))
        return

    data = await state.get_data()
    mode = data.get("mode", "ask")
    history = [] if mode in STATELESS_MODES else data.get("history", [])
    user = await models.get_user(uid)
    system = ai.build_system(mode, user["level"], data.get("scenario"), data.get("topic"))
    messages = history + [{"role": "user", "content": text}]

    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        reply = await ai.ask(system, messages)
    except ai.AIError:
        await message.answer(tg.AI_ERROR)
        return

    await models.ai_inc(uid, day)
    await models.add_xp(uid, 2)
    history = (messages + [{"role": "assistant", "content": reply}])[-10:]
    while history and history[0]["role"] != "user":
        history.pop(0)
    await state.update_data(history=history)
    await message.answer(reply, parse_mode=None)


# ---------- Менюҳо ----------
@router.message(F.text == tg.BTN_TUTOR)
async def tutor_menu(message: Message):
    kb = ikb([[(tg.AI_ASK, "ai:ask")], [(tg.AI_CHECK, "ai:check")], [(tg.AI_TRANSLATE, "ai:translate")]])
    await message.answer(tg.TUTOR_MENU, reply_markup=kb)


@router.message(F.text == tg.BTN_SPEAKING)
async def speaking_menu(message: Message):
    rows = [[(title, f"sp:{sid}")] for sid, (title, _) in ai.SCENARIOS.items()]
    await message.answer(tg.SPEAK_MENU, reply_markup=ikb(rows))


@router.message(F.text == tg.BTN_WRITING)
async def writing_menu(message: Message):
    rows = [[(title, f"wr:{tid}")] for tid, (title, _) in ai.WRITING_TOPICS.items()]
    await message.answer(tg.WRITE_MENU, reply_markup=ikb(rows))


# ---------- Оғози ҳолатҳо ----------
@router.callback_query(F.data.startswith("ai:"))
async def start_tutor(cb: CallbackQuery, state: FSMContext):
    mode = cb.data.split(":")[1]
    if mode not in tg.AI_INTRO:
        await cb.answer()
        return
    await state.set_state(AIState.chat)
    await state.set_data({"mode": mode, "history": []})
    await cb.message.answer(tg.AI_INTRO[mode], reply_markup=menus.chat_menu())
    await cb.answer()


@router.callback_query(F.data.startswith("sp:"))
async def start_speaking(cb: CallbackQuery, state: FSMContext):
    sid = cb.data.split(":")[1]
    if sid not in ai.SCENARIOS:
        await cb.answer()
        return
    await state.set_state(AIState.chat)
    await state.set_data({"mode": "speak", "scenario": sid, "history": []})
    await cb.message.answer(
        tg.SPEAK_INTRO.format(title=ai.SCENARIOS[sid][0]), reply_markup=menus.chat_menu()
    )
    await cb.answer()
    await _respond(cb.message, cb.from_user.id, state, ai.OPENING_PROMPT)


@router.callback_query(F.data.startswith("wr:"))
async def start_writing(cb: CallbackQuery, state: FSMContext):
    tid = cb.data.split(":")[1]
    if tid not in ai.WRITING_TOPICS:
        await cb.answer()
        return
    title, task = ai.WRITING_TOPICS[tid]
    await state.set_state(AIState.chat)
    await state.set_data({"mode": "write", "topic": tid, "history": []})
    await cb.message.answer(
        tg.WRITE_INTRO.format(title=title, task=task), reply_markup=menus.chat_menu()
    )
    await cb.answer()


# ---------- Сӯҳбат ----------
@router.message(F.text == tg.BTN_EXIT)
async def exit_chat(message: Message):
    await message.answer(tg.EXITED, reply_markup=menus.main_menu())


@router.message(AIState.chat, F.text)
async def chat(message: Message, state: FSMContext):
    await _respond(message, message.from_user.id, state, message.text[:1500])


@router.message(AIState.chat)
async def chat_non_text(message: Message):
    await message.answer(tg.AI_TEXT_ONLY)
