import logging
import random
import re
from datetime import datetime

from aiogram import Router, F, Bot
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, WebAppInfo, PreCheckoutQuery, LabeledPrice
)
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

import config
import database
import tarot_deck
import ai_client

logger = logging.getLogger(__name__)
router = Router()

class Registration(StatesGroup):
    waiting_for_birth_date = State()
    waiting_for_question = State()

def calculate_destiny_card(birth_date_str: str) -> int:
    # birth_date_str format: DD.MM.YYYY
    digits = [int(c) for c in birth_date_str if c.isdigit()]
    total_sum = sum(digits)
    while total_sum > 22:
        total_sum = sum(int(c) for c in str(total_sum))
    return 0 if total_sum == 22 else total_sum

def get_main_menu_keyboard(user_id: int):
    is_admin = user_id in config.ADMIN_USERS
    
    # We append the webapp URL. Ensure it starts with https
    webapp_url = config.WEBAPP_URL if config.WEBAPP_URL.startswith("https") else "https://google.com" # fallback
    
    keyboard = [
        [KeyboardButton(text="🔮 Открыть Web App", web_app=WebAppInfo(url=webapp_url))],
        [KeyboardButton(text="🃏 Текстовый расклад"), KeyboardButton(text="🌟 Личный кабинет")],
        [KeyboardButton(text="👥 Пригласить друга")]
    ]
    
    if is_admin:
        keyboard.append([KeyboardButton(text="⚙️ Панель администратора")])
        
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        placeholder="Выберите действие в меню..."
    )

@router.message(CommandStart())
async def start_handler(message: Message, command: CommandObject, state: FSMContext):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or "Пользователь"
    
    # Check if there is a referral payload
    referrer_id = None
    if command.args and command.args.startswith("ref_"):
        try:
            ref_part = command.args.split("_")[1]
            if ref_part.isdigit() and int(ref_part) != user_id:
                referrer_id = int(ref_part)
        except Exception:
            pass

    # Create user in database (handles reward logic automatically if new)
    is_new = await database.create_user(user_id, username, referrer_id)
    
    if is_new and referrer_id:
        try:
            # Notify referrer
            bot = message.bot
            await bot.send_message(
                chat_id=referrer_id,
                text=f"🎉 По вашей реферальной ссылке присоединился @{username}! Вам начислена +1 монета 🪙!"
            )
        except Exception as e:
            logger.error(f"Failed to notify referrer {referrer_id}: {e}")

    await message.answer(
        f"Приветствую вас, {username}, в обители ИИ-Таролога! 🌟\n\n"
        "Здесь древняя мудрость карт Таро объединяется с мощью искусственного интеллекта, "
        "чтобы дать вам самые точные и глубокие ответы на вопросы жизни.\n\n"
        "Вы получили 1 подарочную монету 🪙 для вашего первого расклада!"
    )
    
    await message.answer(
        "Для глубокой персонализации ИИ-таролога укажите дату вашего рождения в формате ДД.ММ.ГГГГ (например, 15.08.1995):"
    )
    await state.set_state(Registration.waiting_for_birth_date)

@router.message(Registration.waiting_for_birth_date)
async def birth_date_handler(message: Message, state: FSMContext):
    text = message.text.strip()
    match = re.match(r"^(0[1-9]|[12][0-9]|3[01])\.(0[1-9]|1[0-2])\.\d{4}$", text)
    if not match:
        await message.answer("Неверный формат. Пожалуйста, введите дату рождения в формате ДД.ММ.ГГГГ (например, 12.10.1989):")
        return
        
    await state.clear()
    user_id = message.from_user.id
    await database.update_user_birth_date(user_id, text)
    
    # Calculate destiny card
    card_id = calculate_destiny_card(text)
    card_info = tarot_deck.get_card_by_id(card_id)
    
    # Get short destiny reading from AI
    await message.answer("Секунду, ИИ рассчитывает ваш Аркан Судьбы...")
    destiny_reading = await ai_client.generate_natal_reading(text)
    
    await message.answer(
        f"Ваш Аркан Судьбы: {card_info['name_ru']} ({card_info['name_en']}) 🔮\n\n"
        f"{destiny_reading}\n\n"
        "Дата успешно сохранена! Теперь вы готовы к раскладам.",
        reply_markup=get_main_menu_keyboard(user_id)
    )

# Handle text menu buttons
@router.message(F.text == "🃏 Текстовый расклад")
async def txt_layout_menu(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔮 Карта дня (1 🪙)", callback_data="txt_lay_one")],
        [InlineKeyboardButton(text="🔮 Триплет (1-й бесплатно, далее 1 🪙)", callback_data="txt_lay_triplet")]
    ])
    await message.answer("Какой расклад вы хотите сделать в чате?", reply_markup=keyboard)

@router.message(F.text == "🌟 Личный кабинет")
async def personal_cabinet(message: Message):
    user_id = message.from_user.id
    user = await database.get_user(user_id)
    if not user:
        await message.answer("Пользователь не найден. Введите /start для регистрации.")
        return
        
    dob = user["birth_date"] or "Не указана"
    coins = user["coins"]
    
    destiny_text = ""
    if user["birth_date"]:
        card_id = calculate_destiny_card(user["birth_date"])
        card_info = tarot_deck.get_card_by_id(card_id)
        destiny_text = f"Ваш Аркан Судьбы: **{card_info['name_ru']}**"
    else:
        destiny_text = "Аркан не рассчитан (укажите дату рождения)"

    text = (
        f"🌟 **Ваш Личный Кабинет**\n\n"
        f"👤 Имя: {user['username']}\n"
        f"📅 Дата рождения: {dob}\n"
        f"🪙 Баланс монет: {coins} 🪙\n"
        f"🔮 {destiny_text}\n"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🪙 Купить монеты", callback_data="buy_coins_menu")],
        [InlineKeyboardButton(text="📅 Изменить дату рождения", callback_data="change_dob")]
    ])
    
    await message.answer(text, reply_markup=keyboard, parse_mode="Markdown")

@router.message(F.text == "👥 Пригласить друга")
async def invite_friend(message: Message):
    user_id = message.from_user.id
    bot_info = await message.bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start=ref_{user_id}"
    
    text = (
        f"👥 **Реферальная программа**\n\n"
        f"Приглашайте друзей в бота и получайте монеты!\n"
        f"За каждого приглашенного друга вы мгновенно получите **+1 монету 🪙** на баланс.\n\n"
        f"Ваша реферальная ссылка:\n`{ref_link}`"
    )
    await message.answer(text, parse_mode="Markdown")

@router.callback_query(F.data == "change_dob")
async def change_dob_callback(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Укажите новую дату рождения в формате ДД.ММ.ГГГГ:")
    await state.set_state(Registration.waiting_for_birth_date)

@router.callback_query(F.data == "buy_coins_menu")
async def buy_coins_menu_callback(callback: CallbackQuery):
    await callback.answer()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 🪙 = 1 Star ⭐️", callback_data="buy_stars_1")],
        [InlineKeyboardButton(text="5 🪙 = 5 Stars ⭐️", callback_data="buy_stars_5")],
        [InlineKeyboardButton(text="15 🪙 = 12 Stars ⭐️ (скидка)", callback_data="buy_stars_12")],
        [InlineKeyboardButton(text="50 🪙 = 35 Stars ⭐️ (выгода)", callback_data="buy_stars_35")]
    ])
    await callback.message.answer("Выберите пакет монет для покупки через Telegram Stars:", reply_markup=keyboard)

# Handle Star Purchases
@router.callback_query(F.data.startswith("buy_stars_"))
async def buy_stars_callback(callback: CallbackQuery):
    await callback.answer()
    stars = int(callback.data.split("_")[2])
    
    coins_map = {1: 1, 5: 5, 12: 15, 35: 50}
    coins = coins_map.get(stars, stars)
    
    prices = [LabeledPrice(label=f"{coins} монет", amount=stars)]
    
    await callback.message.answer_invoice(
        title=f"Покупка {coins} монет",
        description=f"Начисление {coins} монет на ваш баланс в боте ИИ-Таролог",
        payload=f"buy_{coins}_coins",
        provider_token="", # empty for telegram stars
        currency="XTR", # telegram stars currency code
        prices=prices
    )

@router.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    payload = message.successful_payment.invoice_payload
    # payload is like buy_5_coins
    match = re.match(r"^buy_(\d+)_coins$", payload)
    if match:
        coins = int(match.group(1))
        user_id = message.from_user.id
        await database.add_coins(user_id, coins)
        await message.answer(
            f"🎉 Оплата прошла успешно! Вам начислено {coins} монет 🪙.\n"
            f"Используйте их для разблокировки будущего или новых раскладов!"
        )
    else:
        logger.error(f"Unknown invoice payload: {payload}")
        await message.answer("Оплата зафиксирована, но произошла ошибка при разборе покупки. Обратитесь к администратору.")

# Text-based layout processes
@router.callback_query(F.data == "txt_lay_one")
async def txt_layout_one(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    # Check balance
    user_id = callback.from_user.id
    user = await database.get_user(user_id)
    if user["coins"] < 1:
        await callback.message.answer("У вас недостаточно монет для этого расклада (необходима 1 🪙). Пожалуйста, пополните баланс.")
        return
        
    await callback.message.answer("Введите ваш вопрос для расклада Карта Дня (или отправьте '-', чтобы сделать общий расклад):")
    await state.set_state(Registration.waiting_for_question)
    await state.update_data(layout_type="one_card")

@router.callback_query(F.data == "txt_lay_triplet")
async def txt_layout_triplet(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Введите ваш вопрос для расклада Триплет (или отправьте '-', чтобы сделать общий расклад):")
    await state.set_state(Registration.waiting_for_question)
    await state.update_data(layout_type="triplet")

@router.message(Registration.waiting_for_question)
async def question_handler(message: Message, state: FSMContext):
    question = message.text.strip()
    if question == "-":
        question = ""
        
    data = await state.get_data()
    layout_type = data.get("layout_type", "one_card")
    await state.clear()
    
    user_id = message.from_user.id
    user = await database.get_user(user_id)
    birth_date = user["birth_date"]
    
    if layout_type == "one_card":
        # Deduct 1 coin
        success = await database.deduct_coins(user_id, 1)
        if not success:
            await message.answer("Недостаточно монет на балансе.")
            return
            
        await message.answer("🔮 ИИ-Таролог тасует колоду и вытягивает карту...")
        
        card_id = random.randint(0, 21)
        card_info = tarot_deck.get_card_by_id(card_id)
        is_upright = random.choice([True, False])
        
        reading = await ai_client.generate_one_card_reading(
            birth_date=birth_date,
            question=question,
            card_name=card_info["name_ru"],
            is_upright=is_upright
        )
        
        # Save layout
        cards_saved = [{"id": card_id, "name": card_info["name_ru"], "is_upright": is_upright}]
        await database.create_layout(user_id, "one_card", cards_saved, reading, is_unlocked=1)
        
        pos_str = "Прямое положение" if is_upright else "Перевернутое положение"
        response = (
            f"🃏 **Ваша карта:** {card_info['name_ru']} ({card_info['name_en']})\n"
            f"🔄 Положение: {pos_str}\n\n"
            f"🔮 **Толкование ИИ-Таролога:**\n\n{reading}"
        )
        await message.answer(response, parse_mode="Markdown")
        
    elif layout_type == "triplet":
        await message.answer("🔮 ИИ-Таролог делает расклад Триплет (Прошлое, Настоящее, Будущее)...")
        
        # Draw 3 unique cards
        card_ids = random.sample(range(22), 3)
        cards_info = [tarot_deck.get_card_by_id(cid) for cid in card_ids]
        uprights = [random.choice([True, False]) for _ in range(3)]
        
        # Call AI for past/present
        reading_main = await ai_client.generate_triplet_main_reading(
            birth_date=birth_date,
            question=question,
            card1=cards_info[0]["name_ru"], pos1="прямое" if uprights[0] else "перевернутое",
            card2=cards_info[1]["name_ru"], pos2="прямое" if uprights[1] else "перевернутое"
        )
        
        # Call AI for future
        reading_future = await ai_client.generate_triplet_future_reading(
            birth_date=birth_date,
            question=question,
            card1=cards_info[0]["name_ru"], pos1="прямое" if uprights[0] else "перевернутое",
            card2=cards_info[1]["name_ru"], pos2="прямое" if uprights[1] else "перевернутое",
            card3=cards_info[2]["name_ru"], pos3="прямое" if uprights[2] else "перевернутое"
        )
        
        cards_saved = [
            {"id": card_ids[0], "name": cards_info[0]["name_ru"], "is_upright": uprights[0]},
            {"id": card_ids[1], "name": cards_info[1]["name_ru"], "is_upright": uprights[1]},
            {"id": card_ids[2], "name": cards_info[2]["name_ru"], "is_upright": uprights[2]}
        ]
        
        layout_id = await database.create_layout(
            user_id=user_id,
            layout_type="triplet",
            cards=cards_saved,
            interpretation=reading_main,
            future_interpretation=reading_future,
            is_unlocked=0
        )
        
        response = (
            f"🔮 **Расклад-Триплет на тему: {question or 'Общий прогноз'}**\n\n"
            f"1️⃣ **Прошлое:** {cards_info[0]['name_ru']} ({'Прямая' if uprights[0] else 'Перевернутая'})\n"
            f"2️⃣ **Настоящее:** {cards_info[1]['name_ru']} ({'Прямая' if uprights[1] else 'Перевернутая'})\n"
            f"3️⃣ **Будущее:** [Скрыто]\n\n"
            f"🔮 **Толкование Прошлого и Настоящего:**\n\n{reading_main}\n\n"
            f"🔒 **Значение карты Будущего скрыто.**"
        )
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔓 Открыть будущее (1 🪙)", callback_data=f"unlock_txt_{layout_id}")]
        ])
        
        await message.answer(response, reply_markup=keyboard, parse_mode="Markdown")

@router.callback_query(F.data.startswith("unlock_txt_"))
async def unlock_txt_callback(callback: CallbackQuery):
    layout_id = int(callback.data.split("_")[2])
    layout = await database.get_layout(layout_id)
    
    if not layout:
        await callback.answer("Расклад не найден.")
        return
        
    if layout["is_unlocked"] == 1:
        await callback.answer("Уже разблокировано.")
        return
        
    user_id = callback.from_user.id
    user = await database.get_user(user_id)
    
    if user["coins"] < 1:
        await callback.answer("Недостаточно монет. Требуется 1 🪙", show_alert=True)
        return
        
    success = await database.unlock_layout(layout_id)
    if not success:
        await callback.answer("Не удалось разблокировать.")
        return
        
    await callback.answer("Будущее открыто!")
    
    cards = json.loads(layout["cards"]) if isinstance(layout["cards"], str) else layout["cards"]
    if isinstance(cards, str):
        import json
        cards = json.loads(cards)
        
    interpretation_future = layout["future_interpretation"]
    
    response = (
        f"🔮 **Расклад-Триплет**\n\n"
        f"1️⃣ **Прошлое:** {cards[0]['name']} ({'Прямая' if cards[0]['is_upright'] else 'Перевернутая'})\n"
        f"2️⃣ **Настоящее:** {cards[1]['name']} ({'Прямая' if cards[1]['is_upright'] else 'Перевернутая'})\n"
        f"3️⃣ **Будущее:** {cards[2]['name']} ({'Прямая' if cards[2]['is_upright'] else 'Перевернутая'})\n\n"
        f"🔮 **Толкование Прошлого и Настоящего:**\n\n{layout['interpretation']}\n\n"
        f"🔓 **Будущее и Главный Совет от ИИ-Таролога:**\n\n{interpretation_future}"
    )
    
    await callback.message.edit_text(response, reply_markup=None, parse_mode="Markdown")
