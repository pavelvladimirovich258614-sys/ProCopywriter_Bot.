"""
Обработчики функций копирайтинга
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from keyboards import get_main_menu, get_publish_menu, get_back_button
from services import polza_service
from database import db

router = Router()


class CopywritingStates(StatesGroup):
    """Состояния для копирайтинга"""
    waiting_for_topic = State()
    waiting_for_text_improve = State()
    waiting_for_text_viral = State()
    waiting_for_text_fix = State()
    waiting_for_text_shorten = State()
    waiting_for_text_expand = State()
    waiting_for_channel_id = State()


# Хранилище последнего сгенерированного текста
last_generated = {}


def clean_markdown(text: str) -> str:
    """Очистка от Markdown символов на случай, если AI их использовал"""
    import re
    # Заменяем **текст** на <b>текст</b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # Заменяем __текст__ на <b>текст</b>
    text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
    # Убираем оставшиеся одинарные звездочки и подчеркивания (если они не в парах)
    text = text.replace('*', '').replace('_', '')
    return text


@router.callback_query(F.data == "write_post")
async def write_post_start(callback: CallbackQuery, state: FSMContext):
    """Начало написания поста"""
    await callback.message.edit_text(
        "📝 <b>Написать пост</b>\n\n"
        "Отправьте тему или краткое описание поста, который вы хотите создать.\n\n"
        "Например:\n"
        "• Преимущества утренней зарядки\n"
        "• Новый iPhone 15 Pro\n"
        "• Как выбрать первый автомобиль",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_topic)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_topic)
async def process_write_post(message: Message, state: FSMContext):
    """Обработка написания поста"""
    topic = message.text.strip()

    # Показываем индикатор печати
    await message.bot.send_chat_action(message.chat.id, "typing")

    # Получаем выбранную модель пользователя
    model = await db.get_user_model(message.from_user.id)

    # Генерируем пост
    result = await polza_service.write_post(topic, model)

    # Сохраняем в историю
    await db.add_to_history(
        message.from_user.id,
        "write_post",
        topic,
        result,
        model
    )

    # Очищаем от Markdown символов
    result = clean_markdown(result)

    # Сохраняем последний сгенерированный текст
    last_generated[message.from_user.id] = result

    await message.answer(
        result,
        reply_markup=get_publish_menu()
    )
    await state.clear()


@router.callback_query(F.data == "improve_text")
async def improve_text_start(callback: CallbackQuery, state: FSMContext):
    """Начало улучшения текста"""
    await callback.message.edit_text(
        "✨ <b>Улучшить текст</b>\n\n"
        "Отправьте текст, который нужно улучшить.\n\n"
        "Я улучшу:\n"
        "• Структуру и логику\n"
        "• Читаемость\n"
        "• Стилистику\n"
        "• Добавлю эмодзи",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_text_improve)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_text_improve)
async def process_improve_text(message: Message, state: FSMContext):
    """Обработка улучшения текста"""
    text = message.text.strip()
    await message.bot.send_chat_action(message.chat.id, "typing")

    model = await db.get_user_model(message.from_user.id)
    result = await polza_service.improve_text(text, model)

    # Очищаем от Markdown символов
    result = clean_markdown(result)

    await db.add_to_history(message.from_user.id, "improve_text", text, result, model)
    last_generated[message.from_user.id] = result

    await message.answer(
        result,
        reply_markup=get_publish_menu()
    )

    # Удаляем исходное сообщение пользователя
    try:
        await message.delete()
    except Exception:
        pass  # Игнорируем ошибку, если нет прав на удаление

    await state.clear()


@router.callback_query(F.data == "virality")
async def virality_start(callback: CallbackQuery, state: FSMContext):
    """Начало создания вирального контента"""
    await callback.message.edit_text(
        "🚀 <b>Виральность</b>\n\n"
        "Отправьте текст, который нужно сделать виральным.\n\n"
        "Я добавлю:\n"
        "• Кликбейтный заголовок\n"
        "• Эмоциональные триггеры\n"
        "• Больше эмодзи\n"
        "• Мощный призыв к действию",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_text_viral)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_text_viral)
async def process_virality(message: Message, state: FSMContext):
    """Обработка создания вирального контента"""
    text = message.text.strip()
    await message.bot.send_chat_action(message.chat.id, "typing")

    model = await db.get_user_model(message.from_user.id)
    result = await polza_service.make_viral(text, model)

    # Очищаем от Markdown символов
    result = clean_markdown(result)

    await db.add_to_history(message.from_user.id, "virality", text, result, model)
    last_generated[message.from_user.id] = result

    await message.answer(
        result,
        reply_markup=get_publish_menu()
    )

    # Удаляем исходное сообщение пользователя
    try:
        await message.delete()
    except Exception:
        pass  # Игнорируем ошибку, если нет прав на удаление

    await state.clear()


@router.callback_query(F.data == "fix_errors")
async def fix_errors_start(callback: CallbackQuery, state: FSMContext):
    """Начало исправления ошибок"""
    await callback.message.edit_text(
        "✅ <b>Исправить ошибки</b>\n\n"
        "Отправьте текст с ошибками.\n\n"
        "Я исправлю:\n"
        "• Орфографические ошибки\n"
        "• Пунктуацию\n"
        "• Грамматику",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_text_fix)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_text_fix)
async def process_fix_errors(message: Message, state: FSMContext):
    """Обработка исправления ошибок"""
    text = message.text.strip()
    await message.bot.send_chat_action(message.chat.id, "typing")

    model = await db.get_user_model(message.from_user.id)
    result = await polza_service.fix_errors(text, model)

    # Очищаем от Markdown символов
    result = clean_markdown(result)

    await db.add_to_history(message.from_user.id, "fix_errors", text, result, model)
    last_generated[message.from_user.id] = result

    await message.answer(
        result,
        reply_markup=get_publish_menu()
    )

    # Удаляем исходное сообщение пользователя
    try:
        await message.delete()
    except Exception:
        pass  # Игнорируем ошибку, если нет прав на удаление

    await state.clear()


@router.callback_query(F.data == "shorten")
async def shorten_start(callback: CallbackQuery, state: FSMContext):
    """Начало сокращения текста"""
    await callback.message.edit_text(
        "✂️ <b>Сократить текст</b>\n\n"
        "Отправьте текст, который нужно сократить.\n\n"
        "Я уберу воду и повторы, сохранив ключевые мысли.",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_text_shorten)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_text_shorten)
async def process_shorten(message: Message, state: FSMContext):
    """Обработка сокращения текста"""
    text = message.text.strip()
    await message.bot.send_chat_action(message.chat.id, "typing")

    model = await db.get_user_model(message.from_user.id)
    result = await polza_service.shorten_text(text, model)

    # Очищаем от Markdown символов
    result = clean_markdown(result)

    await db.add_to_history(message.from_user.id, "shorten", text, result, model)
    last_generated[message.from_user.id] = result

    await message.answer(
        result,
        reply_markup=get_publish_menu()
    )

    # Удаляем исходное сообщение пользователя
    try:
        await message.delete()
    except Exception:
        pass  # Игнорируем ошибку, если нет прав на удаление

    await state.clear()


@router.callback_query(F.data == "expand")
async def expand_start(callback: CallbackQuery, state: FSMContext):
    """Начало расширения текста"""
    await callback.message.edit_text(
        "📈 <b>Расширить текст</b>\n\n"
        "Отправьте текст, который нужно расширить.\n\n"
        "Я добавлю больше деталей и примеров.",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_text_expand)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_text_expand)
async def process_expand(message: Message, state: FSMContext):
    """Обработка расширения текста"""
    text = message.text.strip()
    await message.bot.send_chat_action(message.chat.id, "typing")

    model = await db.get_user_model(message.from_user.id)
    result = await polza_service.expand_text(text, model)

    # Очищаем от Markdown символов
    result = clean_markdown(result)

    await db.add_to_history(message.from_user.id, "expand", text, result, model)
    last_generated[message.from_user.id] = result

    await message.answer(
        result,
        reply_markup=get_publish_menu()
    )

    # Удаляем исходное сообщение пользователя
    try:
        await message.delete()
    except Exception:
        pass  # Игнорируем ошибку, если нет прав на удаление

    await state.clear()


@router.callback_query(F.data == "publish_to_channel")
async def publish_to_channel_start(callback: CallbackQuery, state: FSMContext):
    """Начало публикации в канал"""
    if callback.from_user.id not in last_generated:
        await callback.answer(
            "❌ Нет текста для публикации. Сгенерируйте текст сначала.",
            show_alert=True
        )
        return

    await callback.message.edit_text(
        "📢 <b>Публикация в канал</b>\n\n"
        "Отправьте ID канала или username канала (например: @myChannel или -1001234567890)\n\n"
        "⚠️ Бот должен быть администратором канала с правами на публикацию!",
        reply_markup=get_back_button()
    )
    await state.set_state(CopywritingStates.waiting_for_channel_id)
    await callback.answer()


@router.message(CopywritingStates.waiting_for_channel_id)
async def process_publish_to_channel(message: Message, state: FSMContext):
    """Обработка публикации в канал"""
    channel_id = message.text.strip()

    if message.from_user.id not in last_generated:
        await message.answer(
            "❌ Нет текста для публикации.",
            reply_markup=get_main_menu()
        )
        await state.clear()
        return

    text_to_publish = last_generated[message.from_user.id]

    try:
        # Публикуем в канал
        await message.bot.send_message(
            chat_id=channel_id,
            text=text_to_publish
        )

        await message.answer(
            "✅ <b>Опубликовано успешно!</b>\n\n"
            "Текст опубликован в канале.",
            reply_markup=get_main_menu()
        )
    except Exception as e:
        await message.answer(
            f"❌ <b>Ошибка публикации</b>\n\n"
            f"Не удалось опубликовать текст:\n"
            f"<code>{str(e)}</code>\n\n"
            f"Убедитесь, что:\n"
            f"• Бот добавлен в канал как администратор\n"
            f"• ID канала указан корректно\n"
            f"• У бота есть права на публикацию",
            reply_markup=get_main_menu()
        )

    await state.clear()
