import logging
import asyncio
import aiosqlite
import html
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

import config
import database

logger = logging.getLogger(__name__)
router = Router()

class AdminStates(StatesGroup):
    waiting_for_prompt_text = State()
    waiting_for_broadcast_message = State()
    waiting_for_coins_recipient = State()
    waiting_for_coins_amount = State()
    waiting_for_design_name = State()
    waiting_for_design_prompt_prefix = State()
    waiting_for_design_frame = State()
    waiting_for_regen_comment = State()

def is_admin_user(user_id: int) -> bool:
    return user_id in config.ADMIN_USERS

def get_admin_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="📝 Редактировать промпты", callback_data="admin_prompts")],
        [InlineKeyboardButton(text="✉️ Сделать рассылку", callback_data="admin_broadcast")],
        [InlineKeyboardButton(text="🪙 Выдать монеты", callback_data="admin_add_coins")],
        [InlineKeyboardButton(text="🎨 Дизайны колод", callback_data="admin_designs")]
    ])

@router.message(Command("admin"))
@router.message(F.text == "⚙️ Панель администратора")
async def admin_menu_handler(message: Message):
    if not is_admin_user(message.from_user.id):
        await message.answer("Доступ запрещен. Вы не являетесь администратором.")
        return
        
    await message.answer(
        "⚙️ **Панель администратора бота «AI Таролог»**\n\n"
        "Выберите необходимое действие ниже:",
        reply_markup=get_admin_keyboard(),
        parse_mode="Markdown"
    )

@router.callback_query(F.data == "admin_stats")
async def admin_stats_callback(callback: CallbackQuery):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    stats = await database.get_stats()
    text = (
        f"📊 **Статистика Бота «AI Таролог»**\n\n"
        f"👥 Всего пользователей: **{stats['total_users']}**\n"
        f"🔮 Всего раскладов сделано: **{stats['total_layouts']}**\n"
        f"🪙 Общий баланс монет в системе: **{stats['total_coins']} 🪙**\n"
        f"👥 Приглашено друзей (рефералов): **{stats['total_referrals']}**"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="« Назад", callback_data="admin_menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")

@router.callback_query(F.data == "admin_menu")
async def admin_menu_callback(callback: CallbackQuery):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    await callback.message.edit_text(
        "⚙️ **Панель администратора бота «AI Таролог»**\n\n"
        "Выберите необходимое действие ниже:",
        reply_markup=get_admin_keyboard(),
        parse_mode="Markdown"
    )

@router.callback_query(F.data == "admin_prompts")
async def admin_prompts_callback(callback: CallbackQuery):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧠 Системная роль", callback_data="edit_pr_system_role")],
        [InlineKeyboardButton(text="🃏 Карта дня", callback_data="edit_pr_prompt_one_card")],
        [InlineKeyboardButton(text="🃏 Триплет (основной)", callback_data="edit_pr_prompt_triplet_main")],
        [InlineKeyboardButton(text="🃏 Триплет (будущее)", callback_data="edit_pr_prompt_triplet_future")],
        [InlineKeyboardButton(text="📅 Аркан Судьбы", callback_data="edit_pr_prompt_natal")],
        [InlineKeyboardButton(text="« Назад", callback_data="admin_menu")]
    ])
    
    await callback.message.edit_text(
        "📝 **Редактирование ИИ промптов**\n\n"
        "Выберите промпт, который хотите просмотреть или изменить:",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@router.callback_query(F.data.startswith("edit_pr_"))
async def edit_prompt_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    prompt_key = callback.data.replace("edit_pr_", "")
    current_val = await database.get_prompt(prompt_key)
    
    await state.set_state(AdminStates.waiting_for_prompt_text)
    await state.update_data(prompt_key=prompt_key)
    
    await callback.message.answer(
        f"📝 <b>Промпт: <code>{html.escape(prompt_key)}</code></b>\n\n"
        f"<b>Текущее значение:</b>\n<code>{html.escape(current_val)}</code>\n\n"
        f"Отправьте новое текстовое описание для этого промпта или введите <code>/cancel</code> для отмены:",
        parse_mode="HTML"
    )

@router.message(AdminStates.waiting_for_prompt_text)
async def new_prompt_text_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    text = message.text.strip()
    if text == "/cancel":
        await state.clear()
        await message.answer("Редактирование промпта отменено.", reply_markup=get_admin_keyboard())
        return
        
    state_data = await state.get_data()
    prompt_key = state_data.get("prompt_key")
    await state.clear()
    
    await database.update_prompt(prompt_key, text)
    await message.answer(
        f"✅ Промпт `{prompt_key}` успешно обновлен!",
        reply_markup=get_admin_keyboard()
    )

# Broadcast System
@router.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    await state.set_state(AdminStates.waiting_for_broadcast_message)
    await callback.message.answer(
        "✉️ **Создание рассылки**\n\n"
        "Отправьте сообщение (текст, можно с разметкой), которое будет отправлено всем пользователям бота.\n"
        "Для отмены отправьте `/cancel`."
    )

@router.message(AdminStates.waiting_for_broadcast_message)
async def broadcast_message_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    text = message.text.strip()
    if text == "/cancel":
        await state.clear()
        await message.answer("Рассылка отменена.", reply_markup=get_admin_keyboard())
        return
        
    await state.clear()
    await message.answer("⏳ Рассылка запущена. Это может занять некоторое время...")
    
    # Fetch all users
    users = []
    async with aiosqlite.connect(config.DB_FILE) as db:
        async with db.execute("SELECT telegram_id FROM users") as cursor:
            rows = await cursor.fetchall()
            users = [r[0] for r in rows]
            
    success_count = 0
    failed_count = 0
    
    bot = message.bot
    for uid in users:
        try:
            await bot.send_message(chat_id=uid, text=text, parse_mode="Markdown")
            success_count += 1
            await asyncio.sleep(0.05) # anti-flood limit protection
        except Exception as e:
            logger.error(f"Failed to send broadcast to {uid}: {e}")
            failed_count += 1
            
    await message.answer(
        f"✉️ **Рассылка завершена!**\n\n"
        f"✅ Успешно доставлено: **{success_count}**\n"
        f"❌ Ошибок отправки: **{failed_count}**",
        reply_markup=get_admin_keyboard()
    )

# Coin Management System
@router.callback_query(F.data == "admin_add_coins")
async def admin_add_coins_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    await state.set_state(AdminStates.waiting_for_coins_recipient)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="« Назад", callback_data="admin_menu")]
    ])
    await callback.message.answer(
        "🪙 **Выдача монет пользователю**\n\n"
        "Отправьте Telegram ID пользователя (число) или его юзернейм (например, @username):\n"
        "Для отмены введите `/cancel`.",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@router.message(AdminStates.waiting_for_coins_recipient)
async def coins_recipient_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    text = message.text.strip()
    if text == "/cancel":
        await state.clear()
        await message.answer("Выдача монет отменена.", reply_markup=get_admin_keyboard())
        return
        
    user = None
    if text.isdigit() or (text.startswith("-") and text[1:].isdigit()):
        try:
            tg_id = int(text)
            user = await database.get_user(tg_id)
        except Exception:
            pass
            
    if not user:
        user = await database.get_user_by_username(text)
        
    if not user:
        await message.answer(
            f"❌ Пользователь \"{text}\" не найден в базе данных.\n"
            f"Убедитесь, что он запускал бота, и отправьте ID или юзернейм повторно (или введите `/cancel`):"
        )
        return
        
    tg_id = user["telegram_id"]
    username = user["username"] or "Без имени"
    current_coins = user["coins"]
    
    await state.update_data(recipient_id=tg_id, recipient_name=username)
    await state.set_state(AdminStates.waiting_for_coins_amount)
    
    await message.answer(
        f"👤 **Пользователь найден!**\n"
        f"• **Имя/Юзернейм:** @{username}\n"
        f"• **Telegram ID:** `{tg_id}`\n"
        f"• **Текущий баланс:** {current_coins} 🪙\n\n"
        f"Отправьте количество монет, которое хотите добавить (например, `5` для начисления или `-3` для списания):"
    )

@router.message(AdminStates.waiting_for_coins_amount)
async def coins_amount_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    text = message.text.strip()
    if text == "/cancel":
        await state.clear()
        await message.answer("Выдача монет отменена.", reply_markup=get_admin_keyboard())
        return
        
    try:
        amount = int(text)
    except ValueError:
        await message.answer("❌ Пожалуйста, отправьте корректное целое число монет (или введите `/cancel` для отмены):")
        return
        
    state_data = await state.get_data()
    recipient_id = state_data.get("recipient_id")
    recipient_name = state_data.get("recipient_name")
    await state.clear()
    
    # Check and prevent balance from going below 0
    if amount < 0:
        current_user = await database.get_user(recipient_id)
        if current_user and current_user["coins"] + amount < 0:
            amount = -current_user["coins"]
            
    # Update coins in DB
    await database.add_coins(recipient_id, amount)
    
    updated_user = await database.get_user(recipient_id)
    new_balance = updated_user["coins"] if updated_user else 0
    
    action_text = "начислено" if amount >= 0 else "списано"
    abs_amount = abs(amount)
    
    await message.answer(
        f"✅ Успешно {action_text} **{abs_amount}** 🪙 пользователю @{recipient_name}!\n"
        f"• **Новый баланс:** {new_balance} 🪙",
        reply_markup=get_admin_keyboard()
    )
    
    try:
        bot = message.bot
        if amount > 0:
            await bot.send_message(
                chat_id=recipient_id,
                text=f"🪙 **Баланс пополнен!**\nАдминистратор начислил вам **+{amount}** монет.\n• Ваш новый баланс: **{new_balance}** 🪙"
            )
        elif amount < 0:
            await bot.send_message(
                chat_id=recipient_id,
                text=f"🪙 **Изменение баланса!**\nАдминистратор списал у вас **{abs_amount}** монет.\n• Ваш новый баланс: **{new_balance}** 🪙"
            )
    except Exception as e:
        logger.warning(f"Could not notify user {recipient_id} about coins update: {e}")

# --- Card Deck Designs Management ---

@router.callback_query(F.data == "admin_menu")
async def admin_menu_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
    await state.clear()
    await callback.message.edit_text(
        "⚙️ **Панель администратора бота «AI Таролог»**\n\n"
        "Выберите необходимое действие ниже:",
        reply_markup=get_admin_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data == "admin_designs")
async def admin_designs_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    import os
    designs_dir = '/home/Taro_bot/tma/images/designs'
    os.makedirs(designs_dir, exist_ok=True)
    designs = [d for d in os.listdir(designs_dir) if os.path.isdir(os.path.join(designs_dir, d))]
    
    msg = "🎨 **Управление дизайнами карт**\n\n"
    if designs:
        msg += "Доступные темы колод:\n"
        for d in designs:
            all_exist = all(os.path.exists(os.path.join(designs_dir, d, f"card_{i}.png")) for i in range(78))
            status = "✅ Готова" if all_exist else "⚠️ В процессе"
            msg += f"• `{d}` ({status})\n"
    else:
        msg += "Нет созданных тем колод. Используется стандартное эмодзи-оформление.\n"
        
    keyboard = [
        [InlineKeyboardButton(text="➕ Создать новый дизайн", callback_data="admin_create_design")],
        [InlineKeyboardButton(text="« Назад", callback_data="admin_menu")]
    ]
    
    await callback.message.edit_text(
        msg,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard),
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data == "admin_create_design")
async def admin_create_design_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        await callback.answer("Доступ запрещен.", show_alert=True)
        return
        
    await state.set_state(AdminStates.waiting_for_design_name)
    await callback.message.answer(
        "📝 **Создание нового дизайна**\n\n"
        "Введите название дизайна латиницей (без пробелов, только буквы и цифры, например: `gothic`, `cyberpunk`, `classic`):\n"
        "Для отмены отправьте `/cancel`."
    )
    await callback.answer()

@router.message(AdminStates.waiting_for_design_name)
async def design_name_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    name = message.text.strip().lower()
    if name == "/cancel":
        await state.clear()
        await message.answer("Создание отменено.", reply_markup=get_admin_keyboard())
        return
        
    if not name.isalnum():
        await message.answer("❌ Название должно состоять только из латинских букв и цифр. Пожалуйста, введите название снова:")
        return
        
    await state.update_data(design_name=name)
    await state.set_state(AdminStates.waiting_for_design_prompt_prefix)
    await message.answer(
        f"🎨 **Стиль дизайна: {name}**\n\n"
        "Теперь введите текстовое описание (промпт) стиля для ИИ. Этот текст будет добавляться ко всем картам.\n"
        "Рекомендуется вводить на английском языке.\n"
        "Пример:\n"
        "`gothic style tarot card, dark medieval fantasy art, hand-drawn illustration, highly detailed, gold accents, mystical atmosphere`\n\n"
        "Для отмены отправьте `/cancel`."
    )

@router.message(AdminStates.waiting_for_design_prompt_prefix)
async def design_prompt_prefix_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    prefix = message.text.strip()
    if prefix == "/cancel":
        await state.clear()
        await message.answer("Создание отменено.", reply_markup=get_admin_keyboard())
        return
        
    await state.update_data(prompt_prefix=prefix)
    await state.set_state(AdminStates.waiting_for_design_frame)
    await message.answer(
        "🖼️ **Шаблон рамки для карт**\n\n"
        "Отправьте изображение рамки (рекомендуется вертикальное изображение PNG с прозрачной областью по центру).\n"
        "Генерируемое ИИ изображение будет накладываться ПОД эту рамку.\n\n"
        "Для отмены отправьте `/cancel`."
    )

@router.message(AdminStates.waiting_for_design_frame, F.photo | F.document)
async def design_frame_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    import os
    photo = None
    if message.photo:
        photo = message.photo[-1]
    elif message.document and message.document.mime_type.startswith("image/"):
        photo = message.document
        
    if not photo:
        await message.answer("❌ Пожалуйста, отправьте изображение (как фото или файл):")
        return
        
    await message.answer("⏳ Загрузка рамки и подготовка к генерации колоды...")
    
    file_id = photo.file_id
    bot = message.bot
    file_info = await bot.get_file(file_id)
    
    data = await state.get_data()
    design_name = data.get("design_name")
    
    designs_dir = f'/home/Taro_bot/tma/images/designs/{design_name}'
    os.makedirs(designs_dir, exist_ok=True)
    
    frame_path = os.path.join(designs_dir, "frame.png")
    await bot.download_file(file_info.file_path, frame_path)
    
    # Scan the design directory for existing cards to resume generation
    card_index = 0
    while card_index < 78:
        dest_path = os.path.join(designs_dir, f"card_{card_index}.png")
        if not os.path.exists(dest_path):
            break
        card_index += 1
        
    if card_index > 0:
        await message.answer(f"ℹ️ Обнаружено {card_index} уже готовых карт. Продолжаем генерацию с карты {card_index}/77...")
        
    await state.update_data(card_index=card_index)
    await generate_next_card(message, state)

async def generate_next_card(message: Message, state: FSMContext):
    import os
    import aiohttp
    from io import BytesIO
    from PIL import Image
    from aiogram.types import FSInputFile
    from tarot_deck import TAROT_DECK
    import ai_client
    
    data = await state.get_data()
    card_index = data.get("card_index", 0)
    design_name = data.get("design_name")
    prompt_prefix = data.get("prompt_prefix")
    regen_comment = data.get("regen_comment")
    
    if card_index >= 78:
        await state.clear()
        await message.answer(
            f"🎉 **Генерация колоды «{design_name}» успешно завершена!**\n\n"
            f"Все 78 карт сохранены и доступны для выбора в Web App.",
            reply_markup=get_admin_keyboard()
        )
        return
        
    card_data = TAROT_DECK[card_index]
    name_ru = card_data["name_ru"]
    name_en = card_data["name_en"]
    desc = card_data["desc"]
    
    from safe_tarot_prompts import SAFE_TAROT_PROMPTS
    safe_desc = SAFE_TAROT_PROMPTS.get(card_index, desc)
    
    status_msg = await message.answer(
        f"⏳ **Генерируем карту {card_index}/77: {name_ru} ({name_en})**\n"
        f"Стиль: `{prompt_prefix}`\n"
        f"Пожалуйста, подождите (до 30 секунд)..."
    )
    
    prompt = f"{prompt_prefix}, tarot card of {name_en}, portraying {safe_desc}, mystical, symbolic art, highly detailed, portrait orientation"
    
    if regen_comment:
        prompt += f", {regen_comment}"
        await state.update_data(regen_comment=None)

    try:
        response = await ai_client.client.images.generate(
            model="gpt-image-2",
            prompt=prompt,
            n=1,
            size="1024x1024",
            quality="low"
        )
        image_url = response.data[0].url
        b64_data = getattr(response.data[0], "b64_json", None)
        
        if b64_data:
            import base64
            img_data = base64.b64decode(b64_data)
        elif image_url:
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as res:
                    if res.status != 200:
                        raise Exception(f"Не удалось скачать картинку (код {res.status})")
                    img_data = await res.read()
        else:
            raise Exception("API не вернуло ни URL, ни base64-данные изображения.")
                
        # Composite with PIL
        gen_img = Image.open(BytesIO(img_data)).convert("RGBA")
        
        designs_dir = f'/home/Taro_bot/tma/images/designs/{design_name}'
        frame_path = os.path.join(designs_dir, "frame.png")
        frame_img = Image.open(frame_path).convert("RGBA")
        
        # Auto-key center color if it is fully opaque (handles solid backgrounds)
        frame_w, frame_h = frame_img.size
        center_pixel = frame_img.getpixel((frame_w // 2, frame_h // 2))
        if center_pixel[3] == 255:
            from PIL import ImageDraw
            ImageDraw.floodfill(frame_img, (frame_w // 2, frame_h // 2), (0, 0, 0, 0), thresh=45)
        # Fallback if frame size is huge/weird
        if frame_w > 2000 or frame_h > 2000:
            ratio = min(1024 / frame_w, 1024 / frame_h)
            frame_w = int(frame_w * ratio)
            frame_h = int(frame_h * ratio)
            frame_img = frame_img.resize((frame_w, frame_h), Image.Resampling.LANCZOS)
            
        gen_img_resized = gen_img.resize((frame_w, frame_h), Image.Resampling.LANCZOS)
        
        combined_img = Image.new("RGBA", (frame_w, frame_h))
        combined_img.paste(gen_img_resized, (0, 0))
        combined_img.paste(frame_img, (0, 0), mask=frame_img)
        
        temp_path = os.path.join(designs_dir, "temp_card.png")
        combined_img.convert("RGB").save(temp_path, "PNG")
        
        preview_file = FSInputFile(temp_path)
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да, сохранить", callback_data=f"save_card:{card_index}")
            ],
            [
                InlineKeyboardButton(text="🔄 Перегенерировать", callback_data=f"regen_card:{card_index}"),
                InlineKeyboardButton(text="✏️ Уточнить промпт", callback_data=f"regen_card_with_comment:{card_index}")
            ],
            [
                InlineKeyboardButton(text="❌ Прервать создание", callback_data="cancel_deck_gen")
            ]
        ])
        
        await status_msg.delete()
        await message.answer_photo(
            photo=preview_file,
            caption=f"🔮 **Карта {card_index}: {name_ru}**\n\n"
                    f"Сохранить эту карту в колоду «{design_name}»?",
            reply_markup=keyboard,
            parse_mode="Markdown"
        )
        
    except Exception as e:
        logger.error(f"Error during card generation: {e}", exc_info=True)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="🔄 Повторить попытку", callback_data=f"regen_card:{card_index}"),
                InlineKeyboardButton(text="✏️ Уточнить промпт", callback_data=f"regen_card_with_comment:{card_index}")
            ],
            [InlineKeyboardButton(text="❌ Прервать создание", callback_data="cancel_deck_gen")]
        ])
        await status_msg.delete()
        await message.answer(
            f"❌ **Ошибка генерации карты:** {e}\n"
            f"Попробуйте заново или прервите создание.",
            reply_markup=keyboard
        )

@router.callback_query(F.data.startswith("save_card:"))
async def save_card_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        return
        
    card_index = int(callback.data.split(":")[1])
    data = await state.get_data()
    design_name = data.get("design_name")
    
    import os
    designs_dir = f'/home/Taro_bot/tma/images/designs/{design_name}'
    temp_path = os.path.join(designs_dir, "temp_card.png")
    dest_path = os.path.join(designs_dir, f"card_{card_index}.png")
    
    if os.path.exists(temp_path):
        if os.path.exists(dest_path):
            os.remove(dest_path)
        os.rename(temp_path, dest_path)
        
    card_index += 1
    await state.update_data(card_index=card_index)
    
    await callback.message.delete()
    await generate_next_card(callback.message, state)
    await callback.answer("Карта сохранена!")

@router.callback_query(F.data.startswith("regen_card:"))
async def regen_card_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        return
        
    card_index = int(callback.data.split(":")[1])
    await state.update_data(card_index=card_index)
    
    await callback.message.delete()
    await generate_next_card(callback.message, state)
    await callback.answer()

@router.callback_query(F.data.startswith("regen_card_with_comment:"))
async def regen_card_with_comment_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        return
        
    card_index = int(callback.data.split(":")[1])
    await state.update_data(card_index=card_index)
    await state.set_state(AdminStates.waiting_for_regen_comment)
    
    await callback.message.delete()
    await callback.message.answer(
        "✏️ **Уточнение промпта для перегенерации**\n\n"
        "Отправьте дополнительные детали на английском языке "
        "(например: `more red colors, cinematic lighting, without borders`).\n\n"
        "Этот комментарий применится *только к одной попытке* для текущей карты.\n"
        "Для отмены всего процесса создания колоды введите `/cancel`.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(AdminStates.waiting_for_regen_comment)
async def regen_comment_handler(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return
        
    text = message.text.strip()
    if text == "/cancel":
        await state.clear()
        await message.answer("❌ Генерация колоды прервана.", reply_markup=get_admin_keyboard())
        return
        
    await state.update_data(regen_comment=text)
    
    # Возвращаемся к генерации с обновленным state
    await generate_next_card(message, state)

@router.callback_query(F.data == "cancel_deck_gen")
async def cancel_deck_gen_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin_user(callback.from_user.id):
        return
        
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        "❌ Генерация колоды прервана.",
        reply_markup=get_admin_keyboard()
    )
    await callback.answer()
