import sqlite3
import json
import logging
import aiosqlite
from config import DB_FILE

logger = logging.getLogger(__name__)

async def init_db():
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                birth_date TEXT,
                destiny_reading TEXT,
                coins INTEGER DEFAULT 1,
                referrer_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        try:
            await db.execute("ALTER TABLE users ADD COLUMN destiny_reading TEXT")
        except sqlite3.OperationalError:
            pass

        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS layouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                layout_type TEXT,
                cards TEXT,
                interpretation TEXT,
                future_interpretation TEXT,
                is_unlocked INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(telegram_id)
            )
        """)
        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                referrer_id INTEGER,
                referred_id INTEGER,
                rewarded INTEGER DEFAULT 0,
                PRIMARY KEY (referrer_id, referred_id)
            )
        """)
        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS prompts (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        
        # Insert default prompts if not present
        default_prompts = [
            ("system_role", "Ты — профессиональный ИИ-таролог. Твоя роль — объяснять расклады карт Таро глубоким, но понятным и современным языком, избегая излишней пугающей мистики и дешевой эзотерики. Давай практические советы и помогай пользователю взглянуть на его ситуацию с новой стороны. Общайся вежливо и таинственно, но при этом с теплотой и поддержкой."),
            
            ("prompt_one_card", "Пользователь делает расклад на 1 карту (Карта дня / Вопрос).\nДата рождения пользователя: {birth_date} (используй для нумерологической персонализации, если указана).\nВопрос/Тема: {question}\nВыпавшая карта: {card_name} ({position} положение).\n\nДай глубокое толкование этой карты применительно к вопросу пользователя. Сделай текст структурированным, вдохновляющим и понятным. Выдели ключевые моменты и дай краткий совет дня."),
            
            ("prompt_triplet_main", "Пользователь делает расклад на 3 карты (Триплет: Прошлое, Настоящее, Будущее).\nДата рождения: {birth_date}.\nТема вопроса: {question}\nКарта 1 (Прошлое): {card1} ({pos1})\nКарта 2 (Настоящее): {card2} ({pos2})\n\nОпиши подробно, как эти две карты отражают текущую ситуацию пользователя и его прошлое, которое к ней привело. Выяви скрытые причины проблемы и текущие переживания. Не говори о будущем и не давай совет — это будет открыто позже."),
            
            ("prompt_triplet_future", "Пользователь делает расклад на 3 карты (Триплет: Прошлое, Настоящее, Будущее).\nДата рождения: {birth_date}.\nТема вопроса: {question}\nКарта 1 (Прошлое): {card1} ({pos1})\nКарта 2 (Настоящее): {card2} ({pos2})\nКарта 3 (Будущее и Совет): {card3} ({pos3})\n\nОпиши подробно толкование третьей карты (Будущее) и дай главный совет от карт для решения проблемы пользователя. Свяжи её смысл с предыдущими картами прошлого и настоящего."),
            
            ("prompt_natal", "Сделай нумерологический анализ личности и судьбы пользователя на основе даты его рождения.\nДата рождения: {birth_date}.\n\nРассчитай его Аркан Судьбы (сложи все цифры даты рождения, например, 15.08.1995 -> 1+5+0+8+1+9+9+5 = 38 -> 3+8 = 11. Если итоговое число больше 22, то сложи цифры еще раз, чтобы получить число от 1 до 22. Число 22 соответствует Аркану Шут, 1-21 соответствуют Магу, Жрице и т.д.).\n\nНапиши красивый разбор:\n1. Аркан Судьбы и его значение.\n2. Сильные стороны характера.\n3. Главные кармические задачи и уроки.\n4. Рекомендации по гармонизации жизни.")
        ]
        
        for key, value in default_prompts:
            await db.execute("INSERT OR IGNORE INTO prompts (key, value) VALUES (?, ?)", (key, value))
            
        await db.commit()

async def get_user(telegram_id: int):
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)) as cursor:
            return await cursor.fetchone()

async def get_user_by_username(username: str):
    username_clean = username.lstrip("@").strip()
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE LOWER(username) = LOWER(?)", (username_clean,)) as cursor:
            return await cursor.fetchone()

async def create_user(telegram_id: int, username: str, referrer_id: int = None):
    async with aiosqlite.connect(DB_FILE) as db:
        # Check if user already exists
        async with db.execute("SELECT 1 FROM users WHERE telegram_id = ?", (telegram_id,)) as cursor:
            if await cursor.fetchone():
                return False
        
        # Start with 1 gift coin
        await db.execute(
            "INSERT INTO users (telegram_id, username, coins, referrer_id) VALUES (?, ?, 1, ?)",
            (telegram_id, username, referrer_id)
        )
        
        # Register referral relation if referrer exists and is valid
        if referrer_id and referrer_id != telegram_id:
            await db.execute(
                "INSERT OR IGNORE INTO referrals (referrer_id, referred_id, rewarded) VALUES (?, ?, 0)",
                (referrer_id, telegram_id)
            )
            # Give referrer +1 coin reward immediately
            await db.execute(
                "UPDATE users SET coins = coins + 1 WHERE telegram_id = ?",
                (referrer_id,)
            )
            # Mark referral as rewarded
            await db.execute(
                "UPDATE referrals SET rewarded = 1 WHERE referrer_id = ? AND referred_id = ?",
                (referrer_id, telegram_id)
            )
            
        await db.commit()
        return True

async def update_user_birth_date(telegram_id: int, birth_date: str, destiny_reading: str):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("UPDATE users SET birth_date = ?, destiny_reading = ? WHERE telegram_id = ?", (birth_date, destiny_reading, telegram_id))
        await db.commit()

async def add_coins(telegram_id: int, amount: int):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("UPDATE users SET coins = coins + ? WHERE telegram_id = ?", (amount, telegram_id))
        await db.commit()

async def deduct_coins(telegram_id: int, amount: int) -> bool:
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT coins FROM users WHERE telegram_id = ?", (telegram_id,)) as cursor:
            user = await cursor.fetchone()
            if not user or user["coins"] < amount:
                return False
        
        await db.execute("UPDATE users SET coins = coins - ? WHERE telegram_id = ?", (amount, telegram_id))
        await db.commit()
        return True

async def create_layout(user_id: int, layout_type: str, cards: list, interpretation: str, future_interpretation: str = "", is_unlocked: int = 0):
    async with aiosqlite.connect(DB_FILE) as db:
        cards_str = json.dumps(cards, ensure_ascii=False)
        cursor = await db.execute(
            "INSERT INTO layouts (user_id, layout_type, cards, interpretation, future_interpretation, is_unlocked) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, layout_type, cards_str, interpretation, future_interpretation, is_unlocked)
        )
        layout_id = cursor.lastrowid
        await db.commit()
        return layout_id

async def get_layout(layout_id: int):
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM layouts WHERE id = ?", (layout_id,)) as cursor:
            return await cursor.fetchone()

async def unlock_layout(layout_id: int) -> bool:
    async with aiosqlite.connect(DB_FILE) as db:
        # Check if already unlocked
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT is_unlocked, user_id FROM layouts WHERE id = ?", (layout_id,)) as cursor:
            layout = await cursor.fetchone()
            if not layout or layout["is_unlocked"] == 1:
                return False
            
            # Deduct 1 coin from the user to unlock
            user_id = layout["user_id"]
            success = await deduct_coins(user_id, 1)
            if not success:
                return False
                
        await db.execute("UPDATE layouts SET is_unlocked = 1 WHERE id = ?", (layout_id,))
        await db.commit()
        return True

async def get_user_layouts(user_id: int, limit: int = 5):
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM layouts WHERE user_id = ? ORDER BY created_at DESC LIMIT ?", 
            (user_id, limit)
        ) as cursor:
            return await cursor.fetchall()

async def get_prompt(key: str) -> str:
    async with aiosqlite.connect(DB_FILE) as db:
        async with db.execute("SELECT value FROM prompts WHERE key = ?", (key,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else ""

async def update_prompt(key: str, value: str):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("INSERT OR REPLACE INTO prompts (key, value) VALUES (?, ?)", (key, value))
        await db.commit()

async def get_stats():
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        stats = {}
        
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            stats["total_users"] = (await cursor.fetchone())[0]
            
        async with db.execute("SELECT COUNT(*) FROM layouts") as cursor:
            stats["total_layouts"] = (await cursor.fetchone())[0]
            
        async with db.execute("SELECT SUM(coins) FROM users") as cursor:
            row = await cursor.fetchone()
            stats["total_coins"] = row[0] if row[0] is not None else 0
            
        async with db.execute("SELECT COUNT(*) FROM referrals") as cursor:
            stats["total_referrals"] = (await cursor.fetchone())[0]
            
        return stats
