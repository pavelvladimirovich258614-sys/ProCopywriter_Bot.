"""
ProCopywriter AI - Топовый Telegram бот-копирайтер
Powered by Polza.ai API
"""
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

import config
from database import db
from services import polza_service
from utils import AccessMiddleware
from handlers import basic, admin, models, copywriting


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    logger.info("[STARTUP] Launching ProCopywriter AI bot...")

    # Инициализация БД
    await db.init_db()
    logger.info("[OK] Database initialized")

    # Загрузка доступных моделей
    try:
        models = await polza_service.fetch_available_models()
        logger.info(f"[OK] Loaded {len(models)} models from Polza.ai")
    except Exception as e:
        logger.warning(f"[WARNING] Failed to load models: {e}")

    # Информация о боте
    bot_info = await bot.get_me()
    logger.info(f"[OK] Bot @{bot_info.username} started successfully!")
    logger.info(f"[INFO] Super Admin ID: {config.ADMIN_ID}")


async def on_shutdown(bot: Bot):
    """Действия при остановке бота"""
    logger.info("[SHUTDOWN] Stopping bot...")
    await bot.session.close()


async def main():
    """Главная функция"""
    # Создание бота
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    # Создание диспетчера с хранилищем состояний
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Регистрация middleware для проверки доступа
    dp.message.middleware(AccessMiddleware())
    dp.callback_query.middleware(AccessMiddleware())

    # Регистрация роутеров
    dp.include_router(basic.router)
    dp.include_router(admin.router)
    dp.include_router(models.router)
    dp.include_router(copywriting.router)

    # Регистрация startup и shutdown хуков
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Запуск бота
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"[ERROR] Critical error: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("[STOPPED] Bot stopped by user")
    except Exception as e:
        logger.error(f"[ERROR] Unexpected error: {e}")
