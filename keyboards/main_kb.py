"""
Клавиатуры для бота
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import config


def get_main_menu() -> InlineKeyboardMarkup:
    """Главное меню бота"""
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(text="📝 Написать пост", callback_data="write_post")
    )
    builder.row(
        InlineKeyboardButton(text="✨ Улучшить текст", callback_data="improve_text")
    )
    builder.row(
        InlineKeyboardButton(text="🚀 Виральность", callback_data="virality")
    )
    builder.row(
        InlineKeyboardButton(text="✅ Исправить ошибки", callback_data="fix_errors")
    )
    builder.row(
        InlineKeyboardButton(text="✂️ Сократить", callback_data="shorten"),
        InlineKeyboardButton(text="📈 Расширить", callback_data="expand")
    )
    builder.row(
        InlineKeyboardButton(text="⚙️ Выбрать модель", callback_data="select_model")
    )

    return builder.as_markup()


def get_model_families_menu() -> InlineKeyboardMarkup:
    """Меню выбора семейства моделей"""
    builder = InlineKeyboardBuilder()

    for family_key, family_data in config.MODEL_FAMILIES.items():
        builder.row(
            InlineKeyboardButton(
                text=family_data["name"],
                callback_data=f"model_family:{family_key}"
            )
        )

    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")
    )

    return builder.as_markup()


def get_models_menu(models: list, family: str) -> InlineKeyboardMarkup:
    """Меню выбора конкретной модели"""
    builder = InlineKeyboardBuilder()

    for model in models[:10]:  # Ограничиваем 10 моделями
        # Укороченное название для кнопки
        model_short = model.split('/')[-1] if '/' in model else model
        builder.row(
            InlineKeyboardButton(
                text=model_short[:40],  # Ограничиваем длину
                callback_data=f"set_model:{model}"
            )
        )

    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="select_model")
    )

    return builder.as_markup()


def get_publish_menu() -> InlineKeyboardMarkup:
    """Меню после генерации текста"""
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(text="📢 Опубликовать", callback_data="publish_to_channel")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Главное меню", callback_data="back_to_main")
    )

    return builder.as_markup()


def get_back_button() -> InlineKeyboardMarkup:
    """Простая кнопка "Назад" """
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="◀️ Главное меню", callback_data="back_to_main")
    )
    return builder.as_markup()


def get_admin_menu() -> InlineKeyboardMarkup:
    """Админ-панель"""
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(text="👥 Список пользователей", callback_data="admin_users")
    )
    builder.row(
        InlineKeyboardButton(text="➕ Добавить пользователя", callback_data="admin_add_user")
    )
    builder.row(
        InlineKeyboardButton(text="➖ Удалить пользователя", callback_data="admin_del_user")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Главное меню", callback_data="back_to_main")
    )

    return builder.as_markup()
