import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
AITUNNEL_TOKEN = os.getenv("AITUNNEL_TOKEN")

# Parse admin users list
admins_raw = os.getenv("ADMIN_USERS", "")
ADMIN_USERS = [int(x.strip()) for x in admins_raw.split(",") if x.strip().isdigit()]

DB_FILE = "tarot_bot.db"
AITUNNEL_BASE_URL = "https://api.aitunnel.ru/v1"
AI_MODEL = "gpt-4o-mini"  # Fast, cheap, and very smart model for tarot readings
WEBAPP_URL = os.getenv("WEBAPP_URL", "")
