import logging
from openai import AsyncOpenAI
import config
import database

logger = logging.getLogger(__name__)

# Initialize the OpenAI client configured for AItunnel
client = AsyncOpenAI(
    api_key=config.AITUNNEL_TOKEN,
    base_url=config.AITUNNEL_BASE_URL
)

async def _get_chat_completion(system_prompt: str, user_prompt: str) -> str:
    try:
        response = await client.chat.completions.create(
            model=config.AI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error calling AItunnel API: {e}", exc_info=True)
        return "Извините, не удалось связаться с космическими силами (ошибка подключения к ИИ). Попробуйте позже."

async def generate_one_card_reading(birth_date: str, question: str, card_name: str, is_upright: bool) -> str:
    system_role = await database.get_prompt("system_role")
    user_prompt_template = await database.get_prompt("prompt_one_card")
    
    position = "прямом" if is_upright else "перевернутом"
    user_prompt = user_prompt_template.format(
        birth_date=birth_date or "не указана",
        question=question or "общий прогноз",
        card_name=card_name,
        position=position
    )
    
    return await _get_chat_completion(system_role, user_prompt)

async def generate_triplet_main_reading(birth_date: str, question: str, card1: str, pos1: str, card2: str, pos2: str) -> str:
    system_role = await database.get_prompt("system_role")
    user_prompt_template = await database.get_prompt("prompt_triplet_main")
    
    user_prompt = user_prompt_template.format(
        birth_date=birth_date or "не указана",
        question=question or "общий прогноз",
        card1=card1,
        pos1=pos1,
        card2=card2,
        pos2=pos2
    )
    
    return await _get_chat_completion(system_role, user_prompt)

async def generate_triplet_future_reading(birth_date: str, question: str, card1: str, pos1: str, card2: str, pos2: str, card3: str, pos3: str) -> str:
    system_role = await database.get_prompt("system_role")
    user_prompt_template = await database.get_prompt("prompt_triplet_future")
    
    user_prompt = user_prompt_template.format(
        birth_date=birth_date or "не указана",
        question=question or "общий прогноз",
        card1=card1,
        pos1=pos1,
        card2=card2,
        pos2=pos2,
        card3=card3,
        pos3=pos3
    )
    
    return await _get_chat_completion(system_role, user_prompt)

async def generate_natal_reading(birth_date: str) -> str:
    system_role = await database.get_prompt("system_role")
    user_prompt_template = await database.get_prompt("prompt_natal")
    
    user_prompt = user_prompt_template.format(birth_date=birth_date)
    return await _get_chat_completion(system_role, user_prompt)

async def generate_horoscope(sign: str, period: str) -> str:
    system_prompt = "Ты профессиональный и мудрый астролог. Твоя задача — дать точный, глубокий и вдохновляющий гороскоп."
    prompt = f"Напиши гороскоп на период: {period} для знака зодиака: {sign}. Опиши общий фон, советы по финансам/работе и отношениям. Обязательно используй мистический, возвышенный стиль и разметку Markdown (заголовки, жирный текст)."
    return await _get_chat_completion(system_prompt, prompt)
