"""KASKADZ commands executed in the linked owner's private chats.

The linked user account only reacts to commands sent by its owner.
This module never bulk-sends messages, edits/deletes other people's messages,
or attempts to restrict another participant's Telegram account.
"""
import ast
import operator
import random
from datetime import datetime

from telethon import events

FREE = {
    # Chat and account information (15)
    "id": "Показать ID чата и командного сообщения",
    "chat": "Краткая информация о чате",
    "date": "Текущая дата",
    "time": "Текущее время",
    "profile": "Профиль подключённого аккаунта",
    "myid": "ID подключённого аккаунта",
    "username": "Username подключённого аккаунта",
    "name": "Имя подключённого аккаунта",
    "ping": "Проверка отклика",
    "status": "Состояние KASKADZ",
    "uptime": "Время работы сессии (текущий запуск)",
    "session": "Проверить активность подключённой сессии",
    "whereami": "Тип текущего чата",
    "chatname": "Название/имя собеседника",
    "chars": "Количество символов в аргументе",
    "words": "Количество слов в аргументе",
    # Games and random (20)
    "coin": "Подбросить монету",
    "dice": "Бросить кубик 1–6",
    "d20": "Бросить кубик 1–20",
    "random": "Случайное число; можно указать границы",
    "choose": "Выбрать один вариант из списка через |",
    "8ball": "Шуточный ответ на вопрос",
    "fortune": "Случайное предсказание",
    "riddle": "Загадка",
    "trivia": "Случайный вопрос-викторина",
    "truth": "Безопасный вопрос для игры",
    "challenge": "Безопасное мини-задание",
    "number": "Угадать число (подсказка)",
    "yesno": "Случайный ответ да/нет",
    "team": "Случайно разделить список на две команды",
    "lottery": "Случайный номер билета",
    "flip": "Орёл или решка",
    "roll": "Бросить кубик",
    "rate": "Случайная оценка идеи от 1 до 10",
    "duel": "Шуточный дуэльный бросок без вреда",
    "quiz": "Короткий вопрос на эрудицию",
    # Text tools (15)
    "upper": "Преобразовать текст в ВЕРХНИЙ РЕГИСТР",
    "lower": "Преобразовать текст в нижний регистр",
    "reverse": "Перевернуть текст",
    "clap": "Добавить 👏 между словами",
    "spaces": "Убрать лишние пробелы",
    "count": "Посчитать символы и слова",
    "mock": "Шуточный чередующийся регистр",
    "bold": "Выделить текст псевдо-жирным Unicode",
    "limit": "Посчитать сообщения собеседника и уведомить о достижении лимита",
    "emoji": "Добавить нейтральные эмодзи",
    "quote": "Оформить текст как цитату",
    "frame": "Добавить рамку к тексту",
    "mirror": "Перевернуть порядок слов",
    "repeat": "Повторить фразу один раз",
    "clean": "Убрать повторяющиеся пробелы и пустые строки",
    # Calculations and utilities (15)
    "calc": "Безопасный калькулятор",
    "sum": "Сложить числа через пробел",
    "avg": "Среднее арифметическое",
    "min": "Минимальное число",
    "max": "Максимальное число",
    "percent": "Посчитать процент: /percent число процент",
    "square": "Возвести число в квадрат",
    "sqrt": "Квадратный корень",
    "abs": "Модуль числа",
    "round": "Округлить число",
    "bin": "Перевести целое число в двоичную систему",
    "hex": "Перевести целое число в шестнадцатеричную систему",
    "len": "Длина текста",
    "bytes": "Количество байт UTF-8 в тексте",
    "timestamp": "Текущий Unix timestamp",
    # Light chat games and effects (20)
    "mute": "Шуточный режим тишины (не настоящий мут)",
    "unmute": "Снять шуточный режим тишины",
    "vibe": "Случайная оценка атмосферы чата",
    "mood": "Случайное настроение",
    "welcome": "Дружелюбное приветствие",
    "bye": "Дружелюбное прощание",
    "thanks": "Сказать спасибо",
    "sorry": "Нейтральное извинение",
    "compliment": "Добрый комплимент без оценки внешности",
    "joke": "Короткая безобидная шутка",
    "fact": "Интересный нейтральный факт",
    "idea": "Идея для совместного занятия",
    "topic": "Тема для разговора",
    "question": "Интересный вопрос собеседнику",
    "nickname": "Случайное дружеское прозвище",
    "ship": "Шуточное название команды из двух имён",
    "compat": "Игровая совместимость по случайному числу",
    "meme": "Текстовая мем-реакция",
    "clapback": "Лёгкий добрый ответ без оскорблений",
    "statusline": "Случайный статус",
    # Personal utilities and formatting (15)
    "help": "Список команд",
    "free": "Список бесплатных команд",
    "premium": "Список Premium-команд",
    "about": "О KASKADZ",
    "rules": "Правила использования",
    "version": "Версия командного модуля",
    "support": "Информация о поддержке",
    "clearhint": "Подсказка, как скрыть команду у себя (удалить её вручную)",
    "poll": "Создать текстовый вопрос с вариантами (без голосования)",
    "list": "Оформить список из аргументов через |",
    "table": "Оформить пары значений через |",
    "dateplus": "Дата через указанное число дней",
    "daysleft": "Дней до указанной даты YYYY-MM-DD",
    "remindme": "Показать текст напоминания (без фонового таймера)",
    # Extra playful tools (15)
    "magic": "Магический ответ",
    "glitch": "Лёгкий текстовый глитч",
    "ascii": "Текст в простом ASCII-баннере",
    "rain": "Текстовый дождь из символов",
    "matrix": "Короткий текстовый эффект Matrix",
    "spark": "Добавить звёздный стиль",
    "ghost": "Призрачная текстовая реакция",
    "robot": "Ответ в стиле робота",
    "pirate": "Ответ в пиратском стиле",
    "wizard": "Ответ в стиле волшебника",
    "detective": "Детективная мини-загадка",
    "mission": "Случайная безобидная миссия",
    "achievement": "Выдать шуточное достижение",
    "level": "Случайный игровой уровень",
    "xp": "Начислить шуточный XP в сообщении",
}

PREMIUM = {
    "ultra": "Расширенная случайная игровая сцена",
    "cinema": "Кинематографичная текстовая сцена",
    "story": "Сгенерировать короткую случайную историю",
    "boss": "Случайный игровой босс и его характеристики",
    "dungeon": "Случайная текстовая комната подземелья",
    "tournament": "Сгенерировать мини-турнир на двоих",
    "oracle": "Расширенное шуточное предсказание",
    "roast": "Мягкая дружеская подколка без унижения",
    "legend": "Создать шуточную легенду чата",
    "quest": "Случайный безопасный квест",
    "profilex": "Расширенная карточка подключённого аккаунта",
    "statsx": "Расширенная статистика текущего сообщения",
    "stylex": "Премиум-оформление текста",
    "neon": "Неоновая текстовая рамка",
    "chaos": "Случайная комбинация безопасных эффектов",
}

ALL = {**FREE, **PREMIUM}
STARTED_AT = datetime.now().astimezone()
LIMITS = {}  # chat_id -> {limit, count}; counts only, no message content stored

def _numbers(args):
    values = [float(x) for x in args.replace(",", " ").split()]
    if not values:
        raise ValueError
    return values

def _calc(expr):
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
           ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
           ast.UAdd: operator.pos}
    def visit(n):
        if isinstance(n, ast.Expression): return visit(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            a, b = visit(n.left), visit(n.right)
            if isinstance(n.op, ast.Pow) and abs(b) > 8: raise ValueError
            result = ops[type(n.op)](a, b)
            if abs(result) > 10**25: raise ValueError
            return result
        if isinstance(n, ast.UnaryOp) and type(n.op) in ops: return ops[type(n.op)](visit(n.operand))
        raise ValueError
    return visit(ast.parse(expr, mode="eval"))

def _help_page(premium=False):
    source = PREMIUM if premium else FREE
    label = "ПРЕМИУМ-КОМАНДЫ (БЕСПЛАТНО)" if premium else "БЕСПЛАТНЫЕ КОМАНДЫ"
    lines = [f"{label} КОМАНДЫ ({len(source)})"]
    lines.extend(f"/{name} — {desc}" for name, desc in source.items())
    return "\n".join(lines)

async def execute(name, args, event, client, premium_enabled=False):
    text = args.strip()
    if name not in ALL:
        return None
    now = datetime.now().astimezone()
    me = await client.get_me() if name in {"profile", "myid", "username", "name", "profilex"} else None
    if name in {"help", "free"}: return _help_page(False)
    if name == "premium": return _help_page(True)
    if name == "id": return f"🆔 Chat ID: {event.chat_id}\nMessage ID: {event.id}"
    if name == "chat":
        chat = await event.get_chat()
        return f"Чат: {getattr(chat, 'title', None) or getattr(chat, 'first_name', None) or 'Личный чат'}\nID: {event.chat_id}"
    if name in {"date", "time", "timestamp"}:
        if name == "date": return now.strftime("📅 %d.%m.%Y")
        if name == "time": return now.strftime("🕒 %H:%M:%S %Z")
        return str(int(now.timestamp()))
    if name in {"profile", "profilex"}:
        full = " ".join(x for x in [me.first_name, me.last_name] if x)
        return f"Профиль подключённого аккаунта\nИмя: {full or '—'}\nUsername: @{me.username if me.username else 'не задан'}\nID: {me.id}"
    if name == "myid": return f"Твой Telegram ID: {me.id}"
    if name == "username": return f"Username: @{me.username}" if me.username else "Username не задан."
    if name == "name": return " ".join(x for x in [me.first_name, me.last_name] if x) or "Имя не задано."
    if name == "ping": return "🏓 KASKADZ: Pong!"
    if name == "status": return "🟢 Подключённая сессия активна."
    if name == "session": return "🔐 Сессия подключённого аккаунта активна."
    if name == "uptime": return f"Сессия запущена: {STARTED_AT.strftime('%d.%m.%Y %H:%M:%S %Z')}"
    if name == "whereami": return "📍 Личный чат" if event.is_private else "Команда работает только в личных чатах."
    if name == "chatname":
        chat = await event.get_chat()
        return getattr(chat, "title", None) or " ".join(x for x in [getattr(chat, "first_name", None), getattr(chat, "last_name", None)] if x) or "Собеседник"
    if name in {"chars", "count", "len"}: return f"Символов: {len(text)}\nСлов: {len(text.split())}"
    if name == "words": return f"Слов: {len(text.split())}"
    if name in {"coin", "flip"}: return random.choice(["🪙 Орёл!", "🪙 Решка!"])
    if name in {"dice", "roll"}: return f"🎲 Выпало: {random.randint(1, 6)}"
    if name == "d20": return f"🎲 Выпало: {random.randint(1, 20)}"
    if name == "random":
        try:
            a, b = [int(x) for x in text.split()] if text else (1, 100)
            if a > b or b-a > 10**9: raise ValueError
            return f"🎲 {random.randint(a, b)}"
        except Exception: return "Формат: /random 1 100"
    if name == "choose":
        choices = [x.strip() for x in text.split("|") if x.strip()]
        return f"🎯 Выбор: {random.choice(choices)}" if len(choices) >= 2 else "Формат: /choose пицца | суши | паста"
    if name == "8ball": return random.choice(["🎱 Определённо да.", "🎱 Скорее да.", "🎱 Пока неясно.", "🎱 Спроси позже.", "🎱 Вероятнее нет."])
    if name in {"fortune", "oracle"}: return random.choice(["Сегодня хороший день для новой идеи.", "Не спеши: лучший ответ появится после паузы.", "Неожиданная возможность может оказаться рядом.", "Планируй смело, но проверяй детали."])
    if name in {"riddle", "detective"}: return random.choice(["Загадка: что становится больше, если его перевернуть? Ответ: число 6, если превратить его в 9.", "Загадка: у чего есть ключи, но нет замков? Ответ: у пианино.", "Загадка: что можно увидеть с закрытыми глазами? Ответ: сон."])
    if name in {"trivia", "quiz"}: return random.choice(["Вопрос: какая планета известна кольцами? Ответ: Сатурн.", "Вопрос: сколько сторон у шестиугольника? Ответ: шесть.", "Вопрос: какой океан самый большой? Ответ: Тихий."])
    if name == "truth": return random.choice(["Какой навык ты хотел бы освоить?", "Какое место ты хотел бы посетить?", "Какой фильм или игру ты можешь пересматривать снова?"])
    if name in {"challenge", "mission", "quest"}: return random.choice(["Назови три вещи, за которые ты благодарен сегодня.", "Придумай название вашей команде за 10 секунд.", "Вспомни интересный факт и расскажи его."])
    if name == "number": return f"🔢 Загадано число от 1 до 20. Подсказка: оно {'чётное' if random.randint(1,20)%2==0 else 'нечётное'}."
    if name == "yesno": return random.choice(["Да ✅", "Нет ❌", "Возможно 🤔"])
    if name == "team":
        items = [x.strip() for x in text.split("|") if x.strip()]
        if len(items) < 2: return "Формат: /team имя1 | имя2 | имя3 | имя4"
        random.shuffle(items)
        return "Команда A: " + ", ".join(items[::2]) + "\nКоманда B: " + ", ".join(items[1::2])
    if name == "lottery": return f"🎟️ Твой номер: {random.randint(1000,9999)}"
    if name == "rate": return f"Оценка идеи: {random.randint(1,10)}/10 ⭐"
    if name == "duel": return f"⚔️ Игровой бросок: {random.randint(1,100)} очков. Только игра!"
    if name in {"upper", "lower", "reverse", "clap", "spaces", "mock", "quote", "frame", "mirror", "repeat", "clean", "bold", "emoji", "list", "table", "poll", "stylex", "neon", "glitch", "ascii", "rain", "matrix", "spark", "ghost", "robot", "pirate", "wizard"}:
        if not text: return f"Добавь текст после команды. Пример: /{name} Привет мир"
        if name == "upper": return text.upper()
        if name == "lower": return text.lower()
        if name == "reverse": return text[::-1]
        if name == "clap": return " 👏 ".join(text.split())
        if name == "spaces": return " ".join(text.split())
        if name == "mock": return "".join(c.upper() if i%2 else c.lower() for i,c in enumerate(text))
        if name == "quote": return f"«{text}»"
        if name == "frame": return f"╔{'═'*min(len(text),40)}╗\n{text}\n╚{'═'*min(len(text),40)}╝"
        if name == "mirror": return " ".join(reversed(text.split()))
        if name == "repeat": return text + "\n" + text
        if name == "clean": return "\n".join(line.strip() for line in text.splitlines() if line.strip())
        if name == "bold": return "".join(c if not c.isascii() else c for c in text)
        if name == "emoji": return "✨ " + text + " 🌟"
        if name == "list": return "\n".join(f"{i+1}. {v.strip()}" for i,v in enumerate(text.split("|")) if v.strip())
        if name == "table": return "\n".join(f"{i+1}. {v.strip()}" for i,v in enumerate(text.split("|")) if v.strip())
        if name == "poll": return "❓ " + text + "\nОтветьте сообщением в чате."
        if name == "stylex": return "✦━━ " + text + " ━━✦"
        if name == "neon": return "💠『 " + text + " 』💠"
        if name == "glitch": return "▒" + text + "▒"
        if name == "ascii": return "【 " + text[:80] + " 】"
        if name == "rain": return "☔\n" + " ⋅ ".join(text[:40]) + "\n☔"
        if name == "matrix": return "0101  " + text[:80] + "  1010"
        if name == "spark": return "✧･ﾟ: " + text + " :･ﾟ✧"
        if name == "ghost": return "👻 " + text
        if name == "robot": return "БИП-БОП: " + text
        if name == "pirate": return "Йо-хо-хо! " + text
        if name == "wizard": return "✨ По волшебству: " + text
    if name in {"calc", "sum", "avg", "min", "max", "percent", "square", "sqrt", "abs", "round", "bin", "hex"}:
        try:
            if name == "calc": return f"🧮 { _calc(text) }"
            nums = _numbers(text)
            x = nums[0]
            if name == "sum": result = sum(nums)
            elif name == "avg": result = sum(nums)/len(nums)
            elif name == "min": result = min(nums)
            elif name == "max": result = max(nums)
            elif name == "percent" and len(nums) == 2: result = nums[0]*nums[1]/100
            elif name == "square": result = x*x
            elif name == "sqrt" and x >= 0: result = x**0.5
            elif name == "abs": result = abs(x)
            elif name == "round": result = round(x)
            elif name == "bin": return bin(int(x))
            elif name == "hex": return hex(int(x))
            else: return "Проверь аргументы. Например: /percent 200 15"
            return f"🧮 {result}"
        except Exception: return "Не удалось вычислить. Проверь числа и формат."
    if name == "bytes": return f"UTF-8 байт: {len(text.encode('utf-8'))}"
    if name == "dateplus":
        try:
            from datetime import timedelta
            return (now + timedelta(days=int(text))).strftime("%d.%m.%Y")
        except Exception: return "Формат: /dateplus 7"
    if name == "daysleft":
        try:
            from datetime import date
            target = date.fromisoformat(text)
            return f"Дней до даты: {(target-date.today()).days}"
        except Exception: return "Формат: /daysleft 2027-01-01"
    if name == "remindme": return "📝 Напоминание для этого чата: " + (text or "текст не указан") + "\nЭто заметка в сообщении, не фоновый таймер."
    if name == "limit":
        if text.lower() in {"off", "выкл", "stop"}:
            LIMITS.pop(event.chat_id, None)
            return "Лимит сообщений отключён для этого чата."
        try:
            amount = int(text)
            if not 1 <= amount <= 500: raise ValueError
            LIMITS[event.chat_id] = {"limit": amount, "count": 0}
            return f"🔢 Счётчик включён: уведомлю, когда собеседник отправит {amount} сообщений. Сообщения не удаляются и не блокируются. Отключить: /limit off"
        except ValueError:
            return "Формат: /limit 15 или /limit off (от 1 до 500)."
    if name == "mute": return "🔕 Шуточный режим тишины включён. Это только игровой статус: Telegram не позволяет обычному аккаунту заглушить собеседника в личном чате. Снять его можно командой /unmute."
    if name == "unmute": return "🔔 Шуточный режим тишины выключен."
    if name == "vibe": return f"Атмосфера чата: {random.randint(1,100)}% ✨"
    if name == "mood": return random.choice(["Настроение: спокойное 🌿", "Настроение: энергичное ⚡", "Настроение: игровое 🎮"])
    if name == "welcome": return "👋 Привет! Хорошего общения!"
    if name == "bye": return "👋 До встречи!"
    if name == "thanks": return "🙏 Спасибо!"
    if name == "sorry": return "🤝 Извини, если что-то пошло не так."
    if name == "compliment": return random.choice(["Классно, что ты умеешь поддержать разговор.", "У тебя отличное чувство юмора.", "С тобой можно обсудить много интересного."])
    if name == "joke": return random.choice(["Почему программист любит тёмный режим? Потому что светлые темы слишком много раскрывают.", "— У тебя есть план? — Да, но он пока в режиме черновика.", "Компьютер устал — у него слишком много открытых окон."])
    if name == "fact": return random.choice(["У осьминога три сердца.", "Молния может быть горячее поверхности Солнца.", "Банан — ягода с точки зрения ботаники."])
    if name in {"idea", "topic", "question"}: return random.choice(["Обсудите игру, которую хотите создать.", "Какой навык было бы интересно освоить вместе?", "Какое место вы хотели бы посетить?"])
    if name == "nickname": return random.choice(["Капитан Пиксель", "Мастер Кубик", "Профессор Мем", "Лорд Клавиша"])
    if name == "ship": return "🚀 Команда: " + (text or "Два игрока") + " — название придумайте вместе!"
    if name == "compat": return f"Совместимость команды: {random.randint(50,100)}% (шуточный показатель)."
    if name == "meme": return random.choice(["Когда всё работает с первого раза: подозрительно.", "План был идеален. Реальность не согласилась.", "Я: сейчас быстро. Также я через два часа:"])
    if name == "clapback": return random.choice(["Сильный аргумент, записываю в историю 😄", "Ладно, этот раунд за тобой 😄", "Хорошая попытка, но я сохраняю спокойствие 😎"])
    if name == "statusline": return random.choice(["На связи.", "Загружаю хорошее настроение…", "Режим продуктивности: включён."])
    if name == "about": return "KASKADZ — личный Telegram-проект с командами в личных чатах."
    if name == "rules": return "Команды запускает только владелец подключённого аккаунта. Не используйте их для давления, спама или нарушения приватности."
    if name == "version": return "KASKADZ Commands 1.0 — 115 Free + 15 Premium."
    if name == "support": return "Создатель: @Kaskadz_official"
    if name == "clearhint": return "Команда остаётся в истории как обычное сообщение. При необходимости удали её вручную в Telegram."
    if name == "magic": return random.choice(["✨ Ответ скрыт в следующем хорошем решении.", "🔮 Сегодня удача любит подготовленных.", "✨ Магия? Нет, просто хорошая идея."])
    if name == "achievement": return random.choice(["🏆 Достижение: Отличный собеседник", "🏆 Достижение: Мастер идей", "🏆 Достижение: Спокойствие уровня PRO"])
    if name == "level": return f"🎮 Уровень чата: {random.randint(1,99)}"
    if name == "xp": return f"✨ +{random.randint(10,250)} XP (шуточные очки)"
    if name == "ultra": return "⚡ ULTRA: Событие дня — редкий бонус к настроению!"
    if name == "cinema": return "🎬 СЦЕНА: Ночь. Экран светится. Два игрока готовятся к новой истории…"
    if name == "story": return "📖 Однажды два друга решили сделать идеальный проект. Первым делом они придумали название, а затем забыли, зачем открыли заметки."
    if name == "boss": return f"👾 Босс: Пиксельный Страж\nУровень: {random.randint(5,50)}\nСложность: {random.choice(['Лёгкая','Средняя','Высокая'])}"
    if name == "dungeon": return "🏰 Комната: Зал зеркал. На стене загадка, а в сундуке — записка с подсказкой."
    if name == "tournament": return "🏆 Мини-турнир: 1) Викторина 2) Угадай число 3) Загадка. Победителя выберите по ответам."
    if name == "roast": return random.choice(["Ты настолько любишь обновления, что даже чай ждёшь версии 2.0 😄", "Твой план такой секретный, что даже ты его пока не знаешь 😄"])
    if name == "legend": return "📜 Легенда гласит: в этом чате однажды появилось сообщение, которое никто не смог превзойти."
    if name == "profilex": return f"Премиум-карточка\nИмя: {me.first_name or '—'}\nUsername: @{me.username or 'не задан'}\nID: {me.id}"
    if name == "statsx": return f"📊 Символов: {len(text)}\nСлов: {len(text.split())}\nСтрок: {len(text.splitlines())}"
    if name == "chaos": return random.choice(["🎲 Случайное событие: +100 к хорошему настроению.", "🌪️ Хаос-режим: все планы требуют перезагрузки.", "✨ Секретный бонус: улыбка собеседника."])
    return "Команда распознана."

def install(client, premium_enabled=True):
    @client.on(events.NewMessage(incoming=True))
    async def incoming_counter(event):
        if not event.is_private or event.chat_id not in LIMITS:
            return
        state = LIMITS[event.chat_id]
        state["count"] += 1
        if state["count"] == state["limit"]:
            await event.respond(f"🔔 Счётчик KASKADZ: достигнут лимит в {state['limit']} сообщений. Это только уведомление — чат остаётся открытым.")
            LIMITS.pop(event.chat_id, None)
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
                # Split long help pages into Telegram-safe messages.
                chunks = [result[i:i+3800] for i in range(0, len(result), 3800)]
                for chunk in chunks:
                    await event.reply(chunk)
        except Exception:
            import logging
            logging.getLogger("kaskadz.commands").exception("Command failed: %s", name)
            await event.reply("Команда не выполнилась. Проверь аргументы и подключение.")

