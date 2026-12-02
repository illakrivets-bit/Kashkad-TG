"""KASKADZ: friendly chat interactions and mini-games for the owner's linked account."""
import ast
import json
import operator
import os
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from telethon import events

FREE = {
    "help": "Список команд",
    "free": "Бесплатные команды",
    "premium": "Дополнительные игровые команды",
    "about": "О KASKADZ",
    "rules": "Правила общения",
    "id": "ID чата",
    "chat": "Информация о чате",
    "date": "Дата",
    "time": "Время",
    "profile": "Профиль подключённого аккаунта",
    "myid": "Твой Telegram ID",
    "username": "Твой username",
    "name": "Имя аккаунта",
    "ping": "Проверка отклика",
    "status": "Статус сессии",
    "uptime": "Время работы сессии",
    "chars": "Символы и слова в тексте",
    "words": "Количество слов",
    "coin": "Подбросить монету",
    "dice": "Бросить кубик",
    "d20": "Кубик на 20 граней",
    "random": "Случайное число",
    "choose": "Случайный выбор из вариантов",
    "8ball": "Шуточный ответ",
    "riddle": "Загадка другу с проверкой ответа",
    "trivia": "Викторина с проверкой ответа",
    "truth": "Вопрос другу с ожиданием ответа",
    "challenge": "Небольшое задание другу",
    "guess": "Игра «Угадай число»",
    "quiz": "Викторина для друга",
    "rps": "Камень, ножницы, бумага",
    "vote": "Мини-голосование в чате",
    "cancelgame": "Остановить текущую игру",
    "troll": "Безобидный дружеский троллинг",
    "fakeupdate": "Шуточное фальшивое обновление с раскрытием шутки",
    "roast": "Мягкая дружеская подколка",
    "compliment": "Добрый комплимент",
    "joke": "Шутка",
    "fact": "Интересный факт",
    "topic": "Тема для разговора",
    "question": "Вопрос другу",
    "nickname": "Случайное игровое прозвище",
    "compat": "Шуточная совместимость команды",
    "meme": "Текстовая мем-реакция",
    "duel": "Запустить дружеское соревнование",
    "team": "Разделить имена на команды",
    "upper": "Текст в верхнем регистре",
    "lower": "Текст в нижнем регистре",
    "reverse": "Перевернуть текст",
    "clap": "Добавить хлопки между словами",
    "quote": "Оформить цитату",
    "frame": "Рамка для текста",
    "calc": "Калькулятор",
    "sum": "Сумма чисел",
    "avg": "Среднее арифметическое",
    "percent": "Посчитать процент",
    "sqrt": "Квадратный корень",
    "dateplus": "Дата через N дней",
    "daysleft": "Сколько дней до даты",
}

PREMIUM = {
    "bossfight": "Совместная битва с игровым боссом",
    "treasure": "Поиск виртуального сокровища",
    "mystery": "Детективная загадка с ответом",
    "quizx": "Расширенная викторина",
    "riddlex": "Сложная загадка для друга",
    "tournament": "Турнир из трёх мини-раундов",
    "storygame": "Совместная история: друг выбирает продолжение",
    "luckduel": "Соревнование на удачу",
    "secretword": "Угадай секретное слово",
    "chain": "Цепочка слов на последнюю букву",
    "missionx": "Расширенное безопасное задание",
    "roastx": "Дополнительная мягкая подколка",
    "duoxp": "Шуточные очки вашей команды",
    "event": "Случайное событие для чата",
    "finalround": "Финальный раунд викторины",
}

ALL = {**FREE, **PREMIUM}
STARTED_AT = datetime.now().astimezone()


class PersistentGameStore(dict):
    """Small SQLite-backed store for active game state; chat messages are never stored."""

    def __init__(self, db_path=None):
        super().__init__()
        self.db_path = Path(db_path or os.getenv("KASKADZ_DB_PATH", "data/kaskadz.sqlite3"))
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path, timeout=10) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS active_games "
                "(chat_id TEXT PRIMARY KEY, state_json TEXT NOT NULL)"
            )
            rows = db.execute("SELECT chat_id, state_json FROM active_games").fetchall()
        for chat_id, raw_state in rows:
            state = json.loads(raw_state)
            if "until" in state:
                state["until"] = datetime.fromisoformat(state["until"])
            super().__setitem__(int(chat_id), state)

    def _write(self, chat_id, state):
        raw_state = json.dumps(
            state,
            ensure_ascii=False,
            default=lambda value: value.isoformat() if isinstance(value, datetime) else str(value),
        )
        with sqlite3.connect(self.db_path, timeout=10) as db:
            db.execute(
                "INSERT INTO active_games(chat_id, state_json) VALUES(?, ?) "
                "ON CONFLICT(chat_id) DO UPDATE SET state_json=excluded.state_json",
                (str(chat_id), raw_state),
            )

    def __setitem__(self, chat_id, state):
        super().__setitem__(chat_id, state)
        self._write(chat_id, state)

    def save(self, chat_id):
        if chat_id in self:
            self._write(chat_id, self[chat_id])

    def pop(self, chat_id, default=None):
        existed = chat_id in self
        result = super().pop(chat_id, default)
        if existed:
            with sqlite3.connect(self.db_path, timeout=10) as db:
                db.execute("DELETE FROM active_games WHERE chat_id = ?", (str(chat_id),))
        return result

    def clear(self):
        super().clear()
        with sqlite3.connect(self.db_path, timeout=10) as db:
            db.execute("DELETE FROM active_games")


GAMES = PersistentGameStore()

QUIZZES = [
    ("Какая планета известна своими кольцами?", "сатурн"),
    ("Сколько сторон у шестиугольника?", "6"),
    ("Какой океан самый большой?", "тихий"),
    ("Сколько будет 9 × 7?", "63"),
]
RIDDLES = [
    ("У чего есть клавиши, но нет замков?", "пианино"),
    ("Что становится больше, если его перевернуть: 6 или 9?", "6"),
    ("Что можно увидеть с закрытыми глазами?", "сон"),
]
ROCK = {"камень", "к", "rock"}
PAPER = {"бумага", "б", "paper"}
SCISSORS = {"ножницы", "н", "ножницы", "scissors"}


def _normal(value):
    return " ".join(value.lower().strip().replace("ё", "е").split()).strip("!?.,:;")


def _calc(expr):
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
           ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
           ast.UAdd: operator.pos}
    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(b) > 8:
                raise ValueError
            result = ops[type(node.op)](a, b)
            if abs(result) > 10**25:
                raise ValueError
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](visit(node.operand))
        raise ValueError
    return visit(ast.parse(expr, mode="eval"))


def _help_page(premium=False):
    source = PREMIUM if premium else FREE
    heading = "ДОПОЛНИТЕЛЬНЫЕ ИГРОВЫЕ" if premium else "КОМАНДЫ KASKADZ"
    lines = [f"{heading} ({len(source)})"]
    lines.extend(f"/{name} — {desc}" for name, desc in source.items())
    return "\n".join(lines)


async def execute(name, args, event, client, premium_enabled=False):
    text = args.strip()
    if name not in ALL:
        return None
    now = datetime.now().astimezone()

    if name in {"help", "free"}:
        return _help_page(False)
    if name == "premium":
        return _help_page(True)
    if name == "about":
        return "KASKADZ — личный помощник для дружеских игр, общения и мини-троллинга."
    if name == "rules":
        return "Игры рассчитаны на добровольное участие. Никакого настоящего мута, спама, давления или управления чужим аккаунтом."
    if name == "id":
        return f"ID чата: {event.chat_id}\nID сообщения: {event.id}"
    if name == "chat":
        chat = await event.get_chat()
        title = getattr(chat, "title", None) or getattr(chat, "first_name", None) or "Личный чат"
        return f"Чат: {title}\nID: {event.chat_id}"
    if name == "date":
        return now.strftime("📅 %d.%m.%Y")
    if name == "time":
        return now.strftime("🕒 %H:%M:%S %Z")
    if name in {"profile", "myid", "username", "name"}:
        me = await client.get_me()
        full = " ".join(x for x in [me.first_name, me.last_name] if x)
        if name == "profile":
            return f"Профиль аккаунта\nИмя: {full or '—'}\nUsername: @{me.username or 'не задан'}\nID: {me.id}"
        if name == "myid":
            return f"Твой Telegram ID: {me.id}"
        if name == "username":
            return f"Username: @{me.username}" if me.username else "Username не задан."
        return full or "Имя не задано."
    if name == "ping":
        return "🏓 KASKADZ на связи!"
    if name == "status":
        return "🟢 Подключённая сессия активна."
    if name == "uptime":
        return f"Сессия запущена: {STARTED_AT.strftime('%d.%m.%Y %H:%M:%S %Z')}"
    if name in {"chars", "words"}:
        return f"Символов: {len(text)}\nСлов: {len(text.split())}" if name == "chars" else f"Слов: {len(text.split())}"

    if name in {"guess", "quiz", "trivia", "riddle", "riddlex", "secretword", "vote",
                "rps", "truth", "challenge", "duel", "bossfight", "treasure", "mystery",
                "tournament", "storygame", "luckduel", "chain", "missionx"}:
        if event.chat_id in GAMES:
            return "В этом чате уже идёт игра. Заверши её ответом или используй /cancelgame."
        if name == "guess":
            answer = random.randint(1, 20)
            GAMES[event.chat_id] = {"kind": "guess", "answer": answer, "tries": 0, "until": now + timedelta(minutes=10)}
            return "🎯 ИГРА «УГАДАЙ ЧИСЛО»\nЯ загадал число от 1 до 20. Друг, отправь число одним сообщением!"
        if name in {"quiz", "trivia", "quizx", "finalround"}:
            question, answer = random.choice(QUIZZES)
            GAMES[event.chat_id] = {"kind": "answer", "answer": answer, "tries": 0, "until": now + timedelta(minutes=10)}
            return f"🧠 ВИКТОРИНА\n{question}\nДруг, напиши ответ!"
        if name in {"riddle", "riddlex", "mystery"}:
            question, answer = random.choice(RIDDLES)
            GAMES[event.chat_id] = {"kind": "answer", "answer": answer, "tries": 0, "until": now + timedelta(minutes=10)}
            return f"🕵️ ЗАГАДКА\n{question}\nДруг, попробуй отгадать!"
        if name == "secretword":
            pairs = [("Как называется устройство, на котором играют в Minecraft?", "компьютер"),
                     ("Как называется спутник Земли?", "луна")]
            question, answer = random.choice(pairs)
            GAMES[event.chat_id] = {"kind": "answer", "answer": answer, "tries": 0, "until": now + timedelta(minutes=10)}
            return f"🔐 СЕКРЕТНОЕ СЛОВО\n{question}\nДруг, напиши ответ!"
        if name == "vote":
            options = [v.strip() for v in text.split("|") if v.strip()]
            if len(options) < 2 or len(options) > 5:
                return "Формат: /vote Пицца | Суши | Бургер (от 2 до 5 вариантов)"
            GAMES[event.chat_id] = {"kind": "vote", "options": options, "until": now + timedelta(minutes=10)}
            return "🗳️ ГОЛОСОВАНИЕ\n" + "\n".join(f"{i+1}. {v}" for i, v in enumerate(options)) + "\nДруг, отправь номер своего выбора."
        if name == "rps":
            GAMES[event.chat_id] = {"kind": "rps", "until": now + timedelta(minutes=10)}
            return "✊ КАМЕНЬ, НОЖНИЦЫ, БУМАГА\nДруг, напиши: камень, ножницы или бумага."
        if name == "truth":
            prompt = random.choice(["Какую игру ты хотел бы пройти вместе?", "Какой навык хотел бы освоить?", "Какое место хотел бы посетить?"])
            GAMES[event.chat_id] = {"kind": "reply", "until": now + timedelta(minutes=10)}
            return "💬 ВОПРОС ДРУГУ\n" + prompt + "\nЖду ответ одним сообщением!"
        if name in {"challenge", "missionx"}:
            prompt = random.choice(["Назови за 10 секунд три игры, которые тебе нравятся.", "Придумай название вашей команде.", "Назови необычную идею для совместного проекта."])
            GAMES[event.chat_id] = {"kind": "reply", "until": now + timedelta(minutes=10)}
            return "🎯 МИНИ-ЗАДАНИЕ\n" + prompt + "\nДруг, твой ход!"
        if name in {"duel", "luckduel", "tournament", "bossfight", "treasure", "storygame", "chain", "finalround"}:
            prompts = {
                "duel": "Выбери число от 1 до 10. Я тоже выберу — победит тот, кто ближе к 7!",
                "luckduel": "Выбери число от 1 до 100. Проверим твою удачу!",
                "tournament": "Турнир начинается! Первый раунд: напиши число от 1 до 10.",
                "bossfight": "Пиксельный босс появился! Выбери число от 1 до 20 для атаки.",
                "treasure": "Перед тобой три сундука. Напиши 1, 2 или 3, чтобы найти сокровище.",
                "storygame": "Совместная история! Выбери продолжение: 1 — отправиться в лес, 2 — исследовать замок.",
                "chain": "Цепочка слов! Напиши любое слово — следующий ход должен начинаться с его последней буквы.",
                "finalround": "Финальный раунд! Напиши число от 1 до 20.",
            }
            GAMES[event.chat_id] = {"kind": name, "until": now + timedelta(minutes=10)}
            return "🎮 " + prompts[name] + "\nДруг, твой ход!"
    if name == "team":
        names = [part.strip() for part in text.replace(",", "|").split("|") if part.strip()]
        if len(names) < 2:
            return "Формат: /team Игрок 1 | Игрок 2 | Игрок 3"
        if len(names) > 20:
            return "Можно разделить не более 20 игроков за раз."
        random.shuffle(names)
        first, second = names[::2], names[1::2]
        return "⚔️ КОМАНДЫ KASKADZ\nКоманда 1: " + ", ".join(first) + "\nКоманда 2: " + ", ".join(second)

    if name == "cancelgame":
        if GAMES.pop(event.chat_id, None):
            return "Игра остановлена."
        return "Сейчас нет активной игры."

    if name == "coin":
        return random.choice(["🪙 Орёл!", "🪙 Решка!"])
    if name == "dice":
        return f"🎲 Выпало: {random.randint(1, 6)}"
    if name == "d20":
        return f"🎲 Выпало: {random.randint(1, 20)}"
    if name == "random":
        try:
            a, b = [int(x) for x in text.split()] if text else (1, 100)
            if a > b or b - a > 10**9:
                raise ValueError
            return f"🎲 Выпало: {random.randint(a, b)}"
        except Exception:
            return "Формат: /random 1 100"
    if name == "choose":
        choices = [x.strip() for x in text.split("|") if x.strip()]
        return f"🎯 Выбор: {random.choice(choices)}" if len(choices) >= 2 else "Формат: /choose чай | кофе"
    if name == "8ball":
        return random.choice(["🎱 Определённо да.", "🎱 Скорее да.", "🎱 Пока неясно.", "🎱 Спроси позже.", "🎱 Вероятнее нет."])
    if name == "troll":
        return random.choice([
            "🚨 KASKADZ обнаружил подозрительно высокий уровень крутости в этом чате...\n✅ Проверка завершена: это просто твой друг 😎",
            "📡 Сканирование друга... Найдено: 99% мемов, 1% серьёзности. Проверка шуточная 😂",
            "⚠️ Внимание! Друг временно назначен главным по хорошему настроению. Отменить нельзя, потому что это комплимент 😄",
        ])
    if name == "fakeupdate":
        return "⚙️ KASKADZ устанавливает обновление дружбы: 1%... 50%... 99%...\n✅ Шутка! Никаких изменений в телефоне или аккаунте не происходит 😄"
    if name in {"roast", "roastx"}:
        return random.choice(["Ты так долго выбираешь игру, что успеваешь пройти её меню 😄", "Твой план настолько секретный, что даже план пока не в курсе 😂", "У тебя режим энергосбережения даже у идей включён 😄"])
    if name == "compliment":
        return random.choice(["С тобой весело играть!", "Ты умеешь придумывать интересные идеи.", "Хороший друг — редкий бонус, и это про тебя."])
    if name == "joke":
        return random.choice(["Почему компьютер не спорит? У него нет аргументов — только данные.", "— Ты готов? — Да. — Тогда начинаем ждать.", "У программиста выходной: он просто закрыл все задачи."])
    if name == "fact":
        return random.choice(["У осьминога три сердца.", "У пчёл пять глаз.", "Банан с точки зрения ботаники считается ягодой."])
    if name in {"topic", "question"}:
        return random.choice(["Какую игру стоит попробовать вместе?", "Если бы вы создали игру, о чём она была бы?", "Какой навык было бы интересно освоить вдвоём?"])
    if name == "nickname":
        return random.choice(["Капитан Пиксель", "Мастер Кубик", "Профессор Мем", "Лорд Клавиша", "Генерал Лаг"])
    if name in {"compat", "duoxp"}:
        return f"🤝 Командная совместимость: {random.randint(50, 100)}% (шуточные очки, не реальная оценка)."
    if name == "meme":
        return random.choice(["Когда игра запустилась с первого раза: подозрительно.", "План был идеален. Потом пришёл понедельник.", "Я: сейчас быстро. Также я через два часа:"])
    if name == "event":
        return random.choice(["Событие: сегодня вы команда исследователей пиксельного мира.", "Событие: бонус +10 к удаче на следующий бросок.", "Событие: найден редкий артефакт хорошего настроения."])
    if name == "missionx":
        return "Миссия: придумайте название своей команде за одну минуту."
    if name == "duo":
        return "Вы команда KASKADZ! (шуточный статус)."

    if name in {"upper", "lower", "reverse", "clap", "quote", "frame"}:
        if not text:
            return f"Добавь текст после команды. Пример: /{name} Привет"
        if name == "upper":
            return text.upper()
        if name == "lower":
            return text.lower()
        if name == "reverse":
            return text[::-1]
        if name == "clap":
            return " 👏 ".join(text.split())
        if name == "quote":
            return f"«{text}»"
        return f"╔{'═' * min(len(text), 40)}╗\n{text}\n╚{'═' * min(len(text), 40)}╝"

    if name in {"calc", "sum", "avg", "percent", "sqrt"}:
        try:
            if name == "calc":
                return f"🧮 {_calc(text)}"
            nums = [float(x) for x in text.replace(",", " ").split()]
            if not nums:
                raise ValueError
            if name == "sum":
                result = sum(nums)
            elif name == "avg":
                result = sum(nums) / len(nums)
            elif name == "percent" and len(nums) == 2:
                result = nums[0] * nums[1] / 100
            elif name == "sqrt" and nums[0] >= 0:
                result = nums[0] ** 0.5
            else:
                return "Проверь формат. Например: /percent 200 15"
            return f"🧮 {result}"
        except Exception:
            return "Не удалось вычислить. Проверь числа."
    if name == "dateplus":
        try:
            from datetime import timedelta
            return (now + timedelta(days=int(text))).strftime("%d.%m.%Y")
        except Exception:
            return "Формат: /dateplus 7"
    if name == "daysleft":
        try:
            from datetime import date
            return f"Дней до даты: {(date.fromisoformat(text) - date.today()).days}"
        except Exception:
            return "Формат: /daysleft 2027-01-01"
    return "Команда не найдена."


def install(client, premium_enabled=True):
    @client.on(events.NewMessage(incoming=True))
    async def friend_game_reply(event):
        if not event.is_private or not event.message.message:
            return
        state = GAMES.get(event.chat_id)
        if not state:
            return
        if datetime.now().astimezone() > state["until"]:
            GAMES.pop(event.chat_id, None)
            await event.respond("⌛ Время игры истекло. Если хотите сыграть ещё, запусти команду заново.")
            return

        answer = _normal(event.raw_text)
        kind = state["kind"]
        if kind == "guess":
            try:
                number = int(answer)
                if not 1 <= number <= 20:
                    raise ValueError
            except ValueError:
                await event.respond("Напиши целое число от 1 до 20.")
                return
            state["tries"] += 1
            GAMES.save(event.chat_id)
            target = state["answer"]
            if number == target:
                GAMES.pop(event.chat_id, None)
                await event.respond(f"🎉 Угадал! Число было {target}. Попыток: {state['tries']}.")
            elif state["tries"] >= 6:
                GAMES.pop(event.chat_id, None)
                await event.respond(f"Игра окончена. Загаданное число: {target}. Попробуем ещё раз?")
            else:
                await event.respond("Больше ⬆️" if number < target else "Меньше ⬇️")
            return
        if kind in {"answer"}:
            state["tries"] += 1
            GAMES.save(event.chat_id)
            if answer == state["answer"] or (state["answer"] == "6" and answer == "шесть"):
                GAMES.pop(event.chat_id, None)
                await event.respond("✅ Правильно! Отличный ответ.")
            elif state["tries"] >= 3:
                GAMES.pop(event.chat_id, None)
                await event.respond(f"Попытки закончились. Ответ: {state['answer']}.")
            else:
                await event.respond("Пока не угадал. Попробуй ещё раз!")
            return
        if kind == "vote":
            try:
                choice = int(answer)
                options = state["options"]
                if not 1 <= choice <= len(options):
                    raise ValueError
            except ValueError:
                await event.respond(f"Отправь номер от 1 до {len(state['options'])}.")
                return
            GAMES.pop(event.chat_id, None)
            await event.respond(f"🗳️ Голос принят: {options[choice - 1]}")
            return
        if kind == "rps":
            choices = {"камень": ROCK, "бумага": PAPER, "ножницы": SCISSORS}
            player = next((key for key, aliases in choices.items() if answer in aliases), None)
            if not player:
                await event.respond("Напиши: камень, ножницы или бумага.")
                return
            bot_choice = random.choice(["камень", "бумага", "ножницы"])
            GAMES.pop(event.chat_id, None)
            if player == bot_choice:
                result = "Ничья!"
            elif (player, bot_choice) in {("камень", "ножницы"), ("ножницы", "бумага"), ("бумага", "камень")}:
                result = "Ты выиграл! 🏆"
            else:
                result = "На этот раз выиграл KASKADZ 😎"
            await event.respond(f"✊ Ты: {player}\nKASKADZ: {bot_choice}\n{result}")
            return
        GAMES.pop(event.chat_id, None)
        if kind == "reply":
            await event.respond("💬 Ответ принят! Спасибо за участие 😄")
        elif kind == "duel":
            try:
                number = int(answer)
                if not 1 <= number <= 10:
                    raise ValueError
                bot_number = random.randint(1, 10)
                await event.respond(f"Твоё число: {number}. Число KASKADZ: {bot_number}. " +
                                    ("Ты выиграл!" if abs(number-7) < abs(bot_number-7) else "Раунд за KASKADZ!"))
            except ValueError:
                await event.respond("Напиши число от 1 до 10.")
                GAMES[event.chat_id] = state
        elif kind == "luckduel":
            try:
                number = int(answer)
                if not 1 <= number <= 100:
                    raise ValueError
                await event.respond(f"Твой результат: {number}. 🎲 Проверка удачи завершена!")
            except ValueError:
                await event.respond("Напиши число от 1 до 100.")
                GAMES[event.chat_id] = state
        elif kind in {"tournament", "finalround"}:
            await event.respond("Раунд завершён! 🏁")
        elif kind == "bossfight":
            await event.respond("💥 Атака засчитана! Пиксельный босс повержен в дружеской игре.")
        elif kind == "treasure":
            await event.respond(random.choice(["💎 Ты нашёл виртуальный кристалл!", "🪙 Ты нашёл золотую монету!", "📦 Сундук оказался полон конфет!"]))
        elif kind == "storygame":
            await event.respond("📖 Отличный выбор! В истории открывается новая глава.")
        elif kind == "chain":
            word = answer
            await event.respond(f"🔗 Первое слово: {word}. Теперь ход владельца — слово на букву «{word[-1]}».")
        elif kind == "reply":
            await event.respond("Ответ принят!")
    
    @client.on(events.NewMessage(outgoing=True, pattern=r"^/([a-zA-Z0-9_]+)(?:\s+(.*))?$"))
    async def command_handler(event):
        if not event.is_private:
            return
        name = (event.pattern_match.group(1) or "").lower()
        args = event.pattern_match.group(2) or ""
        if name not in ALL:
            return
        try:
            result = await execute(name, args, event, client, premium_enabled=premium_enabled)
            if result:
                for chunk_start in range(0, len(result), 3800):
                    await event.reply(result[chunk_start:chunk_start + 3800])
        except Exception:
            import logging
            logging.getLogger("kaskadz.commands").exception("Command failed: %s", name)
            await event.reply("Команда не выполнилась. Проверь аргументы и подключение.")
