import asyncio
import requests
import os
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

def get_rate(code: str) -> float:
    """Курс валюты к рублю с сайта ЦБ."""
    data = requests.get("https://www.cbr-xml-daily.ru/daily_json.js").json()
    return data["Valute"][code]["Value"]

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я конвертер валют.\n"
        "Пришли сумму и код, например: <b>100 usd</b>"
    )

@dp.message()
async def convert(message: Message):
    parts = message.text.strip().split()
    if len(parts) != 2:
        await message.answer("Формат: <b>сумма валюта</b>, например: 100 usd")
        return

    try:
        amount = float(parts[0])
        code = parts[1].upper()
        if code == "RUB":
            await message.answer(f"{amount} ₽ — это рубли, конвертировать не во что 🙂")
            return
        rate = get_rate(code)
        result = round(amount * rate, 2)
        await message.answer(f"<b>{amount} {code}</b> = <b>{result} ₽</b>")
    except KeyError:
        await message.answer(f"Валюты <b>{code}</b> нет в базе ЦБ. Попробуй USD, EUR, CNY.")
    except ValueError:
        await message.answer("Сначала сумма, потом валюта: 100 usd")
    except Exception:
        await message.answer("Не вышло получить курсы. Попробуй ещё раз через минутку.")

async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)

asyncio.run(main())
