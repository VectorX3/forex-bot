import asyncio
from contextlib import closing
import sqlite3
import time

from telegram import Bot
from telegram.error import TelegramError

import config
from data_fetcher import read_feed
from signals import scan

status = {"scanner": "starting"}
verified = False


async def deliver(message):
    global verified
    async with Bot(config.BOT_TOKEN) as bot:
        if not verified:
            if (bot.username or "").lower() != "my_vector_signal_bot":
                raise ValueError("Unexpected bot identity")
            verified = True
        await bot.send_message(chat_id=config.CHAT_ID, text=message)


def run_analysis():
    global status
    state = {"checked_at": int(time.time())}
    if not config.OTC_FEED:
        state["scanner"] = "waiting_for_otc_feed"
    elif not config.BOT_TOKEN or not config.CHAT_ID:
        state["scanner"] = "waiting_for_telegram_configuration"
    else:
        try:
            batch = read_feed(config.OTC_FEED)
            with closing(sqlite3.connect(config.ALERT_DB)) as db:
                db.execute("CREATE TABLE IF NOT EXISTS alerts (chat, asset, bar, PRIMARY KEY(chat,asset,bar))")
                scan(batch, db, config.CHAT_ID, lambda msg: asyncio.run(deliver(msg)), clock=time.time)
            state.update(scanner="snapshot_checked", instruments=len(batch))
        except (ValueError, OSError, sqlite3.Error, TelegramError) as exc:
            state.update(scanner="scan_or_delivery_error", error=type(exc).__name__)
    if state["scanner"] != status["scanner"]:
        print(f"OTC scanner: {state['scanner']}", flush=True)
    status = state
    return state


if __name__ == "__main__":
    print(run_analysis())
