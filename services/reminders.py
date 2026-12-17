"""Ёдоварии ҳаррӯза: ҳар соат месанҷад, кӣ имрӯз машқ накардааст."""
import asyncio
import html
import logging

from aiogram.exceptions import TelegramForbiddenError
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
import utils
from database import models
from locales import tg

log = logging.getLogger(__name__)


async def send_reminders(bot):
    today = utils.today()
    users = await models.users_to_remind(utils.current_hour(), today)
    for u in users:
        due = await models.count_due(u["id"])
        text = tg.REMINDER.format(name=html.escape(u["first_name"] or ""), due=due, streak=u["streak"])
        try:
            await bot.send_message(u["id"], text)
        except TelegramForbiddenError:
            await models.set_reminders(u["id"], on=False)
        except Exception:
            log.exception("Ёдоварӣ нарасид: %s", u["id"])
        await models.mark_reminded(u["id"], today)
        await asyncio.sleep(0.05)


def start(bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)
    scheduler.add_job(send_reminders, "cron", minute=0, args=[bot])
    scheduler.start()
    return scheduler
