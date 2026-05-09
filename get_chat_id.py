import asyncio
from telegram import Bot
from config import BOT_TOKEN

async def get_updates():
    bot = Bot(token=BOT_TOKEN)
    updates = await bot.get_updates()
    if updates:
        for u in updates:
            print("Chat ID:", u.message.chat.id)
            print("From:", u.message.chat.first_name)
    else:
        print("No updates found.")
        print("Go to Telegram, find your bot and send it /start, then run this again.")

asyncio.run(get_updates())