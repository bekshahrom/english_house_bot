"""Курс: ҷояш омода аст, мундариҷа баъдтар илова мешавад."""
from aiogram import F, Router
from aiogram.types import Message

from locales import tg

router = Router()


@router.message(F.text == tg.BTN_COURSE)
async def course(message: Message):
    await message.answer(tg.COURSE_SOON)
