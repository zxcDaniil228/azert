
import os
import random
import sqlite3
import asyncio
import json
from datetime import date, datetime, timedelta

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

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
    ("Сколько континентов обычно выделяют в школьной географии России?", ["5", "6", "7"], 2),
    ("Какой газ составляет большую часть атмосферы Земли?", ["Кислород", "Азот", "Углекислый газ"], 1),
    ("Сколько минут в одном часе?", ["50", "60", "70"], 1),
    ("Самое большое животное на Земле?", ["Слон", "Синий кит", "Жираф"], 1),
    ("Сколько будет 9 × 9?", ["72", "81", "99"], 1),
    ("Как называется переход вещества из жидкого состояния в газообразное?", ["Конденсация", "Испарение", "Кристаллизация"], 1),
    ("Какой элемент имеет химический символ Fe?", ["Фтор", "Железо", "Фосфор"], 1),
    ("Какова скорость света в вакууме примерно?", ["300 тыс. км/с", "30 тыс. км/с", "3 млн км/с"], 0),
    ("Какая часть клетки содержит основную часть наследственной информации?", ["Ядро", "Мембрана", "Рибосома"], 0),
    ("Кто сформулировал три закона движения?", ["Исаак Ньютон", "Альберт Эйнштейн", "Никола Тесла"], 0),
    ("Как называется самая близкая к Солнцу планета?", ["Венера", "Меркурий", "Марс"], 1),
    ("Чему равна сумма углов треугольника в евклидовой геометрии?", ["90°", "180°", "360°"], 1),
    ("Какой орган вырабатывает инсулин?", ["Печень", "Поджелудочная железа", "Почки"], 1),
    ("Какой из этих языков относится к романской группе?", ["Немецкий", "Испанский", "Польский"], 1),
    ("Как называется наука о землетрясениях?", ["Сейсмология", "Экология", "Метеорология"], 0),
    ("Какой металл жидкий при комнатной температуре?", ["Ртуть", "Алюминий", "Медь"], 0),
    ("Какое число является простым?", ["21", "29", "39"], 1),
    ("Как называется единица измерения электрического сопротивления?", ["Вольт", "Ом", "Ампер"], 1),
    ("Какой слой атмосферы содержит основную часть озонового слоя?", ["Тропосфера", "Стратосфера", "Мезосфера"], 1),
    ("Кто написал роман «Преступление и наказание»?", ["Лев Толстой", "Фёдор Достоевский", "Иван Тургенев"], 1),
    ("Как называется процесс деления клетки на две генетически сходные клетки?", ["Мейоз", "Митоз", "Фотосинтез"], 1),
    ("Какой газ растения поглощают при фотосинтезе?", ["Кислород", "Углекислый газ", "Водород"], 1),
    ("Чему равен квадратный корень из 196?", ["12", "14", "16"], 1),
    ("Какая частица имеет отрицательный электрический заряд?", ["Протон", "Нейтрон", "Электрон"], 2),
    ("Как называется самая длинная река Южной Америки?", ["Амазонка", "Парана", "Ориноко"], 0),
    ("Какой учёный предложил гелиоцентрическую модель мира?", ["Коперник", "Птолемей", "Галилей"], 0),
    ("Какой витамин организм может синтезировать в коже под действием солнечного света?", ["Витамин C", "Витамин D", "Витамин B12"], 1),
    ("Как называется число под знаком корня в выражении √49?", ["Основание", "Подкоренное выражение", "Показатель степени"], 1),
    ("Сколько хромосом обычно содержит ядро соматической клетки человека?", ["23", "46", "48"], 1),
    ("Какой океан омывает восточное побережье Африки?", ["Атлантический", "Индийский", "Северный Ледовитый"], 1),
    ("Как называется точка пересечения медиан треугольника?", ["Ортоцентр", "Центроид", "Инцентр"], 1),
    ("Какой химический элемент обозначается символом Na?", ["Натрий", "Неон", "Никель"], 0),
    ("Как называется изменение направления распространения волны при переходе в другую среду?", ["Дифракция", "Преломление", "Интерференция"], 1),
    ("Какой математик известен теоремой о прямоугольном треугольнике?", ["Пифагор", "Евклид", "Архимед"], 0),
    ("Какой из этих процессов выделяет энергию в звёздах главной последовательности?", ["Ядерный синтез", "Химическое горение", "Радиоактивный распад"], 0),
    ("Как называется минимальная единица информации в двоичной системе?", ["Байт", "Бит", "Килобайт"], 1),
    ("Какой протокол обычно используется для защищённой передачи веб-страниц?", ["HTTP", "HTTPS", "FTP"], 1),
    ("Что измеряется в фарадах?", ["Ёмкость", "Индуктивность", "Сопротивление"], 0),
    ("Как называется явление наложения волн с усилением или ослаблением?", ["Интерференция", "Поляризация", "Дисперсия"], 0),
    ("Какой закон связывает напряжение, ток и сопротивление?", ["Закон Ома", "Закон Архимеда", "Закон Паскаля"], 0),
    ("Какой тип памяти обычно теряет данные после отключения питания?", ["ПЗУ", "ОЗУ", "Флеш-память"], 1),
    ("Сколько бит содержит один байт в современной стандартной системе?", ["4", "8", "16"], 1),
    ("Как называется отношение полезной работы к затраченной энергии?", ["Мощность", "КПД", "Импульс"], 1),
]

# 50 достижений. Секретные не показываются до разблокировки.
ACHIEVEMENTS = {
    # Игры
    "first_game": ("🎮 Первый шаг", "Сыграй в первую игру", "common", "games", 1, False),
    "games_5": ("🕹️ Разминка", "Сыграй 5 игр", "common", "games", 5, False),
    "ten_games": ("🔥 Игрок", "Сыграй 10 игр", "common", "games", 10, False),
    "games_25": ("💪 Завсегдатай", "Сыграй 25 игр", "rare", "games", 25, False),
    "games_50": ("🎯 Серьёзный игрок", "Сыграй 50 игр", "rare", "games", 50, False),
    "games_100": ("👑 Ветеран", "Сыграй 100 игр", "epic", "games", 100, False),
    "games_250": ("💎 Игровая машина", "Сыграй 250 игр", "epic", "games", 250, False),
    "games_500": ("🌌 Легенда AZERT", "Сыграй 500 игр", "legendary", "games", 500, False),
    "games_1000": ("♾️ Бессмертный игрок", "Сыграй 1000 игр", "legendary", "games", 1000, True),
    "games_2000": ("🪐 За гранью", "Сыграй 2000 игр", "mythic", "games", 2000, True),
    # Баллы
    "hundred_points": ("⭐ Первая сотня", "Набери 100 баллов", "common", "points", 100, False),
    "points_250": ("✨ Начинающий чемпион", "Набери 250 баллов", "common", "points", 250, False),
    "points_500": ("🌟 Полтысячи", "Набери 500 баллов", "rare", "points", 500, False),
    "thousand_points": ("🏆 Тысячник", "Набери 1000 баллов", "rare", "points", 1000, False),
    "points_2500": ("🥇 Золотой запас", "Набери 2500 баллов", "epic", "points", 2500, False),
    "points_5000": ("🚀 Пять тысяч", "Набери 5000 баллов", "epic", "points", 5000, False),
    "points_10000": ("💠 Десять тысяч", "Набери 10000 баллов", "legendary", "points", 10000, False),
    "points_25000": ("🌠 Космический счёт", "Набери 25000 баллов", "mythic", "points", 25000, True),
    # Опыт и уровни
    "xp_100": ("📘 Ученик", "Получи 100 XP", "common", "xp", 100, False),
    "xp_500": ("📗 Практик", "Получи 500 XP", "rare", "xp", 500, False),
    "xp_1000": ("📙 Знаток", "Получи 1000 XP", "rare", "xp", 1000, False),
    "xp_2500": ("📕 Эксперт", "Получи 2500 XP", "epic", "xp", 2500, False),
    "xp_5000": ("🧠 Гений", "Получи 5000 XP", "legendary", "xp", 5000, False),
    "level_five": ("🚀 Опытный", "Достигни 5 уровня", "rare", "level", 5, False),
    "level_10": ("⚡ Мастер", "Достигни 10 уровня", "epic", "level", 10, False),
    "level_15": ("🌋 Грандмастер", "Достигни 15 уровня", "epic", "level", 15, False),
    "level_20": ("👑 Абсолют", "Достигни 20 уровня", "legendary", "level", 20, False),
    "level_30": ("🛸 Вне системы", "Достигни 30 уровня", "mythic", "level", 30, True),
    # Монеты
    "rich": ("🪙 Богач", "Собери 100 монет", "common", "coins", 100, False),
    "coins_250": ("💵 Копилка", "Собери 250 монет", "common", "coins", 250, False),
    "coins_500": ("💰 Капитал", "Собери 500 монет", "rare", "coins", 500, False),
    "coins_1000": ("🤑 Магнат", "Собери 1000 монет", "epic", "coins", 1000, False),
    "coins_2500": ("🏦 Казначей", "Собери 2500 монет", "legendary", "coins", 2500, False),
    "coins_5000": ("💎 Золотая жила", "Собери 5000 монет", "mythic", "coins", 5000, True),
    # Ежедневные бонусы
    "first_bonus": ("🎁 Первый подарок", "Забери ежедневный бонус", "common", "bonus_total", 1, False),
    "bonus_streak_3": ("🌅 Три дня подряд", "Забирай бонус 3 дня подряд", "common", "bonus_streak", 3, False),
    "bonus_streak_7": ("📅 Неделя привычки", "Забирай бонус 7 дней подряд", "rare", "bonus_streak", 7, False),
    "bonus_streak_14": ("🗓️ Две недели", "Забирай бонус 14 дней подряд", "epic", "bonus_streak", 14, False),
    "bonus_streak_30": ("☀️ Месяц с AZERT", "Забирай бонус 30 дней подряд", "legendary", "bonus_streak", 30, True),
    "bonus_streak_100": ("🌞 Солнечная серия", "Забирай бонус 100 дней подряд", "mythic", "bonus_streak", 100, True),
    # Победы
    "first_win": ("🏅 Первая победа", "Победи в первой игре", "common", "wins", 1, False),
    "wins_10": ("🥉 Десять побед", "Одержи 10 побед", "rare", "wins", 10, False),
    "wins_25": ("🥈 Победная серия", "Одержи 25 побед", "rare", "wins", 25, False),
    "wins_50": ("🥇 Полсотни побед", "Одержи 50 побед", "epic", "wins", 50, False),
    "wins_100": ("🏆 Сотня побед", "Одержи 100 побед", "legendary", "wins", 100, False),
    # Коллекция
    "collector_5": ("🧩 Коллекционер", "Открой 5 достижений", "rare", "achievement_count", 5, False),
    "collector_10": ("🎖️ Охотник за наградами", "Открой 10 достижений", "epic", "achievement_count", 10, False),
    "collector_25": ("💫 Большая коллекция", "Открой 25 достижений", "legendary", "achievement_count", 25, False),
    "collector_40": ("🌌 Архивариус", "Открой 40 достижений", "mythic", "achievement_count", 40, True),
    # Секретные
    "secret_night_owl": ("🦉 Ночная сова", "Секретное достижение", "secret", "secret_night_owl", 1, True),
    "secret_lucky": ("🍀 Удача любит смелых", "Секретное достижение", "secret", "secret_lucky", 1, True),
}

RARITY_NAMES = {
    "common": "Обычные", "rare": "Редкие", "epic": "Эпические",
    "legendary": "Легендарные", "mythic": "Мифические", "secret": "Секретные"
}

SHOP_ITEMS = {
    "hint": ("💡 Подсказка", "Подсказка в следующей викторине", 30),
    "extra": ("❤️ Второй шанс", "Вторая попытка в игре «Угадай число»", 40),
    "double": ("⚡ Удвоитель", "Удвоит баллы, монеты и XP за следующую победу", 75),
}

active = {}
dp = Dispatcher()


def db():
    return sqlite3.connect(DB_PATH)


def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT, points INTEGER NOT NULL DEFAULT 0,
            last_bonus TEXT)""")
        columns = {row[1] for row in con.execute("PRAGMA table_info(users)")}
        additions = {
            "coins": "INTEGER DEFAULT 0", "xp": "INTEGER DEFAULT 0", "games": "INTEGER DEFAULT 0",
            "wins": "INTEGER DEFAULT 0", "bonus_streak": "INTEGER DEFAULT 0", "longest_streak": "INTEGER DEFAULT 0",
            "bonus_total": "INTEGER DEFAULT 0", "selected_title": "TEXT", "selected_frame": "TEXT"
        }
        for column, definition in additions.items():
            if column not in columns:
                con.execute(f"ALTER TABLE users ADD COLUMN {column} {definition}")
        con.execute("""CREATE TABLE IF NOT EXISTS achievements (
            user_id INTEGER, achievement TEXT, unlocked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, achievement))""")
        ach_cols = {row[1] for row in con.execute("PRAGMA table_info(achievements)")}
        if "unlocked_at" not in ach_cols:
            con.execute("ALTER TABLE achievements ADD COLUMN unlocked_at TEXT")
        con.execute("""CREATE TABLE IF NOT EXISTS inventory (
            user_id INTEGER NOT NULL,
            item TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (user_id, item)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS daily_tasks (
            user_id INTEGER NOT NULL,
            task_date TEXT NOT NULL,
            games INTEGER NOT NULL DEFAULT 0,
            wins INTEGER NOT NULL DEFAULT 0,
            points INTEGER NOT NULL DEFAULT 0,
            bonus INTEGER NOT NULL DEFAULT 0,
            claimed TEXT NOT NULL DEFAULT '',
            all_claimed INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (user_id, task_date)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS level_rewards (
            user_id INTEGER NOT NULL,
            level INTEGER NOT NULL,
            claimed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, level)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS streak_milestone_rewards (
            user_id INTEGER NOT NULL,
            milestone INTEGER NOT NULL,
            claimed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, milestone)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS friends (
            user_low INTEGER NOT NULL,
            user_high INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_low, user_high),
            CHECK (user_low < user_high)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS friend_requests (
            from_id INTEGER NOT NULL,
            to_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (from_id, to_id),
            CHECK (from_id != to_id)
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_friend_requests_to ON friend_requests(to_id)")
        con.execute("""CREATE TABLE IF NOT EXISTS duels (
            duel_id INTEGER PRIMARY KEY AUTOINCREMENT,
            challenger_id INTEGER NOT NULL,
            opponent_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            challenger_move TEXT,
            opponent_move TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_duels_players ON duels(challenger_id, opponent_id, status)")
        duel_columns = {row[1] for row in con.execute("PRAGMA table_info(duels)")}
        if "game_key" not in duel_columns:
            con.execute("ALTER TABLE duels ADD COLUMN game_key TEXT DEFAULT 'rps'")
        con.execute("""CREATE TABLE IF NOT EXISTS duel_runs (
            duel_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            game_key TEXT NOT NULL,
            streak INTEGER NOT NULL DEFAULT 0,
            question_json TEXT,
            finished INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (duel_id, user_id)
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            kind TEXT NOT NULL DEFAULT 'reward',
            game_name TEXT,
            points INTEGER NOT NULL DEFAULT 0,
            coins INTEGER NOT NULL DEFAULT 0,
            xp INTEGER NOT NULL DEFAULT 0,
            won INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_activity_user_date ON activity_log(user_id, created_at)")


def ensure_user(user_id, username):
    with db() as con:
        con.execute("""INSERT INTO users(user_id, username) VALUES(?, ?)
            ON CONFLICT(user_id) DO UPDATE SET username=excluded.username""",
            (user_id, username or "Игрок"))


def get_user(user_id):
    with db() as con:
        return con.execute("""SELECT points, coins, xp, games, wins, bonus_streak, bonus_total
            FROM users WHERE user_id=?""", (user_id,)).fetchone()


def level_from_xp(xp):
    return xp // 100 + 1


LEVEL_REWARDS = {
    2: (0, 20),
    3: (20, 30),
    5: (50, 50),
    10: (100, 100),
    15: (150, 150),
    20: (250, 250),
}


def grant_level_rewards(user_id, old_xp, new_xp):
    """Выдаёт награды за новые уровни ровно один раз."""
    old_level = level_from_xp(old_xp)
    new_level = level_from_xp(new_xp)
    granted = []
    with db() as con:
        for level, (points, coins) in LEVEL_REWARDS.items():
            if old_level < level <= new_level:
                cur = con.execute(
                    "INSERT OR IGNORE INTO level_rewards(user_id, level) VALUES (?, ?)",
                    (user_id, level)
                )
                if cur.rowcount:
                    con.execute(
                        "UPDATE users SET points=points+?, coins=coins+? WHERE user_id=?",
                        (points, coins, user_id)
                    )
                    granted.append(
                        (f"🚀 Новый уровень: {level}", f"+{points} баллов и +{coins} монет", "level_reward")
                    )
    return granted


def achievement_count(user_id):
    with db() as con:
        return con.execute("SELECT COUNT(*) FROM achievements WHERE user_id=?", (user_id,)).fetchone()[0]


PLAYER_TITLES = {
    "novice": "🌱 Новичок",
    "player": "🎮 Игрок",
    "experienced": "⚡ Опытный игрок",
    "champion": "🏆 Чемпион",
    "legend": "👑 Легенда AZERT",
}

PROFILE_FRAMES = {
    "none": "▫️ Без рамки",
    "bronze": "🟤 Бронзовая",
    "silver": "⚪ Серебряная",
    "gold": "🟡 Золотая",
    "diamond": "💎 Алмазная",
}

FRAME_REQUIREMENTS = {
    "none": 0,
    "bronze": 5,
    "silver": 10,
    "gold": 25,
    "diamond": 40,
}


def available_player_titles(user_id):
    """Возвращает только титулы, условия открытия которых выполнены."""
    user = get_user(user_id)
    if not user:
        return ["novice"]
    points, coins, xp, games, wins, streak, bonus_total = user
    achievements = achievement_count(user_id)
    level = level_from_xp(xp)
    available = ["novice"]
    if achievements >= 5 or games >= 10:
        available.append("player")
    if achievements >= 10 or wins >= 10 or level >= 5:
        available.append("experienced")
    if achievements >= 25 or wins >= 25 or level >= 10:
        available.append("champion")
    if achievements >= 40 or games >= 500 or level >= 20:
        available.append("legend")
    return available


def player_title(user_id):
    """Показывает выбранный открытый титул или лучший доступный по умолчанию."""
    available = available_player_titles(user_id)
    with db() as con:
        row = con.execute("SELECT selected_title FROM users WHERE user_id=?", (user_id,)).fetchone()
    if row and row[0] in available:
        return PLAYER_TITLES[row[0]]
    return PLAYER_TITLES[available[-1]]


def available_profile_frames(user_id):
    count = achievement_count(user_id)
    return [key for key, required in FRAME_REQUIREMENTS.items() if count >= required]


def selected_profile_frame(user_id):
    available = available_profile_frames(user_id)
    with db() as con:
        row = con.execute("SELECT selected_frame FROM users WHERE user_id=?", (user_id,)).fetchone()
    if row and row[0] in available:
        return row[0]
    return available[-1]


def title_keyboard(user_id):
    available = available_player_titles(user_id)
    with db() as con:
        row = con.execute("SELECT selected_title FROM users WHERE user_id=?", (user_id,)).fetchone()
    selected = row[0] if row and row[0] in available else available[-1]
    buttons = []
    for key in available:
        prefix = "✅ " if key == selected else ""
        buttons.append([InlineKeyboardButton(text=prefix + PLAYER_TITLES[key], callback_data=f"title:{key}")])

    available_frames = available_profile_frames(user_id)
    selected_frame = selected_profile_frame(user_id)
    buttons.append([InlineKeyboardButton(text="🖼️ ВЫБОР РАМКИ", callback_data="frame:info")])
    for key in available_frames:
        prefix = "✅ " if key == selected_frame else ""
        buttons.append([InlineKeyboardButton(
            text=prefix + PROFILE_FRAMES[key],
            callback_data=f"frame:{key}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def inventory_count(user_id, item):
    with db() as con:
        row = con.execute(
            "SELECT quantity FROM inventory WHERE user_id=? AND item=?",
            (user_id, item)
        ).fetchone()
    return row[0] if row else 0


def consume_item(user_id, item):
    """Атомарно использует один предмет, если он есть."""
    with db() as con:
        cur = con.execute(
            "UPDATE inventory SET quantity=quantity-1 "
            "WHERE user_id=? AND item=? AND quantity>0",
            (user_id, item)
        )
        return cur.rowcount == 1


def shop_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💡 Подсказка — {SHOP_ITEMS['hint'][2]} 🪙", callback_data="shop:hint")],
        [InlineKeyboardButton(text=f"❤️ Второй шанс — {SHOP_ITEMS['extra'][2]} 🪙", callback_data="shop:extra")],
        [InlineKeyboardButton(text=f"⚡ Удвоитель — {SHOP_ITEMS['double'][2]} 🪙", callback_data="shop:double")],
        [InlineKeyboardButton(text="🔄 Обновить магазин", callback_data="shop:refresh")]
    ])


def inventory_text(user_id):
    lines = []
    for key, (name, description, price) in SHOP_ITEMS.items():
        qty = inventory_count(user_id, key)
        lines.append(f"{name}: {qty} шт.\n{description}")
    return "🎒 ТВОЙ ИНВЕНТАРЬ AZERT\n\n" + "\n\n".join(lines)


def purchase_item(user_id, item):
    """Покупает предмет в одной транзакции, не допуская двойного списания."""
    if item not in SHOP_ITEMS:
        return False, None
    price = SHOP_ITEMS[item][2]
    with db() as con:
        cur = con.execute(
            "UPDATE users SET coins=coins-? WHERE user_id=? AND coins>=?",
            (price, user_id, price)
        )
        if cur.rowcount != 1:
            return False, "Недостаточно монет или профиль не найден."
        con.execute(
            "INSERT INTO inventory(user_id, item, quantity) VALUES (?, ?, 1) "
            "ON CONFLICT(user_id, item) DO UPDATE SET quantity=quantity+1",
            (user_id, item)
        )
    return True, None


def apply_double_reward(user_id, points, coins, xp):
    if consume_item(user_id, "double"):
        return points * 2, coins * 2, xp * 2, True
    return points, coins, xp, False


def check_achievements(user_id):
    user = get_user(user_id)
    if not user:
        return []
    points, coins, xp, games, wins, bonus_streak, bonus_total = user
    values = {
        "games": games, "points": points, "coins": coins, "xp": xp,
        "level": level_from_xp(xp), "wins": wins, "bonus_streak": bonus_streak,
        "bonus_total": bonus_total, "achievement_count": achievement_count(user_id),
        "secret_night_owl": int(0 <= datetime.now().hour <= 4),
        "secret_lucky": int(wins >= 7)
    }
    newly_unlocked = []
    with db() as con:
        for key, (name, description, rarity, metric, target, hidden) in ACHIEVEMENTS.items():
            if metric in values and values[metric] >= target:
                cur = con.execute(
                    "INSERT OR IGNORE INTO achievements(user_id, achievement) VALUES (?, ?)",
                    (user_id, key)
                )
                if cur.rowcount:
                    newly_unlocked.append((name, rarity))
    return newly_unlocked


def achievement_text(unlocked):
    if not unlocked:
        return ""
    lines = []
    for item in unlocked:
        if len(item) == 3:
            name, detail, rarity = item
            if rarity == "level_reward":
                lines.append(f"{name}!\n🎁 Награда за уровень: {detail}")
            elif rarity == "special_reward":
                lines.append(f"{name}!\n🎁 Особая награда за серию: {detail}")
            else:
                lines.append(f"{name} — {RARITY_NAMES.get(rarity, rarity)}")
        else:
            name, rarity = item
            lines.append(f"{name} — {RARITY_NAMES.get(rarity, rarity)}")
    return "\n\n🏅 НОВОЕ ДОСТИЖЕНИЕ / НАГРАДА!\n" + "\n".join(lines)


def reward(user_id, points=0, coins=0, xp=0, game=False, win=False, game_name=None):
    user = get_user(user_id)
    old_xp = user[2] if user else 0
    if not game_name:
        session = active.get(user_id)
        if session:
            game_name = {
                "quiz": "Викторина", "guess": "Угадай число", "word": "Угадай слово",
                "rps": "Камень, ножницы, бумага", "math": "Математический спринт",
                "memory": "Найди пару", "riddle": "Загадки", "scramble": "Перемешанные буквы",
                "higher": "Больше или меньше"
            }.get(session[0], session[0])
    with db() as con:
        con.execute("""UPDATE users SET points=points+?, coins=coins+?, xp=xp+?,
            games=games+?, wins=wins+? WHERE user_id=?""",
            (points, coins, xp, int(game), int(win), user_id))
        if points or coins or xp:
            con.execute("""INSERT INTO activity_log
                (user_id, kind, game_name, points, coins, xp, won)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, "game" if game else "reward", game_name, points, coins, xp, int(win)))
    new_xp = old_xp + xp
    level_notifications = grant_level_rewards(user_id, old_xp, new_xp)
    add_daily_progress(user_id, games=int(game), wins=int(win), points=points)
    return check_achievements(user_id) + level_notifications



DAILY_TASKS = [
    ("🎮 Сыграть в 2 игры", "games", 2, 20, 10),
    ("🏆 Одержать 1 победу", "wins", 1, 30, 15),
    ("⭐ Заработать 30 баллов", "points", 30, 40, 20),
    ("🎁 Забрать ежедневный бонус", "bonus", 1, 20, 10),
    ("🕹️ Сыграть в 5 игр", "games", 5, 50, 25),
]
DAILY_ALL_REWARD = (100, 50)

# Награды за серию ежедневных бонусов; цикл повторяется каждые 7 дней.
BONUS_STREAK_REWARDS = {
    1: (0, 10), 2: (0, 15), 3: (0, 20), 4: (0, 25),
    5: (0, 30), 6: (0, 40), 7: (50, 100),
}


def bonus_streak_reward(streak):
    day = ((max(1, streak) - 1) % 7) + 1
    return day, BONUS_STREAK_REWARDS[day]


def bonus_streak_text(user_id):
    with db() as con:
        row = con.execute("SELECT last_bonus, bonus_streak FROM users WHERE user_id=?", (user_id,)).fetchone()
    last_bonus, streak = row if row else (None, 0)
    today = date.today()
    last_date = date.fromisoformat(last_bonus) if last_bonus else None
    if last_date == today:
        claimed_day = ((max(1, streak) - 1) % 7) + 1
        current_day = (streak % 7) + 1
        status = "✅ Сегодняшний бонус уже получен"
    elif last_date == today - timedelta(days=1):
        claimed_day = ((max(1, streak) - 1) % 7) + 1
        current_day = (streak % 7) + 1
        status = "🎁 Забери бонус сегодня, чтобы продолжить серию"
    else:
        claimed_day = 0
        current_day = 1
        status = "🔥 Начни новую серию сегодня"
    lines = ["🎁 СЕРИЯ ЕЖЕДНЕВНЫХ НАГРАД AZERT", "", status, ""]
    for day, (points, coins) in BONUS_STREAK_REWARDS.items():
        if day == current_day:
            marker = "👉"
        elif claimed_day and day <= claimed_day:
            marker = "✅"
        else:
            marker = "▫️"
        reward = f"+{coins} монет" + (f" и +{points} баллов" if points else "")
        lines.append(f"{marker} День {day}: {reward}")
    lines.extend(["", "Если пропустить целый день, серия начнётся заново.", "После 7-го дня цикл наград повторяется."])
    return "\n".join(lines)


def ensure_daily_row(user_id):
    today = date.today().isoformat()
    with db() as con:
        con.execute(
            "INSERT OR IGNORE INTO daily_tasks(user_id, task_date) VALUES (?, ?)",
            (user_id, today)
        )
        row = con.execute(
            "SELECT games, wins, points, bonus, claimed, all_claimed "
            "FROM daily_tasks WHERE user_id=? AND task_date=?",
            (user_id, today)
        ).fetchone()
    return row


def add_daily_progress(user_id, games=0, wins=0, points=0, bonus=0):
    today = date.today().isoformat()
    with db() as con:
        con.execute(
            "INSERT OR IGNORE INTO daily_tasks(user_id, task_date) VALUES (?, ?)",
            (user_id, today)
        )
        con.execute(
            "UPDATE daily_tasks SET games=games+?, wins=wins+?, "
            "points=points+?, bonus=bonus+? WHERE user_id=? AND task_date=?",
            (games, wins, points, bonus, user_id, today)
        )


def daily_tasks_text(user_id):
    row = ensure_daily_row(user_id)
    games, wins, points, bonus, claimed_raw, all_claimed = row
    values = {"games": games, "wins": wins, "points": points, "bonus": bonus}
    claimed = {int(x) for x in claimed_raw.split(",") if x}
    lines = ["📜 ЕЖЕДНЕВНЫЕ ЗАДАНИЯ AZERT", "Прогресс обновляется автоматически. Сброс — каждый день.", ""]
    for i, (name, metric, target, reward_points, reward_coins) in enumerate(DAILY_TASKS):
        progress = min(values[metric], target)
        status = "✅ Получено" if i in claimed else ("🎁 Можно забрать" if progress >= target else "🔒 В процессе")
        lines.append(f"{i + 1}. {name}\n   {progress}/{target} · +{reward_points} баллов · +{reward_coins} монет\n   {status}")
    lines.extend(["", f"🏅 Общая награда за все 5: +{DAILY_ALL_REWARD[0]} баллов и +{DAILY_ALL_REWARD[1]} монет"])
    if all_claimed:
        lines.append("✅ Общая награда уже получена.")
    elif len(claimed) == len(DAILY_TASKS):
        lines.append("🎉 Все задания выполнены! Забери общую награду кнопкой ниже.")
    return "\n\n".join(lines)


def daily_tasks_keyboard(user_id):
    row = ensure_daily_row(user_id)
    games, wins, points, bonus, claimed_raw, all_claimed = row
    values = {"games": games, "wins": wins, "points": points, "bonus": bonus}
    claimed = {int(x) for x in claimed_raw.split(",") if x}
    buttons = []
    for i, (_, metric, target, _, _) in enumerate(DAILY_TASKS):
        if i not in claimed and values[metric] >= target:
            buttons.append([InlineKeyboardButton(text=f"🎁 Забрать награду за задание {i + 1}", callback_data=f"daily:{i}")])
    if len(claimed) == len(DAILY_TASKS) and not all_claimed:
        buttons.append([InlineKeyboardButton(text="🏅 Забрать общую награду", callback_data="daily:all")])
    buttons.append([InlineKeyboardButton(text="🔄 Обновить задания", callback_data="daily:refresh")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def leaderboard():
    with db() as con:
        return con.execute("SELECT username, points, COALESCE(longest_streak, 0) FROM users ORDER BY points DESC, longest_streak DESC LIMIT 10").fetchall()


def claim_bonus(user_id):
    today = date.today()
    today_s = today.isoformat()
    with db() as con:
        row = con.execute("SELECT last_bonus, xp FROM users WHERE user_id=?", (user_id,)).fetchone()
        if row and row[0] == today_s:
            return False
        old_xp = row[1] if row else 0
        previous = date.fromisoformat(row[0]) if row and row[0] else None
        if previous == today - timedelta(days=1):
            con.execute("UPDATE users SET bonus_streak=bonus_streak+1 WHERE user_id=?", (user_id,))
        else:
            con.execute("UPDATE users SET bonus_streak=1 WHERE user_id=?", (user_id,))
        streak_row = con.execute("SELECT bonus_streak FROM users WHERE user_id=?", (user_id,)).fetchone()
        streak = streak_row[0] if streak_row else 1
        streak_day, (extra_points, extra_coins) = bonus_streak_reward(streak)
        con.execute("""UPDATE users SET points=points+?, coins=coins+?, xp=xp+15,
            last_bonus=?, bonus_total=bonus_total+1 WHERE user_id=?""",
            (20 + extra_points, 10 + extra_coins, today_s, user_id))
        milestone_notifications = []
        streak_milestones = {
            14: (50, 100, "🗓️ Две недели с AZERT"),
            30: (150, 250, "☀️ Месяц с AZERT"),
            100: (500, 1000, "🌞 Легендарная серия AZERT"),
        }
        for milestone, (bonus_points, bonus_coins, title) in streak_milestones.items():
            if streak >= milestone:
                cur = con.execute(
                    "INSERT OR IGNORE INTO streak_milestone_rewards(user_id, milestone) VALUES (?, ?)",
                    (user_id, milestone)
                )
                if cur.rowcount:
                    con.execute(
                        "UPDATE users SET points=points+?, coins=coins+? WHERE user_id=?",
                        (bonus_points, bonus_coins, user_id)
                    )
                    milestone_notifications.append(
                        (title, f"+{bonus_points} баллов и +{bonus_coins} монет", "special_reward")
                    )
    add_daily_progress(user_id, points=20 + extra_points, bonus=1)
    with db() as con:
        con.execute("""INSERT INTO activity_log
            (user_id, kind, points, coins, xp)
            VALUES (?, 'bonus', ?, ?, 15)""",
            (user_id, 20 + extra_points, 10 + extra_coins))
    level_notifications = grant_level_rewards(user_id, old_xp, old_xp + 15)
    return True, milestone_notifications + level_notifications


def keyboard():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🎮 Игры")],
        [KeyboardButton(text="👤 Мой профиль"), KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="🏆 Рейтинг")],
        [KeyboardButton(text="🛒 Магазин"), KeyboardButton(text="🎒 Инвентарь")],
        [KeyboardButton(text="🎁 Ежедневный бонус"), KeyboardButton(text="🎁 Серия наград")],
        [KeyboardButton(text="📜 Ежедневные задания")],
        [KeyboardButton(text="👥 Друзья")],
        [KeyboardButton(text="🏅 Достижения")]
    ], resize_keyboard=True)


def games_keyboard():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🎯 Угадай число")], [KeyboardButton(text="🎮 Викторина")],
        [KeyboardButton(text="🔤 Угадай слово")], [KeyboardButton(text="✊ Камень, ножницы, бумага")],
        [KeyboardButton(text="🧮 Математический спринт")], [KeyboardButton(text="🧠 Найди пару")],
        [KeyboardButton(text="❓ Загадки")], [KeyboardButton(text="🍀 Удача дня")],
        [KeyboardButton(text="🔠 Перемешанные буквы")], [KeyboardButton(text="📈 Больше или меньше")],
        [KeyboardButton(text="🐍 Змейка"), KeyboardButton(text="🔢 2048")],
        [KeyboardButton(text="💎 Три в ряд")],
        [KeyboardButton(text="⬅️ Главное меню")]
    ], resize_keyboard=True)


@dp.message(F.text == "🎮 Игры")
async def open_games(message: Message):
    await message.answer("🎮 AZERT — ВЫБИРАЙ ИГРУ!\n\nТеперь доступно 13 игр. Выбирай и получай награды!", reply_markup=games_keyboard())


@dp.message(F.text == "⬅️ Главное меню")
async def back_to_main(message: Message):
    await message.answer("🏠 Главное меню AZERT", reply_markup=keyboard())


@dp.message(CommandStart())
async def start(message: Message):
    ensure_user(message.from_user.id, message.from_user.username or message.from_user.full_name)
    await message.answer("🔥 Добро пожаловать в AZERT!\n\nИграй, зарабатывай баллы и монеты, получай опыт и открывай достижения!\n\nВыбирай игру 👇", reply_markup=keyboard())


@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer("Команды:\n/start — главное меню\n/me — профиль\n/top — рейтинг\n/id — узнать свой Telegram ID\n/friends — друзья\n/friend_add ID — отправить заявку в друзья")


@dp.message(Command("stats"))
@dp.message(F.text == "📊 Статистика")
async def player_statistics(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    points, coins, xp, games, wins, bonus_streak, bonus_total = get_user(user_id)
    level = level_from_xp(xp)
    losses = max(0, games - wins)
    win_rate = (wins * 100 // games) if games else 0
    today = date.today()
    with db() as con:
        longest_streak_row = con.execute(
            "SELECT COALESCE(longest_streak, 0) FROM users WHERE user_id=?", (user_id,)
        ).fetchone()
        achievements = con.execute(
            "SELECT COUNT(*) FROM achievements WHERE user_id=?", (user_id,)
        ).fetchone()[0]
        friends = con.execute(
            "SELECT COUNT(*) FROM friends WHERE user_low=? OR user_high=?", (user_id, user_id)
        ).fetchone()[0]
        periods = {}
        for days in (7, 30):
            since = (today - timedelta(days=days - 1)).isoformat()
            periods[days] = con.execute("""
                SELECT COUNT(*), COALESCE(SUM(points),0), COALESCE(SUM(xp),0),
                       COALESCE(SUM(coins),0)
                FROM activity_log WHERE user_id=? AND date(created_at)>=?
            """, (user_id, since)).fetchone()
        daily = con.execute("""
            SELECT date(created_at), SUM(points), SUM(xp)
            FROM activity_log WHERE user_id=? AND date(created_at)>=?
            GROUP BY date(created_at) ORDER BY date(created_at)
        """, (user_id, (today - timedelta(days=6)).isoformat())).fetchall()
        game_rows = con.execute("""
            SELECT game_name,
                   SUM(CASE WHEN kind='game' THEN 1 ELSE 0 END),
                   SUM(won), SUM(points), SUM(xp)
            FROM activity_log
            WHERE user_id=? AND game_name IS NOT NULL
            GROUP BY game_name
            ORDER BY SUM(CASE WHEN kind='game' THEN 1 ELSE 0 END) DESC
        """, (user_id,)).fetchall()
        records = con.execute("""
            SELECT COALESCE(MAX(points),0), COALESCE(MAX(xp),0), COALESCE(MAX(coins),0)
            FROM activity_log WHERE user_id=?
        """, (user_id,)).fetchone()
        duel_stats = con.execute("""
            SELECT COUNT(*),
                COALESCE(SUM(CASE WHEN
                    (challenger_id=? AND (
                        (challenger_move='rock' AND opponent_move='scissors') OR
                        (challenger_move='scissors' AND opponent_move='paper') OR
                        (challenger_move='paper' AND opponent_move='rock')
                    )) OR
                    (opponent_id=? AND (
                        (opponent_move='rock' AND challenger_move='scissors') OR
                        (opponent_move='scissors' AND challenger_move='paper') OR
                        (opponent_move='paper' AND challenger_move='rock')
                    )) THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN challenger_move=opponent_move THEN 1 ELSE 0 END), 0)
            FROM duels WHERE status='finished' AND (challenger_id=? OR opponent_id=?)
        """, (user_id, user_id, user_id, user_id)).fetchone()
        recent_duels = con.execute("""
            SELECT challenger_id, opponent_id, challenger_move, opponent_move, created_at
            FROM duels WHERE status='finished' AND (challenger_id=? OR opponent_id=?)
            ORDER BY created_at DESC LIMIT 5
        """, (user_id, user_id)).fetchall()
    longest_streak = longest_streak_row[0] if longest_streak_row else 0
    duel_games, duel_wins, duel_draws = duel_stats
    duel_losses = max(0, duel_games - duel_wins - duel_draws)
    duel_rate = duel_wins * 100 // duel_games if duel_games else 0
    next_level = 100 - xp % 100
    daily_map = {row[0]: (row[1], row[2]) for row in daily}
    chart = []
    for offset in range(6, -1, -1):
        day = (today - timedelta(days=offset)).isoformat()
        day_points, day_xp = daily_map.get(day, (0, 0))
        chart.append(f"{day[5:]} {'▰' * min(10, day_points // 10)} +{day_points}⭐ / +{day_xp} XP")
    game_text = [
        f"• {name}: {count} стартов · {won or 0} побед · +{earned_points or 0}⭐ · +{earned_xp or 0} XP"
        for name, count, won, earned_points, earned_xp in game_rows[:10]
    ] or ["Статистика по играм начнёт собираться после обновления."]
    duel_text = []
    for challenger, opponent, cmove, omove, created in recent_duels:
        other_id = opponent if challenger == user_id else challenger
        if cmove == omove:
            result = "Ничья"
        else:
            won_by_challenger = (cmove, omove) in {("rock","scissors"),("scissors","paper"),("paper","rock")}
            result = "Победа" if (won_by_challenger == (challenger == user_id)) else "Поражение"
        duel_text.append(f"• {created[:16]} · соперник ID {other_id} · {result}")
    if not duel_text:
        duel_text = ["Завершённых дуэлей пока нет."]
    p7, p30 = periods[7], periods[30]
    text = (
        "📊 РАСШИРЕННАЯ СТАТИСТИКА AZERT\n\n"
        "👤 ТВОИ ПОКАЗАТЕЛИ\n"
        f"⭐ Баллы: {points}\n🪙 Монеты: {coins}\n✨ Опыт: {xp} XP\n"
        f"🚀 Уровень: {level} · до следующего: {next_level} XP\n\n"
        "🎮 ИГРОВАЯ АКТИВНОСТЬ\n"
        f"Сыграно игр: {games}\n🏆 Побед: {wins}\n❌ Поражений: {losses}\n"
        f"📈 Процент побед: {win_rate}%\n🔥 Лучшая серия ответов: {longest_streak}\n\n"
        "📅 ПОСЛЕДНИЕ 7 ДНЕЙ\n"
        f"Записей: {p7[0]} · +{p7[1]} баллов · +{p7[2]} XP · +{p7[3]} монет\n\n"
        "📅 ПОСЛЕДНИЕ 30 ДНЕЙ\n"
        f"Записей: {p30[0]} · +{p30[1]} баллов · +{p30[2]} XP · +{p30[3]} монет\n\n"
        "📈 ГРАФИК ПРОГРЕССА ЗА 7 ДНЕЙ\n" + "\n".join(chart) + "\n\n"
        "🎮 СТАТИСТИКА ПО ИГРАМ\n" + "\n".join(game_text) + "\n\n"
        "🏅 ЛИЧНЫЕ РЕКОРДЫ\n"
        f"Максимум за одну запись: +{records[0]} баллов · +{records[1]} XP · +{records[2]} монет\n"
        f"Лучшая серия ответов: {longest_streak}\n\n"
        "⚔️ ДУЭЛИ\n"
        f"Всего: {duel_games} · 🥇 Побед: {duel_wins} · 🤝 Ничьих: {duel_draws} · 😅 Поражений: {duel_losses}\n"
        f"🎯 Побед в дуэлях: {duel_rate}%\n" + "\n".join(duel_text) + "\n\n"
        "🎁 АКТИВНОСТЬ И КОЛЛЕКЦИЯ\n"
        f"Ежедневных бонусов получено: {bonus_total}\nТекущая серия бонусов: {bonus_streak} дн.\n"
        f"🏅 Достижения: {achievements}/{len(ACHIEVEMENTS)}\n👥 Друзей: {friends}"
    )
    await message.answer(text)

@dp.message(Command("me"))
@dp.message(F.text == "👤 Мой профиль")
async def profile(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    points, coins, xp, games, wins, streak, bonus_total = get_user(user_id)
    level = level_from_xp(xp)
    count = achievement_count(user_id)
    total = len(ACHIEVEMENTS)
    next_level = 100 - xp % 100
    await message.answer(
        "👤 ТВОЙ ПРОФИЛЬ AZERT\n\n"
        f"👑 Титул: {player_title(user_id)}\n"
        f"🖼️ Рамка: {PROFILE_FRAMES[selected_profile_frame(user_id)]}\n"
        f"⭐ Баллы: {points}\n🪙 Монеты: {coins}\n✨ Опыт: {xp} XP\n"
        f"🚀 Уровень: {level}\n📈 До следующего уровня: {next_level} XP\n"
        f"🎮 Сыграно игр: {games}\n🏆 Побед: {wins}\n"
        f"🎁 Серия бонусов: {streak} дн.\n🏅 Достижения: {count}/{total} ({count * 100 // total}%)",
        reply_markup=title_keyboard(user_id)
    )


@dp.callback_query(F.data.startswith("title:"))
async def select_player_title(callback: CallbackQuery):
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.username)
    title_key = callback.data.split(":", 1)[1]
    available = available_player_titles(user_id)
    if title_key not in PLAYER_TITLES or title_key not in available:
        await callback.answer("Этот титул ещё не открыт. Продолжай играть! 🔒", show_alert=True)
        return
    with db() as con:
        con.execute("UPDATE users SET selected_title=? WHERE user_id=?", (title_key, user_id))
    if callback.message and callback.message.text:
        import re
        updated_text = re.sub(r"👑 Титул: .*", f"👑 Титул: {PLAYER_TITLES[title_key]}", callback.message.text, count=1)
        await callback.message.edit_text(updated_text, reply_markup=title_keyboard(user_id))
    await callback.answer(f"Твой титул: {PLAYER_TITLES[title_key]}")


@dp.callback_query(F.data.startswith("frame:"))
async def select_profile_frame(callback: CallbackQuery):
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.username)
    frame_key = callback.data.split(":", 1)[1]
    if frame_key == "info":
        await callback.answer("Рамки открываются за достижения: 5, 10, 25 и 40. 🔒", show_alert=True)
        return
    available = available_profile_frames(user_id)
    if frame_key not in PROFILE_FRAMES or frame_key not in available:
        await callback.answer("Эта рамка ещё не открыта. Получай достижения! 🔒", show_alert=True)
        return
    with db() as con:
        con.execute("UPDATE users SET selected_frame=? WHERE user_id=?", (frame_key, user_id))
    if callback.message and callback.message.text:
        import re
        updated_text = re.sub(
            r"🖼️ Рамка: .*",
            f"🖼️ Рамка: {PROFILE_FRAMES[frame_key]}",
            callback.message.text,
            count=1
        )
        await callback.message.edit_text(updated_text, reply_markup=title_keyboard(user_id))
    await callback.answer(f"Выбрана рамка: {PROFILE_FRAMES[frame_key]}")


@dp.message(Command("top"))
@dp.message(F.text == "🏆 Рейтинг")
async def top(message: Message):
    rows = leaderboard()
    if not rows:
        await message.answer("Пока рейтинг пуст.")
        return
    result = "🏆 ТОП-10 ИГРОКОВ AZERT\n\n"
    for i, (name, points, longest_streak) in enumerate(rows, 1):
        result += f"{i}. {name}: {points} баллов · 🔥 рекорд серии: {longest_streak}\n"
    await message.answer(result)


@dp.message(F.text == "🛒 Магазин")
async def shop(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    user = get_user(user_id)
    await message.answer(
        "🛒 МАГАЗИН AZERT\n\n"
        f"Твой баланс: {user[1]} 🪙\n\n"
        "Выбирай полезные предметы. Покупки сохраняются в инвентаре.",
        reply_markup=shop_keyboard()
    )


@dp.message(F.text == "🎒 Инвентарь")
async def inventory(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    await message.answer(inventory_text(user_id))


@dp.callback_query(F.data.startswith("shop:"))
async def shop_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.username)
    action = callback.data.split(":", 1)[1]
    if action == "refresh":
        user = get_user(user_id)
        await callback.message.edit_text(
            f"🛒 МАГАЗИН AZERT\n\nТвой баланс: {user[1]} 🪙\n\n"
            "Выбирай полезные предметы. Покупки сохраняются в инвентаре.",
            reply_markup=shop_keyboard()
        )
        await callback.answer("Магазин обновлён")
        return
    success, error = purchase_item(user_id, action)
    if not success:
        await callback.answer(error or "Покупка не удалась", show_alert=True)
        return
    user = get_user(user_id)
    item_name = SHOP_ITEMS[action][0]
    await callback.message.edit_text(
        f"✅ Покупка успешна!\n\n{item_name} добавлен в инвентарь.\n"
        f"Остаток: {user[1]} 🪙\n\nОткрыть инвентарь: 🎒 Инвентарь",
        reply_markup=shop_keyboard()
    )
    await callback.answer("Предмет куплен!")


@dp.message(F.text == "🎁 Ежедневный бонус")
async def bonus(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    bonus_result = claim_bonus(user_id)
    if bonus_result:
        _, bonus_notifications = bonus_result
        unlocked = check_achievements(user_id) + bonus_notifications
        user = get_user(user_id)
        streak = user[5]
        streak_day, (extra_points, extra_coins) = bonus_streak_reward(streak)
        await message.answer(
            f"🎁 Ежедневный бонус получен!\n🔥 Серия: {streak} дн. · День {streak_day}/7\n\n"
            f"Базовая награда: +20 баллов, +10 монет, +15 XP\n"
            f"Награда серии: +{extra_points} баллов, +{extra_coins} монет"
            + achievement_text(unlocked)
        )
    else:
        await message.answer("Ты уже забрал сегодняшний бонус. Возвращайся завтра!")


@dp.message(F.text == "🎁 Серия наград")
async def bonus_streak_screen(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    await message.answer(bonus_streak_text(user_id))


@dp.message(F.text == "📜 Ежедневные задания")
async def daily_tasks(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    await message.answer(daily_tasks_text(user_id), reply_markup=daily_tasks_keyboard(user_id))


@dp.callback_query(F.data.startswith("daily:"))
async def daily_task_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.username)
    action = callback.data.split(":", 1)[1]
    if action == "refresh":
        await callback.message.edit_text(
            daily_tasks_text(user_id), reply_markup=daily_tasks_keyboard(user_id)
        )
        await callback.answer("Прогресс обновлён")
        return

    today = date.today().isoformat()
    with db() as con:
        con.execute(
            "INSERT OR IGNORE INTO daily_tasks(user_id, task_date) VALUES (?, ?)",
            (user_id, today)
        )
        row = con.execute(
            "SELECT games, wins, points, bonus, claimed, all_claimed "
            "FROM daily_tasks WHERE user_id=? AND task_date=?",
            (user_id, today)
        ).fetchone()
        games, wins, points, bonus, claimed_raw, all_claimed = row
        claimed = {int(x) for x in claimed_raw.split(",") if x}
        values = {"games": games, "wins": wins, "points": points, "bonus": bonus}

        if action == "all":
            if len(claimed) != len(DAILY_TASKS) or all_claimed:
                await callback.answer("Сначала забери все пять наград.", show_alert=True)
                return
            reward_points, reward_coins = DAILY_ALL_REWARD
            con.execute(
                "UPDATE users SET points=points+?, coins=coins+? WHERE user_id=?",
                (reward_points, reward_coins, user_id)
            )
            con.execute(
                "UPDATE daily_tasks SET all_claimed=1 WHERE user_id=? AND task_date=?",
                (user_id, today)
            )
        else:
            try:
                task_index = int(action)
            except ValueError:
                await callback.answer("Неизвестное задание.", show_alert=True)
                return
            if not 0 <= task_index < len(DAILY_TASKS):
                await callback.answer("Неизвестное задание.", show_alert=True)
                return
            _, metric, target, reward_points, reward_coins = DAILY_TASKS[task_index]
            if task_index in claimed:
                await callback.answer("Эта награда уже получена.", show_alert=True)
                return
            if values[metric] < target:
                await callback.answer("Задание ещё не выполнено.", show_alert=True)
                return
            claimed.add(task_index)
            claimed_text = ",".join(str(x) for x in sorted(claimed))
            con.execute(
                "UPDATE daily_tasks SET claimed=? WHERE user_id=? AND task_date=?",
                (claimed_text, user_id, today)
            )
            con.execute(
                "UPDATE users SET points=points+?, coins=coins+? WHERE user_id=?",
                (reward_points, reward_coins, user_id)
            )

    await callback.message.edit_text(
        daily_tasks_text(user_id), reply_markup=daily_tasks_keyboard(user_id)
    )
    await callback.answer("Награда получена! 🎉")




def record_answer_streak(user_id, streak):
    with db() as con:
        con.execute(
            "UPDATE users SET longest_streak=MAX(COALESCE(longest_streak, 0), ?) WHERE user_id=?",
            (streak, user_id)
        )


def build_quiz_bank():
    """Формирует викторину из общих знаний без дублирования математического режима."""
    bank = {"easy": [], "medium": [], "hard": []}

    # Убираем из старой базы вопросы, которые по сути являются математическими.
    math_markers = ("×", "квадратный корень", "сумма углов", "простым?", "медиан", "теорем")
    for question in QUESTIONS:
        if not any(marker in question[0].lower() for marker in math_markers):
            bank["easy" if len(bank["easy"]) < 20 else ("medium" if len(bank["medium"]) < 20 else "hard")].append(question)

    # Новые вопросы: технологии, космос, история, география, природа, культура и наука.
    extra_easy = [
        ("Как называется наша галактика?", ["Млечный Путь", "Андромеда", "Сомбреро"], 0),
        ("Какой город является столицей Японии?", ["Пекин", "Токио", "Сеул"], 1),
        ("Какое животное называют царём зверей?", ["Тигр", "Лев", "Медведь"], 1),
        ("Как называется спутник Земли?", ["Фобос", "Луна", "Европа"], 1),
        ("Какой цвет получится при смешении синего и жёлтого?", ["Зелёный", "Фиолетовый", "Оранжевый"], 0),
        ("Как называется прибор для измерения температуры?", ["Барометр", "Термометр", "Компас"], 1),
        ("На каком материке находится Египет?", ["Африка", "Австралия", "Южная Америка"], 0),
        ("Какое дерево даёт жёлуди?", ["Берёза", "Дуб", "Клён"], 1),
        ("Как называется замёрзшая вода?", ["Пар", "Лёд", "Роса"], 1),
        ("Какой праздник отмечают 1 января?", ["День знаний", "Новый год", "День России"], 1),
        ("Как называется искусство создания изображений фотографией?", ["Фотография", "Скульптура", "Архитектура"], 0),
        ("Какой из этих видов спорта играют ракеткой и воланом?", ["Теннис", "Бадминтон", "Хоккей"], 1),
        ("Как называется детёныш лошади?", ["Телёнок", "Жеребёнок", "Ягнёнок"], 1),
        ("Какой океан самый большой?", ["Атлантический", "Индийский", "Тихий"], 2),
        ("Как называется устройство для ввода текста в компьютер?", ["Монитор", "Клавиатура", "Колонки"], 1),
        ("Какой язык программирования часто используют для создания сайтов вместе с HTML?", ["CSS", "Python", "SQL"], 0),
        ("Как называется звезда в центре Солнечной системы?", ["Полярная звезда", "Солнце", "Сириус"], 1),
        ("Какой континент является самым маленьким по площади?", ["Европа", "Австралия", "Антарктида"], 1),
        ("Как называется дом пчёл?", ["Муравейник", "Улей", "Нора"], 1),
        ("Какой музыкальный инструмент имеет клавиши и струны?", ["Фортепиано", "Барабан", "Труба"], 0),
    ]
    extra_medium = [
        ("В каком году человек впервые высадился на Луну?", ["1969", "1957", "1975"], 0),
        ("Какой элемент обозначается химическим символом Au?", ["Серебро", "Золото", "Медь"], 1),
        ("Как называется крупнейшая пустыня мира по площади?", ["Сахара", "Антарктическая пустыня", "Гоби"], 1),
        ("Кто написал картину «Звёздная ночь»?", ["Винсент ван Гог", "Клод Моне", "Пабло Пикассо"], 0),
        ("Какой орган человека отвечает за фильтрацию крови и образование мочи?", ["Лёгкие", "Почки", "Желудок"], 1),
        ("Как называется самая высокая гора Земли над уровнем моря?", ["Килиманджаро", "Эверест", "Эльбрус"], 1),
        ("Какая цивилизация построила Мачу-Пикчу?", ["Майя", "Инки", "Римляне"], 1),
        ("Какой газ преобладает в атмосфере Марса?", ["Кислород", "Углекислый газ", "Азот"], 1),
        ("Кто создал периодическую таблицу химических элементов?", ["Дмитрий Менделеев", "Михаил Ломоносов", "Иван Павлов"], 0),
        ("Как называется самый большой внутренний орган человека?", ["Сердце", "Печень", "Селезёнка"], 1),
        ("Какой город был столицей Византийской империи?", ["Афины", "Константинополь", "Рим"], 1),
        ("Что означает аббревиатура URL в интернете?", ["Адрес веб-ресурса", "Тип процессора", "Формат изображения"], 0),
        ("Как называется процесс превращения водяного пара в жидкость?", ["Испарение", "Конденсация", "Сублимация"], 1),
        ("Какой художник написал «Гернику»?", ["Сальвадор Дали", "Пабло Пикассо", "Рембрандт"], 1),
        ("Какой пролив разделяет Европу и Африку?", ["Берингов", "Гибралтарский", "Магелланов"], 1),
        ("Как называется наука, изучающая грибы?", ["Микология", "Орнитология", "Энтомология"], 0),
        ("Какой компьютерный компонент выполняет основные вычисления?", ["Процессор", "Блок питания", "Корпус"], 0),
        ("Какой город называют родиной Олимпийских игр?", ["Спарта", "Олимпия", "Афины"], 1),
        ("Как называется самая близкая к Земле звезда после Солнца?", ["Сириус", "Проксима Центавра", "Вега"], 1),
        ("Какой металл является основой бронзы вместе с оловом?", ["Железо", "Медь", "Алюминий"], 1),
    ]
    extra_hard = [
        ("Как называется граница, за которой ничто не может покинуть чёрную дыру?", ["Горизонт событий", "Фотосфера", "Магнитопауза"], 0),
        ("Какой договор завершил Первую мировую войну между Германией и союзниками?", ["Версальский", "Вестфальский", "Тильзитский"], 0),
        ("Как называется явление, при котором свет меняет частоту из-за движения источника?", ["Эффект Доплера", "Эффект Холла", "Эффект Зеемана"], 0),
        ("Какой учёный открыл пенициллин?", ["Луи Пастер", "Александр Флеминг", "Роберт Кох"], 1),
        ("Как называется самая глубокая известная океаническая впадина?", ["Пуэрто-Рико", "Марианская", "Японская"], 1),
        ("Какой язык лежит в основе большинства современных браузерных сценариев?", ["JavaScript", "C", "Fortran"], 0),
        ("Как называется переход вещества сразу из твёрдого состояния в газообразное?", ["Десублимация", "Сублимация", "Плавление"], 1),
        ("Кто сформулировал принцип неопределённости?", ["Вернер Гейзенберг", "Нильс Бор", "Эрвин Шрёдингер"], 0),
        ("Какой древний город был погребён при извержении Везувия в 79 году?", ["Помпеи", "Карфаген", "Троя"], 0),
        ("Как называется самая внешняя часть атмосферы Солнца?", ["Хромосфера", "Корона", "Фотосфера"], 1),
        ("Какой архитектурный стиль связан с арками, контрфорсами и витражными розами?", ["Готика", "Барокко", "Классицизм"], 0),
        ("Какой физический принцип объясняет подъёмная сила крыла в упрощённой модели потока?", ["Принцип Бернулли", "Закон Кулона", "Закон Фарадея"], 0),
        ("Как называется крупнейшая луна Сатурна?", ["Титан", "Европа", "Ганимед"], 0),
        ("Какой император издал эдикт о веротерпимости в Милане в 313 году совместно с Лицинием?", ["Константин", "Нерон", "Траян"], 0),
        ("Как называется генетический процесс копирования ДНК перед делением клетки?", ["Транскрипция", "Репликация", "Трансляция"], 1),
        ("Какой протокол маршрутизации использует алгоритм состояния каналов?", ["OSPF", "FTP", "SMTP"], 0),
        ("Как называется точка небесной сферы прямо над наблюдателем?", ["Надир", "Зенит", "Азимут"], 1),
        ("Какой химический процесс лежит в основе получения аммиака в промышленности?", ["Процесс Габера — Боша", "Процесс Сольве", "Процесс контактного окисления"], 0),
        ("Какой математик ввёл символ бесконечности в широкое употребление?", ["Джон Валлис", "Карл Гаусс", "Леонард Эйлер"], 0),
        ("Как называется область информатики, изучающая защиту информации от несанкционированного доступа?", ["Криптография", "Типографика", "Картография"], 0),
    ]

    bank["easy"].extend(extra_easy)
    bank["medium"].extend(extra_medium)
    bank["hard"].extend(extra_hard)
    return bank

QUIZ_BANK = build_quiz_bank()
quiz_recent = {}


def quiz_question_for_streak(streak, user_id=None):
    """Сложность растёт вместе с серией; недавно показанные вопросы временно исключаются."""
    level = "easy" if streak < 3 else ("medium" if streak < 7 else "hard")
    pool = QUIZ_BANK[level]
    recent = quiz_recent.get(user_id, []) if user_id is not None else []
    available = [item for item in pool if item[0] not in recent]
    if not available:
        available = pool
        recent = []
    question = random.choice(available)
    if user_id is not None:
        recent = (recent + [question[0]])[-25:]
        quiz_recent[user_id] = recent
    return question


def quiz_fact(question, answer):
    """Подбирает короткий дополнительный факт по теме вопроса."""
    q = question.casefold()
    facts = [
        (("галактик", "млечный путь"), "Млечный Путь — спиральная галактика с перемычкой; Солнечная система находится в одном из её рукавов."),
        (("луна", "спутник земли"), "Луна постепенно удаляется от Земли примерно на 3,8 сантиметра в год."),
        (("марс", "красная планета"), "Красноватый цвет Марсу придаёт оксид железа — по сути, ржавчина на поверхности."),
        (("венер", "самая горяч"), "На Венере сутки длиннее её года: она вращается вокруг оси очень медленно."),
        (("солнц", "звезда"), "Свету от Солнца требуется около 8 минут 20 секунд, чтобы достичь Земли."),
        (("токио", "япони"), "Токио — часть крупнейшей городской агломерации мира по численности населения."),
        (("океан", "тихий"), "Тихий океан занимает больше площади, чем вся суша Земли."),
        (("африк", "егип"), "Египет расположен сразу на двух материках: основная часть — в Африке, Синайский полуостров — в Азии."),
        (("антарктич", "пустын"), "Антарктида считается крупнейшей пустыней Земли: пустыня определяется малым количеством осадков, а не жарой."),
        (("эверест", "гора"), "Высота Эвереста меняется на миллиметры из-за движения тектонических плит и природных процессов."),
        (("амазон", "река"), "Амазонка несёт в океан огромный объём пресной воды и создаёт заметный пресноводный шлейф."),
        (("проксима", "цент", "звезд"), "Проксима Центавра — ближайшая к Солнцу известная звезда; вокруг неё обнаружены экзопланеты."),
        (("чёрн", "черн", "горизонт событий"), "Горизонт событий — граница, после пересечения которой даже свет уже не может выбраться наружу."),
        (("доплер", "частот"), "Эффект Доплера заметен не только для звука сирены: он применяется и в радарах, и в астрономии."),
        (("пенициллин", "флеминг"), "Открытие пенициллина началось с наблюдения, что плесень подавляет рост бактерий."),
        (("помпе", "везув"), "Помпеи сохранились под вулканическими отложениями, благодаря чему археологи узнали много о повседневной жизни римлян."),
        (("менделе", "периодическ"), "Менделеев оставлял в таблице пустые места для ещё не открытых элементов и предсказывал их свойства."),
        (("золото", "символом au", "au?"), "Символ Au происходит от латинского названия золота — aurum."),
        (("бронз", "олов"), "Бронза — один из древнейших широко применявшихся сплавов; обычно её основа — медь с оловом."),
        (("гриб", "миколог"), "Грибы ближе к животным, чем к растениям, по многим особенностям клеточного устройства и обмена веществ."),
        (("фотосинтез", "растени"), "Во время фотосинтеза растения превращают энергию света в химическую энергию, запасённую в органических веществах."),
        (("почки", "фильтрац"), "Почки непрерывно фильтруют кровь и помогают регулировать количество воды и солей в организме."),
        (("печень", "орган"), "Печень выполняет сотни функций, включая переработку питательных веществ и обезвреживание ряда веществ."),
        (("днк", "репликац", "генетическ"), "Перед делением клетки ДНК копируется, чтобы дочерние клетки получили набор генетической информации."),
        (("клетк", "митоз"), "При митозе одна клетка делится на две дочерние с практически одинаковым набором хромосом."),
        (("кислород", "атмосфер", "азот"), "Около 78% сухого воздуха Земли составляет азот, а кислорода — примерно 21%."),
        (("озон", "стратосфер"), "Озоновый слой поглощает значительную часть опасного ультрафиолетового излучения Солнца."),
        (("электрон", "заряд"), "Электроны примерно в 1836 раз легче протонов."),
        (("свет", "300 тыс", "скорость"), "Скорость света в вакууме — фундаментальная физическая константа, примерно 300 тысяч километров в секунду."),
        (("интерференц", "волна"), "Интерференция волн используется, например, в просветляющих покрытиях линз и точных измерениях."),
        (("бернулли", "крыл"), "Принцип Бернулли связывает скорость потока жидкости или газа с давлением; подъёмная сила крыла объясняется комплексом аэродинамических эффектов."),
        (("ом", "сопротивлен"), "Закон Ома связывает напряжение, ток и сопротивление: при постоянном сопротивлении большему напряжению соответствует больший ток."),
        (("фарад", "ёмкост", "емкост"), "Фарад назван в честь Майкла Фарадея — одного из основателей учения об электромагнетизме."),
        (("бит", "байт", "памят"), "Восемь бит образуют один байт — удобную единицу хранения цифровой информации."),
        (("https", "протокол", "url"), "HTTPS защищает соединение с сайтом с помощью шифрования, но сам по себе не гарантирует честность сайта."),
        (("процессор", "компьютер"), "Современные процессоры содержат миллиарды транзисторов, работающих как управляемые электронные переключатели."),
        (("javascript", "браузер", "html"), "JavaScript появился в 1995 году и стал одним из основных языков интерактивных веб-страниц."),
        (("коперник", "гелиоцентр"), "Идея о движении Земли вокруг Солнца существовала ещё в античности, но Коперник разработал влиятельную математическую модель."),
        (("ньютон", "закона движ"), "Три закона Ньютона лежат в основе классической механики и описывают связь сил и движения."),
        (("пифагор", "прямоугольн"), "Теорема Пифагора верна для прямоугольных треугольников и имеет множество практических применений в измерениях."),
        (("ван гог", "звёздная ночь", "звездная ночь"), "«Звёздную ночь» Ван Гог написал в 1889 году, находясь в Сен-Реми во Франции."),
        (("пикассо", "гернику"), "Пикассо создал «Гернику» в 1937 году как отклик на трагедию испанской гражданской войны."),
        (("достоев", "преступлен"), "«Преступление и наказание» впервые публиковалось частями в журнале в 1866 году."),
        (("олимп", "игр"), "Древние Олимпийские игры проводились в Олимпии в честь Зевса."),
        (("константинопол", "византий"), "Константинополь был основан как новая столица Римской империи и позже стал центром Византии."),
        (("гибралтар", "пролив"), "Гибралтарский пролив соединяет Атлантический океан со Средиземным морем."),
        (("мариан", "впадин"), "Марианская впадина — самая глубокая известная часть мирового океана."),
        (("сублимац", "твёрд", "тверд"), "Сухой лёд при обычном давлении не плавится в жидкость, а сразу превращается в газ — это сублимация."),
        (("неопределён", "неопределен", "гейзенберг"), "Принцип неопределённости Гейзенберга ограничивает точность одновременного определения некоторых пар физических величин."),
        (("верса", "первая миров"), "Версальский договор был подписан в 1919 году и закрепил условия мира с Германией после Первой мировой войны."),
        (("габер", "аммиак"), "Процесс Габера — Боша позволил промышленно производить аммиак и стал важнейшей основой производства удобрений."),
        (("криптограф", "защит"), "Криптография применяется не только для секретных сообщений, но и для цифровых подписей и защиты соединений."),
        (("инки", "мачу"), "Мачу-Пикчу построили инки в Андах; город расположен на высоте около 2 400 метров."),
        (("сириус", "звезда"), "Сириус кажется особенно ярким на ночном небе, потому что он близок к Земле и сам по себе очень светлый."),
    ]
    for keywords, fact in facts:
        if any(word in q for word in keywords):
            return fact
    return f"💡 Запомни правильный ответ: «{answer}». Он может пригодиться в следующих вопросах AZERT."


def quiz_markup(options):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=option, callback_data=f"quiz:{i}")]
        for i, option in enumerate(options)
    ] + [[InlineKeyboardButton(text="💡 Использовать подсказку", callback_data="quiz_hint")]])


def make_math_round(streak):
    maximum = 12 if streak < 3 else (20 if streak < 7 else 40)
    left, right = random.randint(2, maximum), random.randint(2, maximum)
    operation = random.choice(["×", "×", "+"] if streak < 7 else ["×", "+", "-"])
    if operation == "×":
        answer = left * right
    elif operation == "+":
        answer = left + right
    else:
        left, right = max(left, right), min(left, right)
        answer = left - right
    offsets = [random.randint(2, 9), random.randint(10, 18)]
    options = list(dict.fromkeys([answer, max(0, answer - offsets[0]), answer + offsets[1]]))
    while len(options) < 3:
        options.append(answer + len(options) * 3 + 1)
    random.shuffle(options)
    return answer, f"Сколько будет {left} {operation} {right}?", simple_game_keyboard("math", [(str(v), str(v)) for v in options])


def make_higher_round(streak, current=None):
    maximum = min(10 + streak * 5, 100)
    if current is None:
        current = random.randint(1, maximum)
    next_value = random.randint(1, maximum)
    while next_value == current:
        next_value = random.randint(1, maximum)
    return current, next_value, simple_game_keyboard("higher", [("up", "⬆️ Больше"), ("down", "⬇️ Меньше")])


def make_text_round(game):
    if game == "word":
        expected = random.choice(WORD_BANK)
        prompt = "🔤 УГАДАЙ СЛОВО\n\nЯ загадал слово из мира технологий и космоса. Напиши свой вариант одним сообщением."
    elif game == "riddle":
        question, expected = random.choice(RIDDLES)
        prompt = "❓ ЗАГАДКА\n\n" + question + "\n\nНапиши ответ сообщением."
    else:
        expected = random.choice(WORD_BANK)
        scrambled = list(expected)
        for _ in range(10):
            random.shuffle(scrambled)
            if "".join(scrambled) != expected:
                break
        prompt = "🔠 ПЕРЕМЕШАННЫЕ БУКВЫ\n\nСобери слово: " + " ".join(scrambled)
    return expected, prompt


def streak_progress_text(streak):
    return f"🔥 Серия правильных ответов: {streak}\n"


@dp.message(F.text == "🎮 Викторина")
async def quiz(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    question, options, correct = quiz_question_for_streak(0, user_id)
    active[user_id] = ("quiz", question, options, correct, 0)
    await message.answer("🎮 ВИКТОРИНА AZERT\n\n" + question, reply_markup=quiz_markup(options))


@dp.callback_query(F.data == "quiz_hint")
async def quiz_hint(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.get(user_id)
    if not item or item[0] != "quiz":
        await callback.answer("Сначала начни викторину.", show_alert=True)
        return
    if not consume_item(user_id, "hint"):
        await callback.answer("У тебя нет подсказок. Их можно купить в магазине.", show_alert=True)
        return
    _, _, options, correct, _ = item
    wrong_options = [option for i, option in enumerate(options) if i != correct]
    hint = random.choice(wrong_options)
    await callback.answer(f"Подсказка: вариант «{hint}» точно неверный.", show_alert=True)


@dp.callback_query(F.data.startswith("quiz:"))
async def answer_quiz(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.get(user_id)
    if not item or item[0] != "quiz":
        await callback.answer("Начни новую викторину.", show_alert=True)
        return
    _, current_question, options, correct, streak = item
    fact = quiz_fact(current_question, options[correct])
    chosen = int(callback.data.split(":")[1])
    if chosen == correct:
        streak += 1
        record_answer_streak(user_id, streak)
        points, coins, xp, doubled = apply_double_reward(user_id, 10, 5, 10)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=(streak == 1))
        question, next_options, next_correct = quiz_question_for_streak(streak, user_id)
        active[user_id] = ("quiz", question, next_options, next_correct, streak)
        boost_note = "\n⚡ Удвоитель сработал!" if doubled else ""
        await callback.message.edit_text(
            "✅ Правильно! " + streak_progress_text(streak)
            + f"\n+{points} баллов · +{coins} монет · +{xp} XP"
            + boost_note + achievement_text(unlocked)
            + "\n\n📚 Интересный факт:\n" + fact
            + "\n\n❓ Следующий вопрос:\n" + question,
            reply_markup=quiz_markup(next_options)
        )
    else:
        active.pop(user_id, None)
        unlocked = reward(user_id, xp=3, game=(streak == 0), win=(streak > 0), game_name="Викторина")
        await callback.message.edit_text(
            f"❌ Неверно. Правильный ответ: {options[correct]}.\n\n"
            + f"🏁 Серия завершена: {streak}.\n"
            + "+3 XP за участие." + achievement_text(unlocked)
        )
    await callback.answer()




@dp.message(F.text == "🎯 Угадай число")
async def guess_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    number = random.randint(1, 5)
    extra = consume_item(user_id, "extra")
    attempts = 2 if extra else 1
    active[user_id] = ("guess", number, attempts, 0)
    buttons = [[InlineKeyboardButton(text=str(i), callback_data=f"guess:{i}") for i in range(1, 6)]]
    intro = "\n❤️ У тебя есть вторая попытка!" if extra else ""
    await message.answer("🎯 Я загадал число от 1 до 5.\nПопробуй угадать!" + intro, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@dp.callback_query(F.data.startswith("guess:"))
async def guess_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.get(user_id)
    if not item or item[0] != "guess":
        await callback.answer("Начни новую игру.", show_alert=True)
        return
    number, attempts_left, streak = item[1], item[2], item[3]
    chosen = int(callback.data.split(":")[1])
    if chosen == number:
        streak += 1
        record_answer_streak(user_id, streak)
        points, coins, xp, doubled = apply_double_reward(user_id, 20, 10, 20)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=(streak == 1))
        next_number = random.randint(1, 5)
        active[user_id] = ("guess", next_number, 1, streak)
        buttons = [[InlineKeyboardButton(text=str(i), callback_data=f"guess:{i}") for i in range(1, 6)]]
        boost_note = "\n⚡ Удвоитель сработал!" if doubled else ""
        await callback.message.edit_text(
            f"🎉 Угадал! Это было число {number}.\n" + streak_progress_text(streak)
            + f"\n+{points} баллов · +{coins} монет · +{xp} XP" + boost_note
            + achievement_text(unlocked) + "\n\n🎯 Новое число от 1 до 5!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
        )
    elif attempts_left > 1:
        active[user_id] = ("guess", number, attempts_left - 1, streak)
        buttons = [[InlineKeyboardButton(text=str(i), callback_data=f"guess:{i}") for i in range(1, 6)]]
        await callback.message.edit_text("😅 Не угадал! Осталась ещё одна попытка.\nПопробуй снова!", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    else:
        active.pop(user_id, None)
        unlocked = reward(user_id, xp=5, game=(streak == 0), win=(streak > 0), game_name="Угадай число")
        await callback.message.edit_text(
            f"😅 Не угадал! Я загадал число {number}.\n\n🏁 Серия завершена: {streak}.\n+5 XP за участие."
            + achievement_text(unlocked)
        )
    await callback.answer()




@dp.message(F.text == "🏅 Достижения")
async def achievements(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    check_achievements(user_id)
    with db() as con:
        rows = con.execute("SELECT achievement FROM achievements WHERE user_id=?", (user_id,)).fetchall()
    unlocked = {row[0] for row in rows}
    count = len(unlocked)
    result = f"🏅 КОЛЛЕКЦИЯ ДОСТИЖЕНИЙ AZERT\nОткрыто: {count}/{len(ACHIEVEMENTS)} ({count * 100 // len(ACHIEVEMENTS)}%)\n\n"
    for rarity in RARITY_NAMES:
        group = [(key, data) for key, data in ACHIEVEMENTS.items() if data[2] == rarity]
        if not group:
            continue
        result += f"\n{RARITY_NAMES[rarity].upper()}\n"
        for key, (name, description, _, _, _, hidden) in group:
            if hidden and key not in unlocked:
                result += "🔒 ???\nСекретное достижение\n\n"
            else:
                status = "✅" if key in unlocked else "🔒"
                result += f"{status} {name}\n{description}\n\n"
    # Telegram ограничивает длину одного сообщения; делим длинную коллекцию на части.
    for start in range(0, len(result), 3500):
        await message.answer(result[start:start + 3500])


# Дополнительные игры AZERT — все 10 игр доступны каждому игроку.
WORD_BANK = ["КОСМОС", "РАКЕТА", "ПЛАНЕТА", "КОМПЬЮТЕР", "КЛАВИАТУРА", "ПРОГРАММИСТ", "ТЕЛЕГРАМ", "АЗЕРТ", "АЛГОРИТМ", "АНТЕННА", "ВОЛНОВОД", "ОРБИТА", "ГАЛАКТИКА", "СПУТНИК", "ПРОЦЕССОР", "МАТРИЦА", "СИГНАЛ", "ЧАСТОТА", "ЭНЕРГИЯ", "ЭЛЕКТРОН"]
RIDDLES = [
    ("Без окон, без дверей, полна горница людей.", "огурец"),
    ("Зимой и летом одним цветом.", "елка"),
    ("Два конца, два кольца, посередине гвоздик.", "ножницы"),
    ("Чем больше из неё берёшь, тем больше она становится.", "яма"),
    ("Что можно увидеть с закрытыми глазами?", "сон"),
    ("Не человек, а разговаривает, не мотор, а работает.", "радио"),
    ("Всегда впереди, но его нельзя догнать.", "будущее"),
    ("У него есть стрелки, но нет рук.", "часы"),
    ("Что становится мокрым, пока сушит?", "полотенце"),
    ("Что можно сломать, даже не прикасаясь?", "обещание"),
    ("Без языка, а рассказывает истории.", "книга"),
    ("Что принадлежит тебе, но другие используют чаще?", "имя"),
]
EMOJI_PAIRS = ["🍎", "🚀", "🐱"]
HIGHER_LOWER_VALUES = list(range(1, 11))


def simple_game_keyboard(prefix, labels):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=f"{prefix}:{key}")]
        for key, label in labels
    ])


@dp.message(F.text == "🔤 Угадай слово")
async def word_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    expected, prompt = make_text_round("word")
    active[user_id] = ("word", expected, 0)
    await message.answer(prompt)




@dp.message(F.text == "✊ Камень, ножницы, бумага")
async def rps_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    active[user_id] = ("rps",)
    await message.answer(
        "✊ КАМЕНЬ, НОЖНИЦЫ, БУМАГА\n\nВыбирай ход:",
        reply_markup=simple_game_keyboard("rps", [
            ("rock", "✊ Камень"), ("scissors", "✌️ Ножницы"), ("paper", "📄 Бумага")
        ])
    )


@dp.callback_query(F.data.startswith("rps:"))
async def rps_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    if not active.get(user_id) or active[user_id][0] != "rps":
        await callback.answer("Начни новую игру.", show_alert=True)
        return
    active.pop(user_id, None)
    player = callback.data.split(":", 1)[1]
    bot_move = random.choice(["rock", "scissors", "paper"])
    names = {"rock": "✊ Камень", "scissors": "✌️ Ножницы", "paper": "📄 Бумага"}
    wins = {("rock", "scissors"), ("scissors", "paper"), ("paper", "rock")}
    if player == bot_move:
        reward(user_id, xp=2, game=True, game_name="Камень, ножницы, бумага")
        result = "🤝 Ничья! +2 XP за участие."
    elif (player, bot_move) in wins:
        points, coins, xp, doubled = apply_double_reward(user_id, 15, 8, 10)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=True, win=True)
        result = f"🏆 Ты победил!\n+{points} баллов · +{coins} монет · +{xp} XP" + ("\n⚡ Удвоитель сработал!" if doubled else "") + achievement_text(unlocked)
    else:
        unlocked = reward(user_id, xp=3, game=True, game_name="Камень, ножницы, бумага")
        result = "😅 В этот раз победил бот. +3 XP за участие." + achievement_text(unlocked)
    await callback.message.edit_text(
        f"Твой ход: {names.get(player, player)}\nМой ход: {names[bot_move]}\n\n{result}"
    )
    await callback.answer()


@dp.message(F.text == "🧮 Математический спринт")
async def math_sprint(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    answer, question, markup = make_math_round(0)
    active[user_id] = ("math", answer, 0)
    await message.answer("🧮 МАТЕМАТИЧЕСКИЙ СПРИНТ\n\n" + question, reply_markup=markup)


@dp.callback_query(F.data.startswith("math:"))
async def math_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.get(user_id)
    if not item or item[0] != "math":
        await callback.answer("Начни новый спринт.", show_alert=True)
        return
    answer = int(callback.data.split(":", 1)[1])
    correct_answer, streak = item[1], item[2]
    if answer == correct_answer:
        streak += 1
        record_answer_streak(user_id, streak)
        points, coins, xp, doubled = apply_double_reward(user_id, 15, 8, 12)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=(streak == 1))
        next_answer, question, markup = make_math_round(streak)
        active[user_id] = ("math", next_answer, streak)
        boost_note = "\n⚡ Удвоитель сработал!" if doubled else ""
        await callback.message.edit_text(
            "✅ Верно! " + streak_progress_text(streak)
            + f"\n+{points} баллов · +{coins} монет · +{xp} XP" + boost_note
            + achievement_text(unlocked) + "\n\n🧮 Следующий пример:\n" + question,
            reply_markup=markup
        )
    else:
        active.pop(user_id, None)
        unlocked = reward(user_id, xp=3, game=(streak == 0), win=(streak > 0), game_name="Математический спринт")
        await callback.message.edit_text(
            f"❌ Неверно. Правильный ответ: {correct_answer}.\n\n"
            + f"🏁 Серия завершена: {streak}.\n+3 XP за участие."
            + achievement_text(unlocked)
        )
    await callback.answer()




@dp.message(F.text == "🧠 Найди пару")
async def memory_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    cards = EMOJI_PAIRS * 2
    random.shuffle(cards)
    active[user_id] = ("memory", cards, [], [])
    buttons = [
        [InlineKeyboardButton(text="❔", callback_data=f"memory:{i}") for i in range(3)],
        [InlineKeyboardButton(text="❔", callback_data=f"memory:{i}") for i in range(3, 6)]
    ]
    await message.answer("🧠 НАЙДИ ПАРУ\n\nОткрывай карточки и найди три одинаковые пары!", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@dp.callback_query(F.data.startswith("memory:"))
async def memory_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.get(user_id)
    if not item or item[0] != "memory":
        await callback.answer("Начни новую игру.", show_alert=True)
        return
    index = int(callback.data.split(":", 1)[1])
    cards, matched, opened = item[1], item[2], item[3]
    if index in matched or index in opened:
        await callback.answer("Эта карточка уже открыта.")
        return
    opened.append(index)
    if len(opened) == 2:
        first, second = opened
        if cards[first] == cards[second]:
            matched.extend(opened)
        opened = []
    active[user_id] = ("memory", cards, matched, opened)
    buttons = []
    for row_start in (0, 3):
        row = []
        for i in range(row_start, row_start + 3):
            label = cards[i] if i in matched or i in opened else "❔"
            row.append(InlineKeyboardButton(text=label, callback_data=f"memory:{i}"))
        buttons.append(row)
    if len(matched) == 6:
        active.pop(user_id, None)
        points, coins, xp, doubled = apply_double_reward(user_id, 25, 12, 15)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=True, win=True, game_name="Найди пару")
        await callback.message.edit_text(
            f"🧠 Все пары найдены!\n+{points} баллов · +{coins} монет · +{xp} XP"
            + ("\n⚡ Удвоитель сработал!" if doubled else "") + achievement_text(unlocked)
        )
    else:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    await callback.answer()


@dp.message(F.text == "❓ Загадки")
async def riddle_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    expected, prompt = make_text_round("riddle")
    active[user_id] = ("riddle", expected, 0)
    await message.answer(prompt)




@dp.message(F.text == "🍀 Удача дня")
async def luck_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    outcomes = [
        ("🌟 Сегодня удача на твоей стороне!", 20, 10, 8),
        ("🍀 Отличный день для новых побед!", 15, 12, 10),
        ("🎁 Удача принесла небольшой подарок!", 10, 15, 5),
        ("🚀 Сегодня можно покорить новые вершины!", 25, 5, 12),
    ]
    phrase, points, coins, xp = random.choice(outcomes)
    unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=True, win=True, game_name="Удача дня")
    await message.answer(f"🍀 УДАЧА ДНЯ\n\n{phrase}\n\n+{points} баллов · +{coins} монет · +{xp} XP" + achievement_text(unlocked))


@dp.message(F.text == "🔠 Перемешанные буквы")
async def scramble_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    expected, prompt = make_text_round("scramble")
    active[user_id] = ("scramble", expected, 0)
    await message.answer(prompt)




@dp.message(F.text == "📈 Больше или меньше")
async def higher_lower_game(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    current, next_value, markup = make_higher_round(0)
    active[user_id] = ("higher", current, next_value, 0)
    await message.answer(
        f"📈 БОЛЬШЕ ИЛИ МЕНЬШЕ\n\nТекущее число: {current}\nКак думаешь, следующее будет больше или меньше?",
        reply_markup=markup
    )


@dp.callback_query(F.data.startswith("higher:"))
async def higher_lower_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    item = active.get(user_id)
    if not item or item[0] != "higher":
        await callback.answer("Начни новую игру.", show_alert=True)
        return
    current, next_value, streak = item[1], item[2], item[3]
    choice = callback.data.split(":", 1)[1]
    correct = (choice == "up" and next_value > current) or (choice == "down" and next_value < current)
    if correct:
        streak += 1
        record_answer_streak(user_id, streak)
        points, coins, xp, doubled = apply_double_reward(user_id, 15, 8, 10)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=(streak == 1))
        new_current, new_next, markup = make_higher_round(streak, next_value)
        active[user_id] = ("higher", new_current, new_next, streak)
        boost_note = "\n⚡ Удвоитель сработал!" if doubled else ""
        await callback.message.edit_text(
            f"🎉 Верно! Следующее число: {next_value}.\n" + streak_progress_text(streak)
            + f"\n+{points} баллов · +{coins} монет · +{xp} XP" + boost_note
            + achievement_text(unlocked)
            + f"\n\n📈 Новое число: {new_current}. Больше или меньше?",
            reply_markup=markup
        )
    else:
        active.pop(user_id, None)
        unlocked = reward(user_id, xp=3, game=(streak == 0), win=(streak > 0), game_name="Больше или меньше")
        await callback.message.edit_text(
            f"😅 Ошибка! Следующее число: {next_value}.\n\n"
            + f"🏁 Серия завершена: {streak}.\n+3 XP за участие."
            + achievement_text(unlocked)
        )
    await callback.answer()




def friend_pair(user_a, user_b):
    return (min(user_a, user_b), max(user_a, user_b))


def get_friends(user_id):
    with db() as con:
        rows = con.execute("""
            SELECT u.user_id, u.username, u.points, u.coins, u.xp, u.games, u.wins
            FROM friends f
            JOIN users u ON u.user_id = CASE
                WHEN f.user_low=? THEN f.user_high ELSE f.user_low END
            WHERE f.user_low=? OR f.user_high=?
            ORDER BY u.points DESC
        """, (user_id, user_id, user_id)).fetchall()
    return rows


def friends_screen_text(user_id):
    friends = get_friends(user_id)
    with db() as con:
        incoming = con.execute("""
            SELECT r.from_id, u.username
            FROM friend_requests r JOIN users u ON u.user_id=r.from_id
            WHERE r.to_id=? ORDER BY r.created_at
        """, (user_id,)).fetchall()
        outgoing = con.execute("""
            SELECT r.to_id, u.username
            FROM friend_requests r JOIN users u ON u.user_id=r.to_id
            WHERE r.from_id=? ORDER BY r.created_at
        """, (user_id,)).fetchall()

    text_result = "👥 ДРУЗЬЯ AZERT\n\n"
    if friends:
        text_result += f"🤝 Твои друзья: {len(friends)}\n"
        for _, name, points, _, _, _, _ in friends:
            text_result += f"• {name or 'Игрок'} — {points} баллов\n"
    else:
        text_result += "У тебя пока нет друзей.\n"
    if incoming:
        text_result += f"\n📩 Входящие заявки: {len(incoming)}"
        for _, name in incoming:
            text_result += f"\n• {name or 'Игрок'}"
    if outgoing:
        text_result += f"\n\n⏳ Ожидают ответа: {len(outgoing)}"
        for _, name in outgoing:
            text_result += f"\n• {name or 'Игрок'}"
    text_result += "\n\nЧтобы добавить игрока: /friend_add TELEGRAM_ID"
    return text_result


def friends_keyboard(user_id):
    rows = []
    with db() as con:
        incoming = con.execute(
            "SELECT from_id FROM friend_requests WHERE to_id=? ORDER BY created_at",
            (user_id,)
        ).fetchall()
    for (from_id,) in incoming:
        rows.append([
            InlineKeyboardButton(text=f"✅ Принять {from_id}", callback_data=f"friend:accept:{from_id}"),
            InlineKeyboardButton(text="❌ Отклонить", callback_data=f"friend:decline:{from_id}")
        ])
    for friend_id, name, *_ in get_friends(user_id):
        rows.append([
            InlineKeyboardButton(text=f"👤 {name or friend_id}", callback_data=f"friend:view:{friend_id}"),
            InlineKeyboardButton(text="➖ Удалить", callback_data=f"friend:remove:{friend_id}")
        ])
    for friend_id, name, *_ in get_friends(user_id):
        rows.append([InlineKeyboardButton(text=f"⚔️ Вызвать {name or friend_id}", callback_data=f"duel:challenge:{friend_id}")])
    rows.append([InlineKeyboardButton(text="🏆 Рейтинг друзей", callback_data="friend:rating")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@dp.message(F.text == "👥 Друзья")
@dp.message(Command("friends"))
async def open_friends(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    await message.answer(friends_screen_text(user_id), reply_markup=friends_keyboard(user_id))


@dp.message(Command("id"))
async def show_telegram_id(message: Message):
    await message.answer(f"Твой Telegram ID: `{message.from_user.id}`\nОтправь его другу, чтобы он мог добавить тебя в AZERT.")


@dp.message(Command("friend_add"))
async def add_friend(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip().isdigit():
        await message.answer("Укажи Telegram ID игрока.\nПример: /friend_add 123456789")
        return
    target_id = int(parts[1].strip())
    if target_id == user_id:
        await message.answer("Себя добавлять в друзья нельзя 🙂")
        return
    with db() as con:
        target = con.execute("SELECT user_id FROM users WHERE user_id=?", (target_id,)).fetchone()
        if not target:
            await message.answer("Игрок пока не зарегистрирован в AZERT. Попроси его открыть бота и нажать /start.")
            return
        low, high = friend_pair(user_id, target_id)
        if con.execute(
            "SELECT 1 FROM friends WHERE user_low=? AND user_high=?", (low, high)
        ).fetchone():
            await message.answer("Вы уже друзья! 🤝")
            return
        reverse = con.execute(
            "SELECT 1 FROM friend_requests WHERE from_id=? AND to_id=?",
            (target_id, user_id)
        ).fetchone()
        if reverse:
            con.execute("INSERT OR IGNORE INTO friends(user_low, user_high) VALUES (?, ?)", (low, high))
            con.execute("DELETE FROM friend_requests WHERE from_id=? AND to_id=?", (target_id, user_id))
            con.execute("DELETE FROM friend_requests WHERE from_id=? AND to_id=?", (user_id, target_id))
            await message.answer("🎉 У вас уже была встречная заявка — теперь вы друзья!")
            return
        cur = con.execute(
            "INSERT OR IGNORE INTO friend_requests(from_id, to_id) VALUES (?, ?)",
            (user_id, target_id)
        )
    if cur.rowcount:
        await message.answer("📨 Заявка отправлена! Когда игрок примет её, он появится в твоём списке друзей.")
        try:
            await message.bot.send_message(
                target_id,
                "📨 У тебя новая заявка в друзья AZERT! Открой бота и нажми «👥 Друзья», чтобы принять её."
            )
        except Exception:
            pass
    else:
        await message.answer("Ты уже отправил этому игроку заявку.")


@dp.callback_query(F.data.startswith("friend:"))
async def friend_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.username or callback.from_user.full_name)
    parts = callback.data.split(":")
    action = parts[1]

    if action in ("accept", "decline"):
        other_id = int(parts[2])
        with db() as con:
            request = con.execute(
                "SELECT 1 FROM friend_requests WHERE from_id=? AND to_id=?",
                (other_id, user_id)
            ).fetchone()
            if not request:
                await callback.answer("Заявка уже обработана.", show_alert=True)
                return
            if action == "accept":
                low, high = friend_pair(user_id, other_id)
                con.execute(
                    "INSERT OR IGNORE INTO friends(user_low, user_high) VALUES (?, ?)",
                    (low, high)
                )
                notice = "Теперь вы друзья! 🤝"
            else:
                notice = "Заявка отклонена."
            con.execute(
                "DELETE FROM friend_requests WHERE from_id=? AND to_id=?",
                (other_id, user_id)
            )
        await callback.message.edit_text(
            friends_screen_text(user_id), reply_markup=friends_keyboard(user_id)
        )
        await callback.answer(notice)
        return

    if action == "view":
        other_id = int(parts[2])
        with db() as con:
            row = con.execute("""
                SELECT user_id, username, points, coins, xp, games, wins
                FROM users WHERE user_id=?
            """, (other_id,)).fetchone()
            relation = con.execute("""
                SELECT 1 FROM friends
                WHERE user_low=? AND user_high=?
            """, friend_pair(user_id, other_id)).fetchone()
        if not row or not relation:
            await callback.answer("Этот игрок не найден в твоём списке друзей.", show_alert=True)
            return
        _, name, points, coins, xp, games, wins = row
        await callback.message.answer(
            f"👤 ПРОФИЛЬ ДРУГА\n\n{name or 'Игрок'}\n"
            f"⭐ Баллы: {points}\n🪙 Монеты: {coins}\n✨ XP: {xp}\n"
            f"🎮 Игр: {games}\n🏆 Побед: {wins}"
        )
        await callback.answer()
        return

    if action == "remove":
        other_id = int(parts[2])
        low, high = friend_pair(user_id, other_id)
        with db() as con:
            cur = con.execute(
                "DELETE FROM friends WHERE user_low=? AND user_high=?", (low, high)
            )
        await callback.message.edit_text(
            friends_screen_text(user_id), reply_markup=friends_keyboard(user_id)
        )
        await callback.answer("Друг удалён." if cur.rowcount else "Эта связь уже удалена.")
        return

    if action == "rating":
        friends = get_friends(user_id)
        own = get_user(user_id)
        ranking = [(callback.from_user.full_name, own[0])] + [
            (name or "Игрок", points) for _, name, points, *_ in friends
        ]
        ranking.sort(key=lambda item: item[1], reverse=True)
        result = "🏆 РЕЙТИНГ ДРУЗЕЙ AZERT\n\n"
        for place, (name, points) in enumerate(ranking, 1):
            result += f"{place}. {name}: {points} баллов\n"
        await callback.message.answer(result)
        await callback.answer()
        return

    await callback.answer("Неизвестное действие.", show_alert=True)



DUEL_MOVES = {
    "rock": "✊ Камень",
    "scissors": "✌️ Ножницы",
    "paper": "📄 Бумага",
}
DUEL_WINS = {("rock", "scissors"), ("scissors", "paper"), ("paper", "rock")}


def duel_move_keyboard(duel_id):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✊ Камень", callback_data=f"duel:move:{duel_id}:rock"),
        InlineKeyboardButton(text="✌️ Ножницы", callback_data=f"duel:move:{duel_id}:scissors"),
        InlineKeyboardButton(text="📄 Бумага", callback_data=f"duel:move:{duel_id}:paper"),
    ]])


DUEL_GAME_NAMES = {
    "quiz": "🎮 Викторина",
    "guess": "🎯 Угадай число",
    "word": "🔤 Угадай слово",
    "math": "🧮 Математический спринт",
    "riddle": "❓ Загадки",
    "scramble": "🔠 Перемешанные буквы",
    "higher": "📈 Больше или меньше",
    "rps": "✊ Камень, ножницы, бумага",
}
DUEL_GAME_KEYS = ("quiz", "guess", "word", "math", "riddle", "scramble", "higher", "rps")


def duel_game_keyboard(opponent_id):
    labels = [
        ("quiz", "🎮 Викторина"), ("guess", "🎯 Угадай число"),
        ("word", "🔤 Угадай слово"), ("math", "🧮 Математика"),
        ("riddle", "❓ Загадки"), ("scramble", "🔠 Буквы"),
        ("higher", "📈 Больше или меньше"), ("rps", "✊ КНБ — один ход"),
    ]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=f"duel:choose:{opponent_id}:{key}")]
        for key, label in labels
    ])


def duel_move_keyboard(duel_id):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✊ Камень", callback_data=f"duel:move:{duel_id}:rock"),
        InlineKeyboardButton(text="✌️ Ножницы", callback_data=f"duel:move:{duel_id}:scissors"),
        InlineKeyboardButton(text="📄 Бумага", callback_data=f"duel:move:{duel_id}:paper"),
    ]])


def make_duel_question(game_key, streak):
    if game_key == "quiz":
        question, options, correct = quiz_question_for_streak(streak)
        return {"prompt": question, "options": options, "values": [str(i) for i in range(len(options))], "answer": correct, "mode": "choice"}
    if game_key == "guess":
        number = random.randint(1, 5)
        values = [str(i) for i in range(1, 6)]
        return {"prompt": "🎯 Угадай число от 1 до 5.", "options": values, "values": values, "answer": number, "mode": "choice"}
    if game_key == "math":
        answer, prompt, markup = make_math_round(streak)
        options, values = [], []
        for row in markup.inline_keyboard:
            for button in row:
                if button.callback_data and button.callback_data.startswith("math:"):
                    options.append(button.text)
                    values.append(button.callback_data.split(":", 1)[1])
        return {"prompt": prompt, "options": options, "values": values, "answer": answer, "mode": "choice"}
    if game_key == "higher":
        current, next_value, _ = make_higher_round(streak)
        answer = "up" if next_value > current else "down"
        return {"prompt": f"📈 Текущее число: {current}\nСледующее будет больше или меньше?", "options": ["⬆️ Больше", "⬇️ Меньше"], "values": ["up", "down"], "answer": answer, "next": next_value, "mode": "choice"}
    expected, prompt = make_text_round(game_key)
    return {"prompt": prompt, "answer": expected, "mode": "text"}


def duel_question_markup(duel_id, question):
    if question["mode"] != "choice":
        return None
    values = question.get("values", question["options"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=str(label), callback_data=f"duel:answer:{duel_id}:{value}")]
        for label, value in zip(question["options"], values)
    ])


async def send_duel_question(bot, duel_id, user_id, game_key, streak, prefix=""):
    question = make_duel_question(game_key, streak)
    with db() as con:
        con.execute(
            "UPDATE duel_runs SET streak=?, question_json=?, finished=0 WHERE duel_id=? AND user_id=?",
            (streak, json.dumps(question, ensure_ascii=False), duel_id, user_id)
        )
    await bot.send_message(
        user_id,
        (prefix + "\n\n" if prefix else "") + f"⚔️ ДУЭЛЬ · {DUEL_GAME_NAMES[game_key]}\n"
        + f"Твоя серия: {streak}\n\n" + question["prompt"],
        reply_markup=duel_question_markup(duel_id, question)
    )


async def finish_duel_if_ready(bot, duel_id):
    with db() as con:
        duel = con.execute(
            "SELECT challenger_id, opponent_id, status, game_key FROM duels WHERE duel_id=?",
            (duel_id,)
        ).fetchone()
        if not duel or duel[2] != "active":
            return
        challenger_id, opponent_id, _, game_key = duel
        runs = con.execute(
            "SELECT user_id, streak, finished FROM duel_runs WHERE duel_id=?",
            (duel_id,)
        ).fetchall()
        if len(runs) != 2 or not all(row[2] for row in runs):
            return
        con.execute("UPDATE duels SET status='finished' WHERE duel_id=? AND status='active'", (duel_id,))
    scores = {row[0]: row[1] for row in runs}
    c_score, o_score = scores[challenger_id], scores[opponent_id]
    game_name = DUEL_GAME_NAMES.get(game_key, game_key)
    if c_score == o_score:
        c_reward = reward(challenger_id, xp=5, game=True, game_name=f"Дуэль: {game_name}")
        o_reward = reward(opponent_id, xp=5, game=True, game_name=f"Дуэль: {game_name}")
        c_result = "🤝 Ничья! +5 XP за участие." + achievement_text(c_reward)
        o_result = "🤝 Ничья! +5 XP за участие." + achievement_text(o_reward)
        verdict = "🤝 НИЧЬЯ!"
    else:
        winner = challenger_id if c_score > o_score else opponent_id
        loser = opponent_id if winner == challenger_id else challenger_id
        w_reward = reward(winner, points=30, coins=15, xp=20, game=True, win=True, game_name=f"Дуэль: {game_name}")
        l_reward = reward(loser, xp=5, game=True, game_name=f"Дуэль: {game_name}")
        winner_text = "🏆 Ты победил! +30 баллов · +15 монет · +20 XP" + achievement_text(w_reward)
        loser_text = "😅 Победил соперник. +5 XP за участие." + achievement_text(l_reward)
        c_result = winner_text if winner == challenger_id else loser_text
        o_result = winner_text if winner == opponent_id else loser_text
        verdict = f"🏆 ПОБЕДИТЕЛЬ: игрок {winner}!"
    summary = (
        f"⚔️ ДУЭЛЬ ЗАВЕРШЕНА!\n{game_name}\n\n"
        f"Игрок {challenger_id}: серия {c_score}\n"
        f"Игрок {opponent_id}: серия {o_score}\n\n{verdict}"
    )
    for player_id, personal in ((challenger_id, c_result), (opponent_id, o_result)):
        try:
            await bot.send_message(player_id, summary + "\n\n" + personal)
        except Exception:
            pass


async def end_duel_run(bot, duel_id, user_id, game_key, streak, reason):
    with db() as con:
        con.execute(
            "UPDATE duel_runs SET streak=?, finished=1 WHERE duel_id=? AND user_id=?",
            (streak, duel_id, user_id)
        )
        other = con.execute(
            "SELECT user_id, finished FROM duel_runs WHERE duel_id=? AND user_id!=?",
            (duel_id, user_id)
        ).fetchone()
    await bot.send_message(
        user_id,
        f"🏁 Твоя серия завершена: {streak}.\n{reason}\nОжидаем результат соперника."
    )
    if other and other[1]:
        await finish_duel_if_ready(bot, duel_id)
    elif other:
        try:
            await bot.send_message(other[0], "⚔️ Соперник завершил свою серию. Продолжай, пока не ошибёшься!")
        except Exception:
            pass


@dp.callback_query(F.data.startswith("duel:"))
async def duel_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    parts = callback.data.split(":")
    action = parts[1]

    if action == "challenge":
        opponent_id = int(parts[2])
        low, high = friend_pair(user_id, opponent_id)
        with db() as con:
            is_friend = con.execute(
                "SELECT 1 FROM friends WHERE user_low=? AND user_high=?", (low, high)
            ).fetchone()
            pending = con.execute("""
                SELECT 1 FROM duels WHERE status IN ('pending', 'active')
                AND ((challenger_id=? AND opponent_id=?) OR (challenger_id=? AND opponent_id=?))
            """, (user_id, opponent_id, opponent_id, user_id)).fetchone()
        if not is_friend:
            await callback.answer("Вы должны быть друзьями, чтобы начать дуэль.", show_alert=True)
            return
        if pending:
            await callback.answer("Между вами уже есть незавершённая дуэль.", show_alert=True)
            return
        await callback.message.answer(
            "⚔️ Выбери игру для дуэли с другом:",
            reply_markup=duel_game_keyboard(opponent_id)
        )
        await callback.answer()
        return

    if action == "choose":
        opponent_id, game_key = int(parts[2]), parts[3]
        if game_key not in DUEL_GAME_KEYS:
            await callback.answer("Неизвестная игра.", show_alert=True)
            return
        low, high = friend_pair(user_id, opponent_id)
        with db() as con:
            is_friend = con.execute(
                "SELECT 1 FROM friends WHERE user_low=? AND user_high=?", (low, high)
            ).fetchone()
            pending = con.execute("""
                SELECT 1 FROM duels WHERE status IN ('pending', 'active')
                AND ((challenger_id=? AND opponent_id=?) OR (challenger_id=? AND opponent_id=?))
            """, (user_id, opponent_id, opponent_id, user_id)).fetchone()
            if not is_friend or pending:
                await callback.answer("Нельзя отправить вызов: проверьте дружбу и активные дуэли.", show_alert=True)
                return
            cur = con.execute(
                "INSERT INTO duels(challenger_id, opponent_id, status, game_key) VALUES (?, ?, 'pending', ?)",
                (user_id, opponent_id, game_key)
            )
            duel_id = cur.lastrowid
        try:
            await callback.bot.send_message(
                opponent_id,
                f"⚔️ ТЕБЯ ВЫЗВАЛИ НА ДУЭЛЬ!\n\nИгрок {callback.from_user.full_name} предлагает сыграть: {DUEL_GAME_NAMES[game_key]}.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                    InlineKeyboardButton(text="✅ Принять", callback_data=f"duel:accept:{duel_id}"),
                    InlineKeyboardButton(text="❌ Отклонить", callback_data=f"duel:decline:{duel_id}")
                ]])
            )
            await callback.answer("Вызов отправлен! ⚔️")
            await callback.message.edit_text(f"📨 Вызов на игру «{DUEL_GAME_NAMES[game_key]}» отправлен. Ждём ответа!")
        except Exception:
            with db() as con:
                con.execute("UPDATE duels SET status='cancelled' WHERE duel_id=?", (duel_id,))
            await callback.answer("Не удалось отправить вызов. Друг должен сначала открыть AZERT.", show_alert=True)
        return

    if action in ("accept", "decline"):
        duel_id = int(parts[2])
        with db() as con:
            duel = con.execute(
                "SELECT challenger_id, opponent_id, status, COALESCE(game_key, 'rps') FROM duels WHERE duel_id=?",
                (duel_id,)
            ).fetchone()
            if not duel or duel[1] != user_id or duel[2] != "pending":
                await callback.answer("Этот вызов уже недействителен.", show_alert=True)
                return
            challenger_id, opponent_id, _, game_key = duel
            new_status = "active" if action == "accept" else "declined"
            con.execute("UPDATE duels SET status=? WHERE duel_id=?", (new_status, duel_id))
        if action == "decline":
            await callback.answer("Ты отклонил дуэль.")
            try:
                await callback.bot.send_message(challenger_id, "❌ Друг отклонил твой вызов на дуэль.")
            except Exception:
                pass
            await callback.message.edit_text("Ты отклонил вызов на дуэль.")
            return
        await callback.answer("Дуэль началась! ⚔️")
        if game_key == "rps":
            await callback.message.edit_text("⚔️ Дуэль принята! Выбери свой ход:", reply_markup=duel_move_keyboard(duel_id))
            try:
                await callback.bot.send_message(challenger_id, "⚔️ Друг принял вызов! Выбери свой ход:", reply_markup=duel_move_keyboard(duel_id))
            except Exception:
                with db() as con:
                    con.execute("UPDATE duels SET status='cancelled' WHERE duel_id=? AND status='active'", (duel_id,))
                await callback.message.answer("Не удалось связаться с соперником. Возможно, он ещё не запускал AZERT.")
            return
        with db() as con:
            con.executemany(
                "INSERT OR IGNORE INTO duel_runs(duel_id, user_id, game_key) VALUES (?, ?, ?)",
                [(duel_id, challenger_id, game_key), (duel_id, opponent_id, game_key)]
            )
        await callback.message.edit_text("⚔️ Дуэль принята! Твоя серия начинается. Отвечай правильно, пока не ошибёшься.")
        await send_duel_question(callback.bot, duel_id, opponent_id, game_key, 0)
        try:
            await callback.bot.send_message(challenger_id, "⚔️ Друг принял вызов! Твоя серия начинается.")
            await send_duel_question(callback.bot, duel_id, challenger_id, game_key, 0)
        except Exception:
            with db() as con:
                con.execute("UPDATE duels SET status='cancelled' WHERE duel_id=? AND status='active'", (duel_id,))
            await callback.message.answer("Не удалось связаться с соперником. Дуэль отменена.")
        return

    if action == "answer":
        duel_id, answer_value = int(parts[2]), parts[3]
        with db() as con:
            duel = con.execute(
                "SELECT challenger_id, opponent_id, status, game_key FROM duels WHERE duel_id=?",
                (duel_id,)
            ).fetchone()
            run = con.execute(
                "SELECT game_key, streak, question_json, finished FROM duel_runs WHERE duel_id=? AND user_id=?",
                (duel_id, user_id)
            ).fetchone()
        if not duel or user_id not in duel[:2] or duel[2] != "active" or not run or run[3]:
            await callback.answer("Эта серия уже завершена.", show_alert=True)
            return
        game_key, streak, question_json, _ = run
        question = json.loads(question_json)
        if question["mode"] != "choice":
            await callback.answer("Ответь сообщением в чате.", show_alert=True)
            return
        expected = str(question["answer"])
        actual = answer_value
        if actual == expected:
            streak += 1
            await callback.answer("Верно! Серия увеличена 🔥")
            await callback.message.edit_text(f"✅ Правильно! Твоя серия: {streak}.")
            await send_duel_question(callback.bot, duel_id, user_id, game_key, streak, "🔥 Верно! Следующий раунд:")
        else:
            await callback.answer("Ошибка! Серия завершена.")
            await callback.message.edit_text(f"❌ Неверно. Правильный ответ: {question['answer']}.")
            await end_duel_run(callback.bot, duel_id, user_id, game_key, streak, "Ответ был неверным.")
        return

    if action == "move":
        duel_id = int(parts[2])
        move = parts[3]
        if move not in DUEL_MOVES:
            await callback.answer("Неизвестный ход.", show_alert=True)
            return
        with db() as con:
            duel = con.execute("""
                SELECT challenger_id, opponent_id, status, challenger_move, opponent_move
                FROM duels WHERE duel_id=?
            """, (duel_id,)).fetchone()
            if not duel or user_id not in duel[:2] or duel[2] != "active":
                await callback.answer("Дуэль не найдена или уже завершена.", show_alert=True)
                return
            challenger_id, opponent_id, status, challenger_move, opponent_move = duel
            is_challenger = user_id == challenger_id
            existing_move = challenger_move if is_challenger else opponent_move
            if existing_move:
                await callback.answer("Ты уже сделал свой ход. Ждём соперника.")
                return
            column = "challenger_move" if is_challenger else "opponent_move"
            con.execute(f"UPDATE duels SET {column}=? WHERE duel_id=? AND status='active'", (move, duel_id))
            if is_challenger:
                challenger_move = move
            else:
                opponent_move = move
            both_chosen = bool(challenger_move and opponent_move)
            if both_chosen:
                con.execute("UPDATE duels SET status='finished' WHERE duel_id=? AND status='active'", (duel_id,))
        if not both_chosen:
            await callback.answer("Ход принят! Ждём соперника.")
            await callback.message.edit_text("✅ Твой ход принят. Ожидаем выбор соперника…")
            other_id = opponent_id if is_challenger else challenger_id
            try:
                await callback.bot.send_message(other_id, "⚔️ Соперник уже сделал ход. Твой выход!")
            except Exception:
                pass
            return
        if challenger_move == opponent_move:
            result = "🤝 НИЧЬЯ!"
            challenger_reward = reward(challenger_id, xp=5, game=True, game_name=DUEL_GAME_NAMES["rps"])
            opponent_reward = reward(opponent_id, xp=5, game=True, game_name=DUEL_GAME_NAMES["rps"])
            challenger_text = "🤝 Ничья! +5 XP за участие." + achievement_text(challenger_reward)
            opponent_text = "🤝 Ничья! +5 XP за участие." + achievement_text(opponent_reward)
        elif (challenger_move, opponent_move) in DUEL_WINS:
            result = f"🏆 ПОБЕДИЛ ИГРОК {challenger_id}!"
            c_reward = reward(challenger_id, points=30, coins=15, xp=20, game=True, win=True, game_name=DUEL_GAME_NAMES["rps"])
            o_reward = reward(opponent_id, xp=5, game=True, game_name=DUEL_GAME_NAMES["rps"])
            challenger_text = "🏆 Ты победил! +30 баллов · +15 монет · +20 XP" + achievement_text(c_reward)
            opponent_text = "😅 В этот раз победил соперник. +5 XP за участие." + achievement_text(o_reward)
        else:
            result = f"🏆 ПОБЕДИЛ ИГРОК {opponent_id}!"
            o_reward = reward(opponent_id, points=30, coins=15, xp=20, game=True, win=True, game_name=DUEL_GAME_NAMES["rps"])
            c_reward = reward(challenger_id, xp=5, game=True, game_name=DUEL_GAME_NAMES["rps"])
            opponent_text = "🏆 Ты победил! +30 баллов · +15 монет · +20 XP" + achievement_text(o_reward)
            challenger_text = "😅 В этот раз победил соперник. +5 XP за участие." + achievement_text(c_reward)
        final_text = (
            f"⚔️ ДУЭЛЬ ЗАВЕРШЕНА!\n\n"
            f"Игрок {challenger_id}: {DUEL_MOVES[challenger_move]}\n"
            f"Игрок {opponent_id}: {DUEL_MOVES[opponent_move]}\n\n{result}"
        )
        await callback.answer("Дуэль завершена!")
        for player_id, personal_result in ((challenger_id, challenger_text), (opponent_id, opponent_text)):
            try:
                await callback.bot.send_message(player_id, final_text + "\n\n" + personal_result)
            except Exception:
                pass
        try:
            await callback.message.edit_text("⚔️ Твой ход принят. Дуэль завершена! Результат отправлен обоим игрокам.")
        except Exception:
            pass
        return

    await callback.answer("Неизвестное действие.", show_alert=True)


@dp.message()
async def handle_text_game_answers(message: Message):
    # Запуск аркадных игр обрабатываем здесь, потому что общий
    # текстовый обработчик зарегистрирован раньше отдельных игровых хендлеров.
    arcade_starts = {
        "🐍 Змейка": arcade_snake_start,
        "💎 Три в ряд": arcade_match3_start,
        "🔢 2048": arcade_2048_start,
    }
    if message.text in arcade_starts:
        await arcade_starts[message.text](message)
        return
    user_id = message.from_user.id
    if not message.text:
        return
    with db() as con:
        duel_run = con.execute("""
            SELECT r.duel_id, r.game_key, r.streak, r.question_json
            FROM duel_runs r JOIN duels d ON d.duel_id=r.duel_id
            WHERE r.user_id=? AND r.finished=0 AND d.status='active'
            AND r.game_key IN ('word', 'riddle', 'scramble')
            ORDER BY r.duel_id DESC LIMIT 1
        """, (user_id,)).fetchone()
    if duel_run:
        duel_id, game_key, streak, question_json = duel_run
        question = json.loads(question_json)
        actual = (message.text or "").strip().casefold().replace("ё", "е")
        expected = str(question["answer"]).casefold().replace("ё", "е")
        if actual == expected:
            streak += 1
            await message.answer(f"✅ Правильно! Твоя дуэльная серия: {streak}.")
            await send_duel_question(message.bot, duel_id, user_id, game_key, streak, "🔥 Верно! Следующий раунд:")
        else:
            await end_duel_run(message.bot, duel_id, user_id, game_key, streak, f"Неверный ответ. Правильно: {question['answer']}.")
        return
    item = active.get(user_id)
    if not item or item[0] not in ("word", "riddle", "scramble"):
        return
    game, expected, streak = item[0], item[1], item[2]
    actual = (message.text or "").strip().casefold().replace("ё", "е")
    expected_normalized = expected.casefold().replace("ё", "е")
    if actual == expected_normalized:
        streak += 1
        record_answer_streak(user_id, streak)
        points, coins, xp, doubled = apply_double_reward(user_id, 20, 10, 12)
        unlocked = reward(user_id, points=points, coins=coins, xp=xp, game=(streak == 1))
        next_expected, prompt = make_text_round(game)
        active[user_id] = (game, next_expected, streak)
        boost_note = "\n⚡ Удвоитель сработал!" if doubled else ""
        await message.answer(
            "✅ Правильно! " + streak_progress_text(streak)
            + f"\n+{points} баллов · +{coins} монет · +{xp} XP" + boost_note
            + achievement_text(unlocked) + "\n\n" + prompt
        )
    else:
        active.pop(user_id, None)
        game_names = {"word": "Угадай слово", "riddle": "Загадки", "scramble": "Перемешанные буквы"}
        unlocked = reward(user_id, xp=3, game=(streak == 0), win=(streak > 0), game_name=game_names.get(game, game))
        await message.answer(
            f"❌ Не угадал. Правильный ответ: {expected}.\n\n"
            + f"🏁 Серия завершена: {streak}.\n+3 XP за участие."
            + achievement_text(unlocked)
        )






# Четыре аркадные игры с управлением через inline-кнопки Telegram.
ARCADE_EMOJIS = ["🍎", "🍋", "🍇", "🍒", "🥝"]
ARCADE_DIRECTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}


def arcade_board_keyboard(game, board, controls):
    rows = []
    for r, line in enumerate(board):
        row = []
        for col, value in enumerate(line):
            label = str(value) if value not in (0, None, "") else "▫️"
            row.append(InlineKeyboardButton(text=label, callback_data=f"arcade:view:{game}"))
        rows.append(row)
    for labels in controls:
        rows.append([InlineKeyboardButton(text=label, callback_data=f"arcade:{game}:{action}") for label, action in labels])
    rows.append([InlineKeyboardButton(text="⏹ Завершить игру", callback_data=f"arcade:{game}:quit")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def arcade_snake_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬆️", callback_data="arcade:snake:up")],
        [InlineKeyboardButton(text="⬅️", callback_data="arcade:snake:left"),
         InlineKeyboardButton(text="⬇️", callback_data="arcade:snake:down"),
         InlineKeyboardButton(text="➡️", callback_data="arcade:snake:right")],
        [InlineKeyboardButton(text="⏹ Завершить", callback_data="arcade:snake:quit")]
    ])


def arcade_2048_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬆️", callback_data="arcade:2048:up")],
        [InlineKeyboardButton(text="⬅️", callback_data="arcade:2048:left"),
         InlineKeyboardButton(text="⬇️", callback_data="arcade:2048:down"),
         InlineKeyboardButton(text="➡️", callback_data="arcade:2048:right")],
        [InlineKeyboardButton(text="⏹ Завершить", callback_data="arcade:2048:quit")]
    ])


def arcade_render_grid(board):
    return "\n".join("".join(str(v) if v else "▫️" for v in row) for row in board)


def arcade_new_2048():
    board = [[0] * 4 for _ in range(4)]
    for _ in range(2):
        empty = [(r, c) for r in range(4) for c in range(4) if not board[r][c]]
        r, c = random.choice(empty)
        board[r][c] = 2
    return board


def arcade_move_2048(board, direction):
    old = [row[:] for row in board]
    gained = 0
    for i in range(4):
        if direction in ("left", "right"):
            line = board[i][:]
        else:
            line = [board[r][i] for r in range(4)]
        if direction in ("right", "down"):
            line.reverse()
        vals = [v for v in line if v]
        merged = []
        j = 0
        while j < len(vals):
            if j + 1 < len(vals) and vals[j] == vals[j + 1]:
                merged.append(vals[j] * 2)
                gained += vals[j] * 2
                j += 2
            else:
                merged.append(vals[j])
                j += 1
        line = merged + [0] * (4 - len(merged))
        if direction in ("right", "down"):
            line.reverse()
        if direction in ("left", "right"):
            board[i] = line
        else:
            for r in range(4):
                board[r][i] = line[r]
    changed = board != old
    if changed:
        empty = [(r, c) for r in range(4) for c in range(4) if not board[r][c]]
        if empty:
            r, c = random.choice(empty)
            board[r][c] = 4 if random.random() < 0.1 else 2
    return changed, gained


def arcade_match3_find_matches(board):
    marked = set()
    for r in range(5):
        for c in range(5):
            if c <= 2 and board[r][c] == board[r][c+1] == board[r][c+2]:
                k = c
                while k < 5 and board[r][k] == board[r][c]:
                    marked.add((r, k))
                    k += 1
            if r <= 2 and board[r][c] == board[r+1][c] == board[r+2][c]:
                k = r
                while k < 5 and board[k][c] == board[r][c]:
                    marked.add((k, c))
                    k += 1
    return marked


def arcade_match3_new_board():
    board = [[None for _ in range(5)] for _ in range(5)]
    for r in range(5):
        for c in range(5):
            choices = ARCADE_EMOJIS[:]
            if c >= 2 and board[r][c-1] == board[r][c-2]:
                choices = [x for x in choices if x != board[r][c-1]]
            if r >= 2 and board[r-1][c] == board[r-2][c]:
                choices = [x for x in choices if x != board[r-1][c]]
            board[r][c] = random.choice(choices)
    return board


def arcade_match3_has_valid_move(board):
    for r in range(5):
        for c in range(5):
            for dr, dc in ((0, 1), (1, 0)):
                nr, nc = r + dr, c + dc
                if nr >= 5 or nc >= 5:
                    continue
                board[r][c], board[nr][nc] = board[nr][nc], board[r][c]
                possible = bool(arcade_match3_find_matches(board))
                board[r][c], board[nr][nc] = board[nr][nc], board[r][c]
                if possible:
                    return True
    return False


def arcade_match3_ensure_move(board):
    # После каждого хода гарантируем хотя бы один обмен, дающий комбинацию.
    for _ in range(500):
        if arcade_match3_has_valid_move(board):
            return board
        flat = [value for row in board for value in row]
        random.shuffle(flat)
        board[:] = [flat[i:i + 5] for i in range(0, 25, 5)]
    return arcade_match3_ensure_move(arcade_match3_new_board())


def arcade_match3_clear(board):
    total = 0
    while True:
        marked = arcade_match3_find_matches(board)
        if not marked:
            break
        total += len(marked)
        for r, c in marked:
            board[r][c] = None
        for c in range(5):
            values = [board[r][c] for r in range(5) if board[r][c] is not None]
            values = [None] * (5 - len(values)) + values
            for r in range(5):
                board[r][c] = values[r]
        for r in range(5):
            for c in range(5):
                if board[r][c] is None:
                    board[r][c] = random.choice(ARCADE_EMOJIS)
    arcade_match3_ensure_move(board)
    return total


def arcade_match3_board_text(board):
    return "\n".join("".join(row) for row in board)


@dp.message(F.text == "🐍 Змейка")
async def arcade_snake_start(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    snake = [(3, 3), (3, 2), (3, 1)]
    food = (random.randrange(7), random.randrange(7))
    while food in snake:
        food = (random.randrange(7), random.randrange(7))
    active[user_id] = ("arcade_snake", snake, food, "right", 0)
    await message.answer("🐍 ЗМЕЙКА AZERT\n\nУправляй кнопками. Собирай 🍎 и не врезайся!\n\n" + arcade_snake_text(snake, food, 0), reply_markup=arcade_snake_keyboard())


def arcade_snake_text(snake, food, score):
    board = [["▫️" for _ in range(7)] for _ in range(7)]
    fr, fc = food
    board[fr][fc] = "🍎"
    for r, c in snake[1:]:
        board[r][c] = "🟩"
    r, c = snake[0]
    board[r][c] = "🐍"
    return f"Очки: {score}\n" + "\n".join("".join(row) for row in board)


@dp.message(F.text == "🧱 Тетрис")
async def arcade_tetris_start(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    active[user_id] = ("arcade_tetris", [0] * 6, 2, 0)
    await message.answer("🧱 ТЕТРИС AZERT\n\nВыбирай столбец кнопками ⬅️ и ➡️, затем нажимай ⬇️ Опустить. Заполни все 6 клеток одной горизонтали — линия исчезнет и принесёт 100 очков. Если столбец уже заполнен, выбери другой.\n\n" + arcade_tetris_text([0]*6, 2, 0), reply_markup=arcade_tetris_keyboard())


def arcade_tetris_text(heights, col, score):
    board = [["▫️" for _ in range(6)] for _ in range(8)]
    for c, h in enumerate(heights):
        for r in range(8-h, 8):
            board[r][c] = "🟦"
    if heights[col] < 8:
        board[7-heights[col]][col] = "🟥"
    return f"Очки: {score}\n" + "\n".join("".join(row) for row in board)


def arcade_tetris_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️", callback_data="arcade:tetris:left"),
         InlineKeyboardButton(text="⬇️ Опустить", callback_data="arcade:tetris:drop"),
         InlineKeyboardButton(text="➡️", callback_data="arcade:tetris:right")],
        [InlineKeyboardButton(text="⏹ Завершить", callback_data="arcade:tetris:quit")]
    ])


@dp.message(F.text == "💎 Три в ряд")
async def arcade_match3_start(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    board = arcade_match3_ensure_move(arcade_match3_new_board())
    active[user_id] = ("arcade_match3", board, None, 0, 0)
    await message.answer("💎 ТРИ В РЯД AZERT\n\n1️⃣ Нажми на фишку. 2️⃣ Нажми на соседнюю сверху, снизу, слева или справа. Обмен пройдёт, только если получится линия из 3 и более одинаковых фишек. За каждую убранную фишку — 10 очков.\n\n" + arcade_match3_board_text(board), reply_markup=arcade_match3_keyboard(board, None))


def arcade_match3_keyboard(board, selected):
    rows = []
    for r in range(5):
        row = []
        for c in range(5):
            label = board[r][c] + ("🔹" if selected == (r, c) else "")
            row.append(InlineKeyboardButton(text=label, callback_data=f"arcade:match3:cell:{r}:{c}"))
        rows.append(row)
    rows.append([InlineKeyboardButton(text="⏹ Завершить", callback_data="arcade:match3:quit")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@dp.message(F.text == "🔢 2048")
async def arcade_2048_start(message: Message):
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.username or message.from_user.full_name)
    board = arcade_new_2048()
    active[user_id] = ("arcade_2048", board, 0)
    await message.answer("🔢 2048 AZERT\n\nОбъединяй одинаковые числа стрелками и доберись до 2048!\n\n" + arcade_2048_text(board, 0), reply_markup=arcade_2048_keyboard())


def arcade_2048_text(board, score):
    return f"Очки: {score}\n" + "\n".join(" ".join(f"{v:4}" if v else "   ·" for v in row) for row in board)


async def arcade_finish(callback, user_id, game_name, score):
    active.pop(user_id, None)
    points = max(5, min(100, score // 5))
    coins = max(2, min(50, score // 20))
    unlocked = reward(user_id, points=points, coins=coins, xp=10, game=True, win=(score > 0), game_name=game_name)
    await callback.message.edit_text(f"🏁 Игра завершена: {game_name}\nРезультат: {score}\n\n+{points} баллов · +{coins} монет · +10 XP" + achievement_text(unlocked))


@dp.callback_query(F.data.startswith("arcade:"))
async def arcade_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    parts = callback.data.split(":")
    game, action = parts[1], parts[2]
    if game == "view":
        await callback.answer()
        return
    item = active.get(user_id)
    expected_type = {"snake": "arcade_snake", "tetris": "arcade_tetris", "match3": "arcade_match3", "2048": "arcade_2048"}[game]
    if not item or item[0] != expected_type:
        await callback.answer("Сначала запусти эту игру.", show_alert=True)
        return
    callback_notice = None
    if action == "quit":
        confirm_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Да, завершить", callback_data=f"arcade:{game}:quit_yes"),
             InlineKeyboardButton(text="↩️ Продолжить", callback_data=f"arcade:{game}:quit_no")]
        ])
        await callback.message.edit_text("⚠️ Точно хочешь завершить игру? Текущий результат будет сохранён как итоговый.", reply_markup=confirm_kb)
        await callback.answer()
        return
    if action == "quit_no":
        if game == "snake":
            snake, food, direction, score = item[1:]
            await callback.message.edit_text("🐍 ЗМЕЙКА AZERT\n\n" + arcade_snake_text(snake, food, score), reply_markup=arcade_snake_keyboard())
        elif game == "tetris":
            heights, col, score = item[1:]
            await callback.message.edit_text("🧱 ТЕТРИС AZERT\n\n" + arcade_tetris_text(heights, col, score), reply_markup=arcade_tetris_keyboard())
        elif game == "match3":
            board, selected, score, moves = item[1:]
            await callback.message.edit_text(f"💎 ТРИ В РЯД AZERT\nОчки: {score} · Комбинации: {moves}\n\n" + arcade_match3_board_text(board), reply_markup=arcade_match3_keyboard(board, selected))
        elif game == "2048":
            board, score = item[1:]
            await callback.message.edit_text("🔢 2048 AZERT\n\n" + arcade_2048_text(board, score), reply_markup=arcade_2048_keyboard())
        await callback.answer("Игра продолжается!")
        return
    if action == "quit_yes":
        score = item[-1] if game != "match3" else item[3]
        await arcade_finish(callback, user_id, {"snake":"Змейка","tetris":"Тетрис","match3":"Три в ряд","2048":"2048"}[game], score)
        await callback.answer("Игра завершена.")
        return
    if game == "snake":
        snake, food, direction, score = item[1:]
        if action not in ARCADE_DIRECTIONS:
            await callback.answer(); return
        dr, dc = ARCADE_DIRECTIONS[action]
        head = (snake[0][0]+dr, snake[0][1]+dc)
        eating = head == food
        body = snake if eating else snake[:-1]
        if not (0 <= head[0] < 7 and 0 <= head[1] < 7) or head in body:
            await arcade_finish(callback, user_id, "Змейка", score)
            await callback.answer("Столкновение! Игра окончена.")
            return
        snake = [head] + (snake if eating else snake[:-1])
        if eating:
            score += 10
            free = [(r,c) for r in range(7) for c in range(7) if (r,c) not in snake]
            food = random.choice(free) if free else None
        active[user_id] = ("arcade_snake", snake, food, action, score)
        await callback.message.edit_text("🐍 ЗМЕЙКА AZERT\n\n" + arcade_snake_text(snake, food, score), reply_markup=arcade_snake_keyboard())
    elif game == "tetris":
        heights, col, score = item[1:]
        if action == "left": col = max(0, col-1)
        elif action == "right": col = min(5, col+1)
        elif action == "drop":
            if heights[col] >= 8:
                await callback.answer("Этот столбец уже заполнен — выбери другой.", show_alert=True)
                return
            heights[col] += 1
            score += 1
            # Полная горизонтальная линия — в каждом из 6 столбцов
            # есть хотя бы один блок на текущем нижнем уровне.
            while min(heights) > 0:
                heights = [h - 1 for h in heights]
                score += 100
        active[user_id] = ("arcade_tetris", heights, col, score)
        await callback.message.edit_text("🧱 ТЕТРИС AZERT\n\n" + arcade_tetris_text(heights, col, score), reply_markup=arcade_tetris_keyboard())
    elif game == "match3":
        board, selected, score, moves = item[1:]
        if len(parts) == 5 and parts[2] == "cell":
            r, c = int(parts[3]), int(parts[4])
            if selected is None:
                selected = (r,c)
            elif abs(selected[0]-r)+abs(selected[1]-c) == 1:
                sr, sc = selected
                board[sr][sc], board[r][c] = board[r][c], board[sr][sc]
                if arcade_match3_find_matches(board):
                    cleared = arcade_match3_clear(board)
                    score += cleared * 10
                    moves += 1
                    callback_notice = f"Комбинация! +{cleared * 10} очков"
                else:
                    board[sr][sc], board[r][c] = board[r][c], board[sr][sc]
                    callback_notice = "Такой обмен не создаёт комбинацию. Попробуй другую пару."
                selected = None
            else:
                selected = (r,c)
            active[user_id] = ("arcade_match3", board, selected, score, moves)
            await callback.message.edit_text(f"💎 ТРИ В РЯД AZERT\nОчки: {score} · Комбинации: {moves}\n\n" + arcade_match3_board_text(board), reply_markup=arcade_match3_keyboard(board, selected))
        else:
            await callback.answer()
            return
    elif game == "2048":
        board, score = item[1:]
        changed, gained = arcade_move_2048(board, action)
        score += gained
        won = any(2048 in row for row in board)
        moves_left = any(not board[r][c] for r in range(4) for c in range(4)) or any(
            board[r][c] == board[r+1][c] for r in range(3) for c in range(4)
        ) or any(board[r][c] == board[r][c+1] for r in range(4) for c in range(3))
        if won:
            active[user_id] = ("arcade_2048", board, score)
            await arcade_finish(callback, user_id, "2048", score + 2048)
            await callback.answer("Ты собрал 2048! 🎉")
            return
        if not moves_left:
            await arcade_finish(callback, user_id, "2048", score)
            await callback.answer("Ходов больше нет.")
            return
        active[user_id] = ("arcade_2048", board, score)
        await callback.message.edit_text("🔢 2048 AZERT\n\n" + arcade_2048_text(board, score), reply_markup=arcade_2048_keyboard())
    if callback_notice:
        await callback.answer(callback_notice)
    else:
        await callback.answer()


@dp.callback_query(F.data.startswith("arcade:view:"))
async def arcade_view_callback(callback: CallbackQuery):
    await callback.answer()


async def main():
    init_db()
    bot = Bot(TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
