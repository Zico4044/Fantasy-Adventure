# main.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from handlers import register_handlers
from database import init_db

API_TOKEN = "8473822932:AAEBaXMOyi1iqUO8saUz7JG5CcM27DGND1M"

async def main():
    bot_props = DefaultBotProperties(parse_mode="HTML")
    bot = Bot(token=API_TOKEN, default=bot_props)
    dp = Dispatcher()
    await init_db()
    register_handlers(dp, bot)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
