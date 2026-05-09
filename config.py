import os
from dotenv import load_dotenv

# Load secrets from .env file
load_dotenv()

# ── Telegram Credentials ──────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID   = os.getenv("CHAT_ID")

# ── Trading Pairs ─────────────────────────────────────
PAIRS = [
    "EURUSD=X",   # Euro / US Dollar
    "GBPUSD=X",   # British Pound / US Dollar
    "GC=F",   # Gold / US Dollar
]

# ── Timeframes ────────────────────────────────────────
TIMEFRAMES = {
    "4h":  "4h",
    "1h":  "1h",
    "15m": "15m",
}

# ── How many candles to fetch per timeframe ───────────
CANDLE_LIMIT = {
    "4h":  100,
    "1h":  100,
    "15m": 100,
}

# ── Indicator Settings ────────────────────────────────
EMA_FAST   = 9
EMA_SLOW   = 21
EMA_TREND  = 50
RSI_PERIOD = 14
RSI_OB     = 65    # Overbought level
RSI_OS     = 35    # Oversold level

# ── Scheduling ────────────────────────────────────────
INTERVAL_MINUTES = 15  # How often the bot runs analysis