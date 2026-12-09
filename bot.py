import os
import json
import requests
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.utils import executor

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
STATS_FILE = "stats.json"

URL_API = "https://www.cbr-xml-daily.ru/daily_json.js"
CACHE = {}

bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

CURRENCIES = {
    "AUD": "Австралийский доллар",
    "AZN": "Азербайджанский манат",
    "GBP": "Фунт стерлингов",
    "AMD": "Армянский драм",
    "BYN": "Белорусский рубль",
    "BGN": "Болгарский лев",
    "BRL": "Бразильский реал",
    "HUF": "Венгерский форинт",
    "HKD": "Гонконгский доллар",
    "DKK": "Датская крона",
    "USD": "Доллар США",
    "EUR": "Евро",
    "INR": "Индийская рупия",
    "KZT": "Казахстанский тенге",
    "CAD": "Канадский доллар",
    "KGS": "Киргизский сом",
    "CNY": "Китайский юань",
    "MDL": "Молдавский лей",
    "NOK": "Норвежская крона",
    "PLN": "Польский злотый",
    "RON": "Румынский лей",
    "XDR": "СДР",
    "SGD": "Сингапурский доллар",
    "TJS": "Таджикский сомони",
    "TRY": "Турецкая лира",
    "TMT": "Туркменский манат",
    "UZS": "Узбекский сум",
    "UAH": "Украинская гривна",
    "CZK": "Чешская крона",
    "SEK": "Шведская крона",
    "CHF": "Швейцарский франк",
    "ZAR": "Южноафриканский рэнд",
    "KRW": "Вона Республики Корея",
    "JPY": "Японская иена",
    "RUB": "Российский рубль",
}

ALIASES = {
    "доллар": "USD", "бакс": "USD", "$": "USD",
    "евро": "EUR", "€": "EUR",
    "юань": "CNY", "юани": "CNY",
    "фунт": "GBP", "фунты": "GBP",
    "иена": "JPY", "иен": "JPY", "йена": "JPY",
    "гривна": "UAH", "гривны": "UAH",
    "тенге": "KZT",
    "рубль": "RUB", "рублей": "RUB", "рубли": "RUB",
    "₽": "RUB",
}

def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

def parse_query(text):
    text = text.strip().lower()
    parts = text.split()
    if len(parts) < 2:
        return None
    try:
        amount = float(parts[0].replace(",", "."))
    except ValueError:
        return None
    if parts[1] not in CURRENCIES and parts[1] not in ALIASES:
        return None
    src = parts[1]
    if src in ALIASES:
        src = ALIASES[src]
    dst = "RUB"
    if len(parts) >= 3 and (parts[2] in CURRENCIES or parts[2] in ALIASES):
        dst = parts[2]
        if dst in ALIASES:
            dst = ALIASES[dst]
    return amount, src, dst

def get_rates():
    global CACHE
    if CACHE:
        return CACHE
    r = requests.get(URL_API, timeout=10)
    data = r.json()
    rates = {"RUB": 1.0}
    for code, item in data["Valute"].items():
        rates[code] = item["Value"] / item["Nominal"]
    CACHE = rates
    return rates

def convert(amount, src, dst):
    rates = get_rates()
    return amount * rates[src] / rates[dst]

@dp.message_handler(commands=["start", "help"])
async def cmd_start(message: types.Message):
    await message.reply("Не понял. Пример: <b>100 USD RUB</b>")
        "Привет! Я конвертирую валюты.\n\n"
        "Формат: 100 USD RUB или 50 евро\n"
        "Команды: /currencies — список валют, /stats — статистика"
    @dp.message_handler(commands=["currencies"])
async def cmd_currencies(message: types.Message):
    lines = []
    for code, name in CURRENCIES.items():
        lines.append(f"{code} — {name}")
    await message.reply("\n".join(lines))

@dp.message_handler(commands=["stats"])
async def cmd_stats(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.reply("Нет доступа.")
        return
    stats = load_stats()
    total = sum(stats.values())
    text = f"Всего запросов: {total}\n\n"
    top = sorted(stats.items(), key=lambda x: -x[1])[:10]
    for uid, count in top:
        text += f"{uid}: {count}\n"
    await message.reply(text)

@dp.message_handler()
async def handle_message(message: types.Message):
    parsed = parse_query(message.text)
    if not parsed:
        await message.reply("Не понял. Пример: 100 USD RUB")
        return
    amount, src, dst = parsed
    try:
        result = convert(amount, src, dst)
    except Exception:
        await message.reply("Не удалось получить курсы. Попробуй позже.")
        return
    await message.reply(
        f"{amount:g} {src} = {result:,.2f} {dst}"
    )
    stats = load_stats()
    uid = str(message.from_user.id)
    stats[uid] = stats.get(uid, 0) + 1
    save_stats(stats)

if name == "main":
    executor.start_polling(dp, skip_updates=True)
