import logging
import os
import requests
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.filters import Command
from aiogram.utils import executor

API_TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

CURRENCIES = {
    "USD": "доллар",
    "EUR": "евро",
    "RUB": "рубль",
    "GBP": "фунт",
}

async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я конвертирую валюты.\n\n"
        "Формат: 100 USD RUB или 50 евро\n"
        "Команды: /currencies — список валют, /stats — статистика"
    )

async def cmd_currencies(message: types.Message):
    text = "Доступные валюты:\n"
    for code, name in CURRENCIES.items():
        text += f"• {code} — {name}\n"
    await message.answer(text)

async def cmd_stats(message: types.Message):
    await message.answer("Пока тут пусто. Скоро будет статистика.")

dp.message.register(cmd_start, Command("start"))
dp.message.register(cmd_start, Command("help"))
dp.message.register(cmd_currencies, Command("currencies"))
dp.message.register(cmd_stats, Command("stats"))

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
