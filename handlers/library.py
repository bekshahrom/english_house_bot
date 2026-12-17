"""Китобхонаи ройгон: PDF-ҳо аз content/books/."""
import html

from aiogram import F, Router
from aiogram.types import CallbackQuery, FSInputFile, Message

import config
from keyboards.menus import ikb
from locales import tg
from services import content

router = Router()


@router.message(F.text == tg.BTN_LIBRARY)
async def library(message: Message):
    if not content.BOOKS:
        await message.answer(tg.LIBRARY_EMPTY)
        return
    rows = [[(f"📘 {b['title']}", f"book:{i}")] for i, b in enumerate(content.BOOKS)]
    await message.answer(tg.LIBRARY_HEAD, reply_markup=ikb(rows))


@router.callback_query(F.data.startswith("book:"))
async def send_book(cb: CallbackQuery):
    idx = int(cb.data.split(":")[1])
    if idx >= len(content.BOOKS):
        await cb.answer()
        return
    book = content.BOOKS[idx]
    path = config.CONTENT_DIR / "books" / "files" / book["file"]
    if not path.exists():
        await cb.answer(tg.BOOK_MISSING, show_alert=True)
        return
    await cb.answer()
    await cb.message.answer_document(
        FSInputFile(path), caption=html.escape(book.get("description", ""))[:1000]
    )
