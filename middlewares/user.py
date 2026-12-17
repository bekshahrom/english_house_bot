"""Middleware: сабти корбар, нав кардани серрӯзӣ ва тоза кардани ҳолат ҳангоми пахши меню."""
from aiogram import BaseMiddleware

import utils
from database import models
from keyboards.menus import MENU_TEXTS


class UserMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        tg_user = data.get("event_from_user")
        if tg_user and not tg_user.is_bot:
            user = await models.ensure_user(tg_user)
            if user["last_active"] != utils.today():
                await models.add_xp(tg_user.id, 0)  # серрӯзиро нав мекунад
                user = await models.get_user(tg_user.id)
            data["user"] = user
        return await handler(event, data)


class MenuResetMiddleware(BaseMiddleware):
    """Агар корбар дар вақти сӯҳбат бо AI тугмаи меню ё фармон пахш кунад, ҳолатро тоза мекунад."""

    async def __call__(self, handler, event, data):
        text = getattr(event, "text", None) or ""
        if text in MENU_TEXTS or text.startswith("/"):
            state = data.get("state")
            if state is not None:
                await state.clear()
            data["raw_state"] = None
        return await handler(event, data)
