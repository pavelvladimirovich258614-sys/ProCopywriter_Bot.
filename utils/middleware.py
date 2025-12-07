"""
Middleware для проверки доступа пользователей
"""
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from database import db


class AccessMiddleware(BaseMiddleware):
    """
    Middleware для проверки whitelist пользователей
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Определяем user_id
        user_id = None
        if isinstance(event, Message):
            user_id = event.from_user.id
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id

        if user_id is None:
            return

        # Проверяем доступ
        has_access = await db.is_user_allowed(user_id)

        if not has_access:
            if isinstance(event, Message):
                await event.answer(
                    "❌ У вас нет доступа к этому боту.\n\n"
                    "Для получения доступа обратитесь к администратору."
                )
            elif isinstance(event, CallbackQuery):
                await event.answer("❌ Доступ запрещен", show_alert=True)
            return

        # Пользователь имеет доступ, продолжаем
        return await handler(event, data)
