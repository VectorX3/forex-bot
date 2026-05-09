import asyncio
from datetime import datetime, timezone
from telegram import Bot
from telegram.error import TelegramError
from config import BOT_TOKEN, CHAT_ID


def format_signal_message(result: dict) -> str | None:
    """
    Format the analysis result into a Telegram message.
    Returns None if there is no tradeable signal.
    """

    final = result["final"]

    # Only send a message if there's a real signal
    if final == "NO SIGNAL":
        return None

    symbol     = result["symbol"]
    signal_4h  = result["signal_4h"]
    signal_1h  = result["signal_1h"]
    signal_15m = result["signal_15m"]

    # ── Emoji helpers ─────────────────────────────────
    direction_emoji = "🟢" if final == "BUY" else "🔴"
    check = "✅"

    def tf_emoji(s):
        if s == "BUY":  return "🟢 BUY"
        if s == "SELL": return "🔴 SELL"
        return "⚪ NEUTRAL"

    # ── Clean up symbol display name ──────────────────
    name_map = {
        "EURUSD=X": "EUR/USD",
        "GBPUSD=X": "GBP/USD",
        "GC=F"    : "GOLD (XAU/USD)",
    }
    display_name = name_map.get(symbol, symbol)

    # ── Timestamp ─────────────────────────────────────
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # ── Build the message ─────────────────────────────
    message = f"""
{direction_emoji} *{final} SIGNAL — {display_name}*
━━━━━━━━━━━━━━━
📊 *Timeframe Analysis:*
  • 4H  → {tf_emoji(signal_4h)}
  • 1H  → {tf_emoji(signal_1h)}
  • 15M → {tf_emoji(signal_15m)}

🎯 *Confluence:* All 3 timeframes aligned {check}
⏱ *Play out:* Within 15 minutes
🕐 *Time:* {now}
━━━━━━━━━━━━━━
⚠️ _For informational purposes only. Trade at your own risk._
"""
    return message.strip()


async def send_message_async(text: str) -> bool:
    """
    Send a message to your Telegram chat asynchronously.
    Returns True if successful, False otherwise.
    """
    try:
        bot = Bot(token=BOT_TOKEN)
        await bot.send_message(
            chat_id    = CHAT_ID,
            text       = text,
            parse_mode = "Markdown"
        )
        return True
    except TelegramError as e:
        print(f"[ERROR] Telegram send failed: {e}")
        return False


def send_signal(result: dict) -> None:
    """
    Format and send a signal for one pair.
    Skips silently if there is no tradeable signal.
    """
    message = format_signal_message(result)

    if message is None:
        symbol = result.get("symbol", "Unknown")
        print(f"   ⏭  {symbol} — No signal, skipping.")
        return

    success = asyncio.run(send_message_async(message))

    if success:
        print(f"   📨  Signal sent for {result['symbol']}!")
    else:
        print(f"   ❌  Failed to send signal for {result['symbol']}")


def send_all_signals(results: list) -> None:
    """
    Loop through all pair results and send signals.
    """
    print("\n📤 Sending signals to Telegram...")
    for result in results:
        send_signal(result)