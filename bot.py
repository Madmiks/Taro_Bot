import asyncio
import json
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.types import LabeledPrice

import config
import database
import ai_client
from handlers import user_router
from admin import router as admin_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()

# Register routers
dp.include_router(admin_router)
dp.include_router(user_router)

# ----------------- aiohttp Web API Handlers -----------------

async def api_user_info(request):
    try:
        tg_id = int(request.query.get("tg_id"))
        username = request.query.get("username", "Guest")
    except (ValueError, TypeError):
        return web.json_response({"detail": "Invalid tg_id"}, status=400)

    # Automatically create user if not exists
    await database.create_user(tg_id, username)
    user = await database.get_user(tg_id)
    
    destiny_reading = ""
    if user and user["birth_date"]:
        destiny_reading = user["destiny_reading"] if user["destiny_reading"] else ""
        
    return web.json_response({
        "coins": user["coins"] if user else 1,
        "birth_date": user["birth_date"] if user else None,
        "destiny_reading": destiny_reading
    })

async def api_save_birth_date(request):
    try:
        data = await request.json()
        tg_id = int(data.get("tg_id"))
        birth_date = data.get("birth_date")
    except (ValueError, TypeError, json.JSONDecodeError):
        return web.json_response({"detail": "Invalid parameters"}, status=400)

    destiny_reading = await ai_client.generate_natal_reading(birth_date)
    await database.update_user_birth_date(tg_id, birth_date, destiny_reading)
    
    return web.json_response({
        "birth_date": birth_date,
        "destiny_reading": destiny_reading
    })

async def api_layout(request):
    try:
        data = await request.json()
        user_id = int(data.get("user_id"))
        layout_type = data.get("layout_type")
        question = data.get("question", "")
        cards = data.get("cards", [])
    except (ValueError, TypeError, json.JSONDecodeError):
        return web.json_response({"detail": "Invalid parameters"}, status=400)

    user = await database.get_user(user_id)
    if not user:
        return web.json_response({"detail": "User not found"}, status=404)
        
    birth_date = user["birth_date"]

    if layout_type == "one_card":
        # Deduct 1 coin
        success = await database.deduct_coins(user_id, 1)
        if not success:
            return web.json_response({"detail": "Недостаточно монет на балансе"}, status=400)
            
        interpretation = await ai_client.generate_one_card_reading(
            birth_date=birth_date,
            question=question,
            card_name=cards[0]["name"],
            is_upright=cards[0]["is_upright"]
        )
        
        layout_id = await database.create_layout(
            user_id=user_id,
            layout_type="one_card",
            cards=cards,
            interpretation=interpretation,
            is_unlocked=1
        )
        
        user_updated = await database.get_user(user_id)
        return web.json_response({
            "layout_id": layout_id,
            "layout_type": "one_card",
            "cards": cards,
            "interpretation": interpretation,
            "coins": user_updated["coins"],
            "is_unlocked": True
        })
        
    elif layout_type == "triplet":
        # Deduct 1 coin
        success = await database.deduct_coins(user_id, 1)
        if not success:
            return web.json_response({"detail": "Недостаточно монет на балансе"}, status=400)
            
        interpretation_past = await ai_client.generate_triplet_main_reading(
            birth_date=birth_date,
            question=question,
            card1=cards[0]["name"], pos1="прямое" if cards[0]["is_upright"] else "перевернутое",
            card2=cards[1]["name"], pos2="прямое" if cards[1]["is_upright"] else "перевернутое"
        )
        
        interpretation_future = await ai_client.generate_triplet_future_reading(
            birth_date=birth_date,
            question=question,
            card1=cards[0]["name"], pos1="прямое" if cards[0]["is_upright"] else "перевернутое",
            card2=cards[1]["name"], pos2="прямое" if cards[1]["is_upright"] else "перевернутое",
            card3=cards[2]["name"], pos3="прямое" if cards[2]["is_upright"] else "перевернутое"
        )
        
        layout_id = await database.create_layout(
            user_id=user_id,
            layout_type="triplet",
            cards=cards,
            interpretation=interpretation_past,
            future_interpretation=interpretation_future,
            is_unlocked=0
        )
        
        return web.json_response({
            "layout_id": layout_id,
            "layout_type": "triplet",
            "cards": cards,
            "interpretation_past": interpretation_past,
            "interpretation_present": interpretation_past, # reuse main reading for display simplicity
            "interpretation_future": "",
            "is_unlocked": False,
            "coins": user["coins"]
        })
    else:
        return web.json_response({"detail": "Unknown layout type"}, status=400)

async def api_unlock_layout(request):
    try:
        data = await request.json()
        layout_id = int(data.get("layout_id"))
    except (ValueError, TypeError, json.JSONDecodeError):
        return web.json_response({"detail": "Invalid parameters"}, status=400)

    layout = await database.get_layout(layout_id)
    if not layout:
        return web.json_response({"detail": "Layout not found"}, status=404)
        
    user_id = layout["user_id"]
    user = await database.get_user(user_id)
    
    if layout["is_unlocked"] == 0:
        if user["coins"] < 1:
            return web.json_response({"detail": "Недостаточно монет для открытия будущего"}, status=400)
            
        success = await database.unlock_layout(layout_id)
        if not success:
            return web.json_response({"detail": "Не удалось списать монету"}, status=400)
            
    # Load layout and user state again
    layout_updated = await database.get_layout(layout_id)
    user_updated = await database.get_user(user_id)
    
    cards_list = json.loads(layout_updated["cards"]) if isinstance(layout_updated["cards"], str) else layout_updated["cards"]
    
    return web.json_response({
        "coins": user_updated["coins"],
        "cards": cards_list,
        "interpretation_future": layout_updated["future_interpretation"]
    })

async def api_history(request):
    try:
        tg_id = int(request.query.get("tg_id"))
    except (ValueError, TypeError):
        return web.json_response({"detail": "Invalid tg_id"}, status=400)

    layouts = await database.get_user_layouts(tg_id, limit=10)
    result = []
    for l in layouts:
        cards_list = json.loads(l["cards"]) if isinstance(l["cards"], str) else l["cards"]
        result.append({
            "id": l["id"],
            "layout_type": l["layout_type"],
            "cards": cards_list,
            "interpretation": l["interpretation"],
            "interpretation_present": l["interpretation"], # for triplets, past & present are joined
            "interpretation_future": l["future_interpretation"] if l["is_unlocked"] == 1 else "",
            "is_unlocked": bool(l["is_unlocked"]),
            "created_at": l["created_at"]
        })
    return web.json_response(result)

async def api_create_invoice(request):
    try:
        data = await request.json()
        tg_id = int(data.get("tg_id"))
        coins_amount = int(data.get("coins_amount"))
        stars_amount = int(data.get("stars_amount"))
    except (ValueError, TypeError, json.JSONDecodeError):
        return web.json_response({"detail": "Invalid parameters"}, status=400)

    prices = [LabeledPrice(label=f"{coins_amount} монет", amount=stars_amount)]
    
    try:
        link = await bot.create_invoice_link(
            title=f"Покупка {coins_amount} монет",
            description=f"Начисление {coins_amount} монет на ваш баланс в боте ИИ-Таролог",
            payload=f"buy_{coins_amount}_coins",
            provider_token="", # empty for telegram stars
            currency="XTR", # telegram stars currency code
            prices=prices
        )
        return web.json_response({"invoice_link": link})
    except Exception as e:
        logger.error(f"Error creating invoice link: {e}")
        return web.json_response({"detail": "Failed to create invoice link in Telegram"}, status=500)

async def api_designs(request):
    designs_dir = '/home/Taro_bot/tma/images/designs'
    os.makedirs(designs_dir, exist_ok=True)
    completed_designs = ["emoji"]
    
    try:
        if os.path.exists(designs_dir):
            for d in os.listdir(designs_dir):
                if os.path.isdir(os.path.join(designs_dir, d)):
                    # Check if all 78 cards exist
                    all_exist = all(os.path.exists(os.path.join(designs_dir, d, f"card_{i}.png")) for i in range(78))
                    if all_exist:
                        completed_designs.append(d)
                        # Automatically compress if not already compressed
                        if not os.path.exists(os.path.join(designs_dir, d, '.compressed')):
                            import subprocess
                            subprocess.Popen(['/home/Taro_bot/venv/bin/python', '/home/Taro_bot/compress_decks.py'])
    except Exception as e:
        logger.error(f"Error reading designs list: {e}")
        
    return web.json_response(completed_designs)

async def api_horoscope(request):
    try:
        data = await request.json()
        sign = data.get("sign")
        period = data.get("period", "сегодня")
        tg_id = int(data.get("tg_id", 0))
        
        if not sign or not tg_id:
            return web.json_response({"detail": "Zodiac sign and tg_id are required"}, status=400)
            
        success = await database.deduct_coins(tg_id, 1)
        if not success:
            return web.json_response({"detail": "Недостаточно монет на балансе"}, status=400)
            
        horoscope = await ai_client.generate_horoscope(sign, period)
        return web.json_response({"horoscope": horoscope})
    except Exception as e:
        logger.error(f"Error generating horoscope: {e}")
        return web.json_response({"detail": "Failed to generate horoscope"}, status=500)

# Serve index.html
async def serve_index(request):
    return web.FileResponse('/home/Taro_bot/tma/index.html')

# Serve script.js
async def serve_script(request):
    return web.FileResponse('/home/Taro_bot/tma/script.js')

# ----------------- Main Launcher -----------------

async def main():
    # Initialize database
    await database.init_db()
    logger.info("Database initialized.")

    # Update global Telegram menu button with the current Web App URL
    try:
        from aiogram.types import MenuButtonWebApp, WebAppInfo
        webapp_url = config.WEBAPP_URL
        if webapp_url and webapp_url.startswith("https"):
            await bot.set_chat_menu_button(
                menu_button=MenuButtonWebApp(
                    text="🔮 Открыть Web App",
                    web_app=WebAppInfo(url=webapp_url)
                )
            )
            logger.info(f"Telegram global menu button updated with URL: {webapp_url}")
        else:
            logger.warning("WEBAPP_URL is not set or not HTTPS. Bot menu button not updated.")
    except Exception as e:
        logger.error(f"Failed to update Telegram menu button: {e}")

    # Notify admins about startup and update their keyboard
    try:
        from handlers.user import get_main_menu_keyboard
        for admin_id in config.ADMIN_USERS:
            try:
                await bot.send_message(
                    chat_id=admin_id,
                    text="🚀 **Бот перезапущен!** Клавиатура и Web App обновлены.",
                    reply_markup=get_main_menu_keyboard(admin_id),
                    parse_mode="Markdown"
                )
                logger.info(f"Sent startup notification with fresh keyboard to admin: {admin_id}")
            except Exception as e:
                logger.warning(f"Failed to send startup notification to admin {admin_id}: {e}")
    except Exception as e:
        logger.error(f"Failed to setup startup notification for admins: {e}")

    # Setup web application
    app = web.Application()
    
    # API endpoints
    app.router.add_get('/taro/api/user_info', api_user_info)
    app.router.add_post('/taro/api/save_birth_date', api_save_birth_date)
    app.router.add_post('/taro/api/layout', api_layout)
    app.router.add_post('/taro/api/unlock_layout', api_unlock_layout)
    app.router.add_get('/taro/api/history', api_history)
    app.router.add_post('/taro/api/create_invoice', api_create_invoice)
    app.router.add_post('/taro/api/horoscope', api_horoscope)
    app.router.add_get('/taro/api/designs', api_designs)
    
    # Static files mapping
    app.router.add_get('/taro/', serve_index)
    app.router.add_get('/taro/index.html', serve_index)
    app.router.add_get('/taro/script.js', serve_script)
    app.router.add_static('/taro/images', '/home/Taro_bot/tma/images')
    app.router.add_static('/taro/music', '/home/Taro_bot/Music')
    
    # Start Web Server in background
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', 8001)
    await site.start()
    logger.info("Aiohttp web server running on http://localhost:8000")

    # Start Bot Polling
    try:
        logger.info("Starting Telegram bot polling...")
        await dp.start_polling(bot)
    finally:
        # Cleanup
        logger.info("Stopping web server...")
        await runner.cleanup()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
