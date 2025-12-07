"""
Админские команды для управления пользователями
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from keyboards import get_admin_menu, get_back_button
import config

router = Router()


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Админ-панель"""
    if message.from_user.id != config.ADMIN_ID:
        await message.answer("⛔️ Эта команда доступна только администратору.")
        return

    await message.answer(
        "🔐 <b>Админ-панель</b>\n\n"
        "Управление пользователями с доступом к боту:",
        reply_markup=get_admin_menu()
    )


class AdminStates(StatesGroup):
    """Состояния для админских действий"""
    waiting_for_user_id_add = State()
    waiting_for_user_id_del = State()


@router.message(Command("users"))
async def cmd_users(message: Message):
    """Список всех пользователей"""
    if message.from_user.id != config.ADMIN_ID:
        await message.answer("❌ Эта команда доступна только администратору.")
        return

    users = await db.get_all_users()

    if not users:
        await message.answer("📝 Список пользователей пуст.")
        return

    text = "👥 <b>Список пользователей с доступом:</b>\n\n"

    for user in users:
        username = f"@{user['username']}" if user['username'] else "—"
        first_name = user['first_name'] or "—"
        is_admin = "👑 " if user['is_admin'] else ""
        model = user['selected_model'].split('/')[-1] if user['selected_model'] else "—"

        text += (
            f"{is_admin}<b>ID:</b> <code>{user['user_id']}</code>\n"
            f"<b>Имя:</b> {first_name}\n"
            f"<b>Username:</b> {username}\n"
            f"<b>Модель:</b> {model}\n"
            f"<b>Добавлен:</b> {user['created_at'][:10]}\n"
            f"{'─' * 30}\n"
        )

    await message.answer(text, reply_markup=get_back_button())


@router.callback_query(F.data == "admin_users")
async def admin_users_callback(callback: CallbackQuery):
    """Список пользователей через callback"""
    if callback.from_user.id != config.ADMIN_ID:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    users = await db.get_all_users()

    if not users:
        await callback.message.edit_text(
            "📝 Список пользователей пуст.",
            reply_markup=get_admin_menu()
        )
        await callback.answer()
        return

    text = "👥 <b>Список пользователей с доступом:</b>\n\n"

    for user in users:
        username = f"@{user['username']}" if user['username'] else "—"
        first_name = user['first_name'] or "—"
        is_admin = "👑 " if user['is_admin'] else ""
        model = user['selected_model'].split('/')[-1] if user['selected_model'] else "—"

        text += (
            f"{is_admin}<b>ID:</b> <code>{user['user_id']}</code>\n"
            f"<b>Имя:</b> {first_name}\n"
            f"<b>Username:</b> {username}\n"
            f"<b>Модель:</b> {model}\n\n"
        )

    await callback.message.edit_text(text, reply_markup=get_admin_menu())
    await callback.answer()


@router.message(Command("add_user"))
async def cmd_add_user(message: Message, state: FSMContext):
    """Добавить пользователя"""
    if message.from_user.id != config.ADMIN_ID:
        await message.answer("❌ Эта команда доступна только администратору.")
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "❌ Укажите Telegram ID пользователя.\n\n"
            "Пример: <code>/add_user 123456789</code>"
        )
        return

    try:
        user_id = int(args[1])
        await db.add_user(user_id)
        await message.answer(
            f"✅ Пользователь <code>{user_id}</code> добавлен в whitelist!"
        )
    except ValueError:
        await message.answer("❌ ID должен быть числом!")


@router.callback_query(F.data == "admin_add_user")
async def admin_add_user_callback(callback: CallbackQuery, state: FSMContext):
    """Добавить пользователя через callback"""
    if callback.from_user.id != config.ADMIN_ID:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    await callback.message.edit_text(
        "➕ <b>Добавить пользователя</b>\n\n"
        "Отправьте Telegram ID пользователя, которого хотите добавить.\n\n"
        "Пример: <code>123456789</code>",
        reply_markup=get_admin_menu()
    )
    await state.set_state(AdminStates.waiting_for_user_id_add)
    await callback.answer()


@router.message(AdminStates.waiting_for_user_id_add)
async def process_add_user(message: Message, state: FSMContext):
    """Обработка добавления пользователя"""
    try:
        user_id = int(message.text.strip())
        await db.add_user(user_id)
        await message.answer(
            f"✅ Пользователь <code>{user_id}</code> добавлен в whitelist!",
            reply_markup=get_admin_menu()
        )
    except ValueError:
        await message.answer(
            "❌ ID должен быть числом! Попробуйте еще раз:",
            reply_markup=get_admin_menu()
        )
        return

    await state.clear()


@router.message(Command("del_user"))
async def cmd_del_user(message: Message):
    """Удалить пользователя"""
    if message.from_user.id != config.ADMIN_ID:
        await message.answer("❌ Эта команда доступна только администратору.")
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "❌ Укажите Telegram ID пользователя.\n\n"
            "Пример: <code>/del_user 123456789</code>"
        )
        return

    try:
        user_id = int(args[1])

        if user_id == config.ADMIN_ID:
            await message.answer("❌ Нельзя удалить супер-администратора!")
            return

        success = await db.remove_user(user_id)
        if success:
            await message.answer(
                f"✅ Пользователь <code>{user_id}</code> удален из whitelist!"
            )
        else:
            await message.answer("❌ Не удалось удалить пользователя.")
    except ValueError:
        await message.answer("❌ ID должен быть числом!")


@router.callback_query(F.data == "admin_del_user")
async def admin_del_user_callback(callback: CallbackQuery, state: FSMContext):
    """Удалить пользователя через callback"""
    if callback.from_user.id != config.ADMIN_ID:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    await callback.message.edit_text(
        "➖ <b>Удалить пользователя</b>\n\n"
        "Отправьте Telegram ID пользователя, которого хотите удалить.\n\n"
        "Пример: <code>123456789</code>",
        reply_markup=get_admin_menu()
    )
    await state.set_state(AdminStates.waiting_for_user_id_del)
    await callback.answer()


@router.message(AdminStates.waiting_for_user_id_del)
async def process_del_user(message: Message, state: FSMContext):
    """Обработка удаления пользователя"""
    try:
        user_id = int(message.text.strip())

        if user_id == config.ADMIN_ID:
            await message.answer(
                "❌ Нельзя удалить супер-администратора!",
                reply_markup=get_admin_menu()
            )
            await state.clear()
            return

        success = await db.remove_user(user_id)
        if success:
            await message.answer(
                f"✅ Пользователь <code>{user_id}</code> удален из whitelist!",
                reply_markup=get_admin_menu()
            )
        else:
            await message.answer(
                "❌ Пользователь не найден в базе.",
                reply_markup=get_admin_menu()
            )
    except ValueError:
        await message.answer(
            "❌ ID должен быть числом! Попробуйте еще раз:",
            reply_markup=get_admin_menu()
        )
        return

    await state.clear()
