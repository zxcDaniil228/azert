import os
import random
import sqlite3
from datetime import date

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

DB_PATH = os.getenv("DB_PATH", "azert.sqlite3")

QUESTIONS = [
    ("Сколько будет 7 × 8?", ["54", "56", "64"], 1),
    ("Какая планета известна как Красная планета?", ["Венера", "Марс", "Юпитер"], 1),
    ("Сколько дней в високосном году?", ["365", "366", "367"], 1),
    ("Какой океан самый большой?", ["Атлантический", "Индийский", "Тихий"], 2),
    ("Сколько сторон у шестиугольника?", ["5", "6", "8"], 1),
]

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            points INTEGER NOT NULL DEFAULT 0,
            last_bonus TEXT
        )""")

def ensure_user(user_id, username):
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "INSERT INTO users(user_id, username) VALUES(?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username",
            (user_id, username or "Игрок")
        )

def add_points(user_id, points):
    with sqlite3.connect(DB_PATH) as con:
        con.execute("UPDATE users SET points = points + ? WHERE user_id = ?", (points, user_id))

def get_points(user_id):
    with sqlite3.connect(DB_PATH) as con:
        row = con.execute("SELECT points FROM users WHERE user_id=?", (user_id,)).fetchone()
        return row[0] if row else 0

def leaderboard():
    with sqlite3.connect(DB_PATH) as con:
        return con.execute(
            "SELECT username, points FROM users ORDER BY points DESC LIMIT 10"
        ).fetchall()

def claim_bonus(user_id):
    today = date.today().isoformat()
    with sqlite3.connect(DB_PATH) as con:
        row = con.execute("SELECT last_bonus FROM users WHERE user_id=?", (user_id,)).fetchone()
        if row and row[0] == today:
            return False
        con.execute("UPDATE users SET points=points+20, last_bonus=? WHERE user_id=?", (today, user_id))
        return True

def keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎮 Викторина"), KeyboardButton(text="🏆 Рейтинг")],
            [KeyboardButton(text="🎁 Ежедневный бонус"), KeyboardButton(text="👤 Мой профиль")],
        ],
        resize_keyboard=True
    )

dp = Dispatcher()

@dp.message(CommandStart())
async def start(message: Message):
    ensure_user(message.from_user.id, message.from_user.username or message.from_user.full_name)
    await message.answer(
        "Привет! Я azert — бот с викторинами и соревнованием за баллы.\\n"
        "Выбирай действие в меню 👇",
        reply_markup=keyboard()
    )

@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer("Команды: /start — меню, /me — профиль, /top — рейтинг.")

@dp.message(Command("me"))
@dp.message(F.text == "👤 Мой профиль")
async def profile(message: Message):
    ensure_user(message.from_user.id, message.from_user.username or message.from_user.full_name)
    await message.answer(f"👤 Твой счёт: {get_points(message.from_user.id)} баллов.")

@dp.message(Command("top"))
@dp.message(F.text == "🏆 Рейтинг")
async def top(message: Message):
    rows = leaderboard()
    if not rows:
        await message.answer("Пока рейтинг пуст.")
        return
    text = "🏆 ТОП игроков\\n"
    for i, (name, points) in enumerate(rows, 1):
        text += f"{i}. {name}: {points} баллов\\n"
    await message.answer(text)

@dp.message(F.text == "🎁 Ежедневный бонус")
async def bonus(message: Message):
    ensure_user(message.from_user.id, message.from_user.username or message.from_user.full_name)
    if claim_bonus(message.from_user.id):
        await message.answer("🎁 Бонус получен: +20 баллов! Заходи завтра.")
    else:
        await message.answer("Ты уже забрал сегодняшний бонус. Возвращайся завтра!")

@dp.message(F.text == "🎮 Викторина")
async def quiz(message: Message):
    ensure_user(message.from_user.id, message.from_user.username or message.from_user.full_name)
    question, options, correct = random.choice(QUESTIONS)
    # Store one active question per user in memory for this prototype.
    active[message.from_user.id] = (options, correct)
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=option, callback_data=f"answer:{i}")]
        for i, option in enumerate(options)
    ])
    await message.answer(f"❓ {question}", reply_markup=markup)

active = {}

@dp.callback_query(F.data.startswith("answer:"))
async def answer(callback):
    item = active.pop(callback.from_user.id, None)
    if not item:
        await callback.answer("Начни новую викторину.", show_alert=True)
        return
    options, correct = item
    chosen = int(callback.data.split(":")[1])
    if chosen == correct:
        add_points(callback.from_user.id, 10)
        await callback.message.edit_text("✅ Верно! +10 баллов.")
    else:
        await callback.message.edit_text(f"❌ Неверно. Правильный ответ: {options[correct]}.")
    await callback.answer()

async def main():
    init_db()
    bot = Bot(TOKEN)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
