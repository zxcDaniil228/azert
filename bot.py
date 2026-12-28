
import os
import random
import sqlite3
import asyncio
from datetime import date

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery, ReplyKeyboardMarkup,
    KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
)

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

DB_PATH = os.getenv("DB_PATH", "azert.sqlite3")

QUESTIONS = [
    ("Сколько будет 7 × 8?", ["54", "56", "64"], 1),
    ("Какая планета — Красная планета?", ["Венера", "Марс", "Юпитер"], 1),
    ("Сколько дней в високосном году?", ["365", "366", "367"], 1),
    ("Какой океан самый большой?", ["Атлантический", "Индийский", "Тихий"], 2),
    ("Сколько сторон у шестиугольника?", ["5", "6", "8"], 1),
    ("Сколько будет 12 × 12?", ["124", "144", "164"], 1),
    ("Столица Италии?", ["Мадрид", "Рим", "Париж"], 1),
    ("Сколько континентов на Земле?", ["5", "6", "7"], 2),
    ("Какой газ нужен человеку для дыхания?", ["Кислород", "Азот", "Гелий"], 0),
    ("Сколько минут в одном часе?", ["50", "60", "70"], 1),
    ("Самое большое животное на Земле?", ["Слон", "Синий кит", "Жираф"], 1),
    ("Сколько будет 9 × 9?", ["72", "81", "99"], 1),
]

ACHIEVEMENTS = {
    "first_game": ("🎮 Первый шаг", "Сыграй в первую игру"),
    "ten_games": ("🔥 Игрок", "Сыграй 10 игр"),
    "hundred_points": ("⭐ Первая сотня", "Набери 100 баллов"),
    "thousand_points": ("🏆 Тысячник", "Набери 1000 баллов"),
    "level_five": ("🚀 Опытный", "Достигни 5 уровня"),
    "rich": ("🪙 Богач", "Собери 100 монет"),
}

active = {}
dp = Dispatcher()


def db():
    return sqlite3.connect(DB_PATH)


def init_db():
    with db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                points INTEGER NOT NULL DEFAULT 0,
                last_bonus TEXT
            )
        """)

        columns = {
            row[1] for row in con.execute("PRAGMA table_info(users)")
        }

        if "coins" not in columns:
            con.execute("ALTER TABLE users ADD COLUMN coins INTEGER DEFAULT 0")
        if "xp" not in columns:
            con.execute("ALTER TABLE users ADD COLUMN xp INTEGER DEFAULT 0")
        if "games" not in columns:
            con.execute("ALTER TABLE users ADD COLUMN games INTEGER DEFAULT 0")

        con.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                user_id INTEGER,
                achievement TEXT,
                PRIMARY KEY (user_id, achievement)
            )
        """)


def ensure_user(user_id, username):
    with db() as con:
        con.execute(
            """INSERT INTO users(user_id, username)
            VALUES(?, ?)
            ON CONFLICT(user_id) DO UPDATE SET username=excluded.username""",
            (user_id, username or "Игрок")
        )


def get_user(user_id):
    with db() as con:
        return con.execute(
            "SELECT points, coins, xp, games FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()


def level_from_xp(xp):
    return xp // 100 + 1


def reward(user_id, points=0, coins=0, xp=0, game=False):
    with db() as con:
        con.execute("""
            UPDATE users
            SET points=points+?,
                coins=coins+?,
                xp=xp+?,
                games=games+?
            WHERE user_id=?
        """, (points, coins, xp, int(game), user_id))

    return check_achievements(user_id)


def check_achievements(user_id):
    user = get_user(user_id)
    if not user:
        return []

    points, coins, xp, games = user
    level = level_from_xp(xp)

    conditions = {
        "first_game": games >= 1,
        "ten_games": games >= 10,
        "hundred_points": points >= 100,
        "thousand_points": points >= 1000,
        "level_five": level >= 5,
        "rich": coins >= 100,
    }

    unlocked = []

    with db() as con:
        for key, condition in conditions.items():
            if condition:
                cursor = con.execute(
                    "INSERT OR IGNORE INTO achievements VALUES (?, ?)",
                    (user_id, key)
                )
                if cursor.rowcount:
                    unlocked.append(ACHIEVEMENTS[key][0])

    return unlocked


def achievement_text(unlocked):
    if not unlocked:
        return ""
    return "\n\n🏅 Новое достижение:\n" + "\n".join(unlocked)


def leaderboard():
    with db() as con:
        return con.execute(
            "SELECT username, points FROM users ORDER BY points DESC LIMIT 10"
        ).fetchall()


def claim_bonus(user_id):
    today = date.today().isoformat()
    with db() as con:
        row = con.execute(
            "SELECT last_bonus FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

        if row and row[0] == today:
            return False

        con.execute("""
            UPDATE users
            SET points=points+20,
                coins=coins+10,
                xp=xp+15,
                last_bonus=?
            WHERE user_id=?
        """, (today, user_id))

        return True


def keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎮 Игры")],
            [KeyboardButton(text="👤 Мой профиль"),
             KeyboardButton(text="🏆 Рейтинг")],
            [KeyboardButton(text="🛒 Магазин"),
             KeyboardButton(text="🎁 Ежедневный бонус")],
            [KeyboardButton(text="🏅 Достижения")]
        ],
        resize_keyboard=True
    )
def games_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎯 Угадай число")],
            [KeyboardButton(text="🎮 Викторина")],
            [KeyboardButton(text="🔤 Угадай слово")],
            [KeyboardButton(text="✊ Камень, ножницы, бумага")],
            [KeyboardButton(text="🧮 Математический спринт")],
            [KeyboardButton(text="🧠 Найди пару")],
            [KeyboardButton(text="❓ Загадки")],
            [KeyboardButton(text="🍀 Удача дня")],
            [KeyboardButton(text="🔠 Перемешанные буквы")],
            [KeyboardButton(text="📈 Больше или меньше")],
            [KeyboardButton(text="⬅️ Главное меню")]
        ],
        resize_keyboard=True
    )
@dp.message(F.text == "🎮 Игры")
async def open_games(message: Message):
    await message.answer(
        "🎮 AZERT — ВЫБИРАЙ ИГРУ!\n\n"
        "Выбери одну из 10 игр и получай награды!",
        reply_markup=games_keyboard()
    )


@dp.message(F.text == "⬅️ Главное меню")
async def back_to_main(message: Message):
    await message.answer(
        "🏠 Главное меню AZERT",
        reply_markup=keyboard()
    )
    
@dp.message(CommandStart())
async def start(message: Message):
    ensure_user(
        message.from_user.id,
        message.from_user.username or message.from_user.full_name
    )
    await message.answer(
        "🔥 Добро пожаловать в AZERT!\n\n"
        "Играй, зарабатывай баллы и монеты, "
        "получай опыт и открывай достижения!\n\n"
        "Выбирай игру 👇",
        reply_markup=keyboard()
    )


@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "Команды:\n"
        "/start — главное меню\n"
        "/me — профиль\n"
        "/top — рейтинг"
    )


@dp.message(Command("me"))
@dp.message(F.text == "👤 Мой профиль")
async def profile(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    points, coins, xp, games = get_user(user_id)
    level = level_from_xp(xp)
    next_level = 100 - xp % 100

    await message.answer(
        "👤 ТВОЙ ПРОФИЛЬ AZERT\n\n"
        f"⭐ Баллы: {points}\n"
        f"🪙 Монеты: {coins}\n"
        f"✨ Опыт: {xp} XP\n"
        f"🚀 Уровень: {level}\n"
        f"📈 До следующего уровня: {next_level} XP\n"
        f"🎮 Сыграно игр: {games}"
    )


@dp.message(Command("top"))
@dp.message(F.text == "🏆 Рейтинг")
async def top(message: Message):
    rows = leaderboard()
    if not rows:
        await message.answer("Пока рейтинг пуст.")
        return

    result = "🏆 ТОП-10 ИГРОКОВ AZERT\n\n"
    for i, (name, points) in enumerate(rows, 1):
        result += f"{i}. {name}: {points} баллов\n"

    await message.answer(result)


@dp.message(F.text == "🎁 Ежедневный бонус")
async def bonus(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)

    if claim_bonus(user_id):
        unlocked = check_achievements(user_id)
        await message.answer(
            "🎁 Ежедневный бонус получен!\n\n"
            "+20 баллов\n+10 монет\n+15 XP"
            + achievement_text(unlocked)
        )
    else:
        await message.answer("Ты уже забрал сегодняшний бонус. Возвращайся завтра!")


@dp.message(F.text == "🎮 Викторина")
async def quiz(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)

    question, options, correct = random.choice(QUESTIONS)
    active[user_id] = ("quiz", options, correct)

    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=option,
            callback_data=f"quiz:{i}"
        )]
        for i, option in enumerate(options)
    ])

    await message.answer(f"❓ {question}", reply_markup=markup)


@dp.callback_query(F.data.startswith("quiz:"))
async def answer_quiz(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.pop(user_id, None)

    if not item or item[0] != "quiz":
        await callback.answer("Начни новую викторину.", show_alert=True)
        return

    _, options, correct = item
    chosen = int(callback.data.split(":")[1])

    if chosen == correct:
        unlocked = reward(user_id, points=10, coins=5, xp=10, game=True)
        await callback.message.edit_text(
            "✅ Правильно!\n\n+10 баллов\n+5 монет\n+10 XP"
            + achievement_text(unlocked)
        )
    else:
        unlocked = reward(user_id, xp=3, game=True)
        await callback.message.edit_text(
            f"❌ Неверно.\nПравильный ответ: {options[correct]}.\n\n"
            "+3 XP за участие."
            + achievement_text(unlocked)
        )

    await callback.answer()


@dp.message(F.text == "🎯 Угадай число")
async def guess_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)

    number = random.randint(1, 5)
    active[user_id] = ("guess", number)

    buttons = [
        [InlineKeyboardButton(text=str(i), callback_data=f"guess:{i}")
         for i in range(1, 6)]
    ]

    await message.answer(
        "🎯 Я загадал число от 1 до 5.\nПопробуй угадать!",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )


@dp.callback_query(F.data.startswith("guess:"))
async def guess_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.pop(user_id, None)

    if not item or item[0] != "guess":
        await callback.answer("Начни новую игру.", show_alert=True)
        return

    number = item[1]
    chosen = int(callback.data.split(":")[1])

    if chosen == number:
        unlocked = reward(user_id, points=20, coins=10, xp=20, game=True)
        await callback.message.edit_text(
            f"🎉 Ты угадал! Это было число {number}!\n\n"
            "+20 баллов\n+10 монет\n+20 XP"
            + achievement_text(unlocked)
        )
    else:
        unlocked = reward(user_id, xp=5, game=True)
        await callback.message.edit_text(
            f"😅 Не угадал! Я загадал число {number}.\n\n"
            "+5 XP за участие."
            + achievement_text(unlocked)
        )

    await callback.answer()


@dp.message(F.text == "🏅 Достижения")
async def achievements(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    check_achievements(user_id)

    with db() as con:
        rows = con.execute(
            "SELECT achievement FROM achievements WHERE user_id=?",
            (user_id,)
        ).fetchall()

    unlocked = {row[0] for row in rows}
    result = "🏅 ДОСТИЖЕНИЯ AZERT\n\n"

    for key, (name, description) in ACHIEVEMENTS.items():
        status = "✅" if key in unlocked else "🔒"
        result += f"{status} {name}\n{description}\n\n"

    await message.answer(result)


async def main():
    init_db()
    bot = Bot(TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
