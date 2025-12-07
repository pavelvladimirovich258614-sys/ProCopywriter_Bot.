"""
Базовые команды бота
"""
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from keyboards import get_main_menu, get_admin_menu
import config

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    welcome_text = f"""
👋 Привет, {message.from_user.first_name}!

Я <b>ProCopywriter AI</b> — твой персональный копирайтер-помощник.

Что я умею:
📝 Писать посты на любую тему
✨ Улучшать существующие тексты
🚀 Делать контент виральным
✅ Исправлять ошибки
✂️ Сокращать или расширять тексты
⚙️ Работать с разными AI моделями

Выбери нужное действие в меню ниже:
"""
    await message.answer(welcome_text, reply_markup=get_main_menu())


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = """
📚 <b>Помощь по боту ProCopywriter AI</b>

<b>Основные функции:</b>
📝 <b>Написать пост</b> - AI создаст пост на заданную тему
✨ <b>Улучшить текст</b> - улучшит структуру и стиль вашего текста
🚀 <b>Виральность</b> - добавит кликбейтные элементы и CTA
✅ <b>Исправить ошибки</b> - корректор орфографии и пунктуации
✂️ <b>Сократить/Расширить</b> - изменит объем текста

<b>Настройки:</b>
⚙️ <b>Выбрать модель</b> - переключение между AI моделями (GPT, Claude, Grok, Gemini)

<b>Админ-команды:</b> (только для супер-админа)
/admin - панель управления
/users - список пользователей
/add_user ID - добавить пользователя
/del_user ID - удалить пользователя

<b>Совет:</b> Для лучших результатов используйте четкие и подробные инструкции!
"""
    await message.answer(help_text, reply_markup=get_main_menu())


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Админ-панель (только для супер-админа)"""
    if message.from_user.id != config.ADMIN_ID:
        await message.answer("❌ Эта команда доступна только администратору.")
        return

    await message.answer(
        "🔐 <b>Админ-панель</b>\n\nВыберите действие:",
        reply_markup=get_admin_menu()
    )


@router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery):
    """Возврат в главное меню"""
    await callback.message.edit_text(
        "🏠 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=get_main_menu()
    )
    await callback.answer()
