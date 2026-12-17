"""Файли асосӣ: ботро ба кор меандозад."""
import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

import config
from database import db
from handlers import courses, exercises, games, lessons, library, placement, progress, start, tutor, vocab
from middlewares.user import MenuResetMiddleware, UserMiddleware
from services import content, reminders


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp.message.filter(F.chat.type == "private")
    dp.update.outer_middleware(UserMiddleware())
    dp.message.outer_middleware(MenuResetMiddleware())
    # Тартиб муҳим аст: start (fallback) охирин мешавад
    for r in (placement, lessons, exercises, vocab, games, tutor, progress, library, courses, start):
        dp.include_router(r.router)
    return dp


async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if not config.BOT_TOKEN:
        raise SystemExit("❌ BOT_TOKEN дар файли .env нест. Файли .env.example-ро ба .env нусха кунед ва токенро гузоред.")

    await db.init()
    content.load()
    logging.info("Мундариҷа: %d дарс/мавзӯъ, %d калима", len(content.ITEMS), len(content.WORDS))

    bot = Bot(config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher()
    await bot.set_my_commands([
        BotCommand(command="start", description="Оғоз"),
        BotCommand(command="menu", description="Менюи асосӣ"),
        BotCommand(command="help", description="Роҳнамо"),
    ])
    scheduler = reminders.start(bot)
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
