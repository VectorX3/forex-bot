import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
OTC_FEED = os.getenv("OTC_FEED")
ALERT_DB = os.getenv("ALERT_DB", "otc-alerts.sqlite3")
