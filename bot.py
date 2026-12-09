import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command

API_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

@dp.message(Command("start", "help"))
async def cmd_start(message: types.Message):
    await message.answer("Привет! Я конвертирую валюты. Формат: 100 USD RUB")

@dp.message(Command("currencies"))
async def cmd_currencies(message: types.Message):
    await message.answer("USD, EUR, RUB, GBP")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
