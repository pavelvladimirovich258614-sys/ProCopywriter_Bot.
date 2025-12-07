"""
Обработчики выбора AI моделей
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery
from keyboards import get_model_families_menu, get_models_menu, get_main_menu
from services import polza_service
from database import db
import config

router = Router()


@router.callback_query(F.data == "select_model")
async def select_model_family(callback: CallbackQuery):
    """Показать меню выбора семейства моделей"""
    current_model = await db.get_user_model(callback.from_user.id)
    model_short = current_model.split('/')[-1] if current_model else "не выбрана"

    await callback.message.edit_text(
        f"⚙️ <b>Выбор AI модели</b>\n\n"
        f"Текущая модель: <code>{model_short}</code>\n\n"
        f"Выберите семейство моделей:",
        reply_markup=get_model_families_menu()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("model_family:"))
async def show_models_in_family(callback: CallbackQuery):
    """Показать модели выбранного семейства"""
    family = callback.data.split(":")[1]

    if family not in config.MODEL_FAMILIES:
        await callback.answer("❌ Семейство моделей не найдено", show_alert=True)
        return

    # Получаем модели для этого семейства
    models = polza_service.get_models_by_family(family)

    if not models:
        # Если список моделей пуст, загружаем с API
        await polza_service.fetch_available_models()
        models = polza_service.get_models_by_family(family)

    if not models:
        await callback.answer(
            "❌ Модели не найдены. Используется модель по умолчанию.",
            show_alert=True
        )
        return

    family_name = config.MODEL_FAMILIES[family]["name"]

    await callback.message.edit_text(
        f"⚙️ <b>{family_name}</b>\n\n"
        f"Выберите конкретную модель:",
        reply_markup=get_models_menu(models, family)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("set_model:"))
async def set_user_model(callback: CallbackQuery):
    """Установить выбранную модель для пользователя"""
    model = callback.data.replace("set_model:", "")

    # Сохраняем выбор в БД
    await db.set_user_model(callback.from_user.id, model)

    model_short = model.split('/')[-1]

    await callback.message.edit_text(
        f"✅ <b>Модель изменена!</b>\n\n"
        f"Теперь используется: <code>{model_short}</code>\n\n"
        f"Все последующие запросы будут обрабатываться этой моделью.",
        reply_markup=get_main_menu()
    )
    await callback.answer("✅ Модель установлена!")
