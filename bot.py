import asyncio, logging, json, os, httpx
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
API_TOKEN = os.getenv("BOT_TOKEN")
logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher()
STATS_FILE = "stats.json"
RATES_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
CACHE = {"rates": {}, "updated": 0}
def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
   return {}

def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

async def get_rates():
    if CACHE["updated"] and (datetime.now().timestamp() - CACHE["updated"] < 21600):
        return CACHE["rates"]
    async with httpx.AsyncClient() as client:
        data = (await client.get(RATES_URL)).json()
    rates = {"RUB": 1.0}
    for code, val in data["Valute"].items():
        rates[code] = val["Value"] / val["Nominal"]
    CACHE["rates"] = rates
    CACHE["updated"] = datetime.now().timestamp()
    return rates

@dp.message(Command("start"))
async def start(message: types.Message):
    stats = load_stats()
    uid = str(message.from_user.id)
    stats[uid] = {
        "nick": message.from_user.username or "без ника",
        "name": message.from_user.full_name,
        "last_use": str(datetime.now()),
    }
    save_stats(stats)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💱 Конвертер", callback_data="conv"),
         InlineKeyboardButton(text="📊 Статистика", callback_data="stats")]
    ])
    await message.answer(
        "Привет! Я конвертер валют 💱\n"
        "Формат: 100 USD EUR\n"
        "Курсы — ЦБ РФ. Любые валюты.",
        reply_markup=kb
    )

@dp.message(Command("stats"))
async def show_stats(message: types.Message):
    data = load_stats()
    if not data:
        await message.answer("Пока никто не писал.")
        return
    lines = [f"👤 {v['nick']} ({v['name']}) — {v['last_use']}" for v in data.values()]
    await message.answer("Статистика:\n" + "\n".join(lines))

@dp.callback_query(F.data == "stats")
async def cb_stats(callback: types.CallbackQuery):
    data = load_stats()
    answer = "\n".join(f"👤 {v['nick']} ({v['name']}) — {v['last_use']}" for v in data.values())
    await callback.message.answer(f"Статистика:\n{answer}" if data else "Пока пусто.")
    await callback.answer()

@dp.callback_query(F.data == "conv")
async def cb_conv(callback: types.CallbackQuery):
    await callback.message.answer("Формат: 100 USD RUB")
    await callback.answer()

@dp.message(F.text)
async def convert(message: types.Message):
    parts = message.text.split()
    if len(parts) != 3:
        await message.answer("Формат: 100 USD EUR")
        return
    try:
        amount = float(parts[0].replace(",", "."))
    except ValueError:
        await message.answer("Сначала число, например 100")
        return
    from_cur, to_cur = parts[1].upper(), parts[2].upper()
    rates = await get_rates()
    if from_cur not in rates or to_cur not in rates:
        await message.answer("Не знаю такую валюту. Пример: 100 USD RUB")
        return
    result = amount * rates[from_cur] / rates[to_cur]
 await message.answer(f"{amount} {from_cur} = {result:.2f} {to_cur} (курс ЦБ)")
async def main():
    await dp.start_polling(bot)
if name == "main":
    asyncio.run(main())
