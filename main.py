import ast
import asyncio
import logging
import operator
import os
from datetime import datetime
from io import BytesIO
from pathlib import Path

import qrcode
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from dotenv import load_dotenv
from telethon import TelegramClient
from user_commands import FREE, PREMIUM, install as install_user_commands
from telethon.errors import SessionPasswordNeededError

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
API_ID = os.getenv("API_ID", "").strip()
API_HASH = os.getenv("API_HASH", "").strip()
OWNER_ID = os.getenv("OWNER_TELEGRAM_ID", "").strip()

if not BOT_TOKEN or not API_ID.isdigit() or not API_HASH or not OWNER_ID.isdigit():
    raise SystemExit("Fill BOT_TOKEN, API_ID, API_HASH and OWNER_TELEGRAM_ID in .env")

OWNER_ID = int(OWNER_ID)
SESSIONS = Path("sessions")
SESSIONS.mkdir(mode=0o700, parents=True, exist_ok=True)

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("kaskadz")
bot = Bot(BOT_TOKEN)
dp = Dispatcher()
client = None
connecting = False

# Safe arithmetic parser: no eval(), imports, variables, or function calls.
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate(expression: str):
    if len(expression) > 80:
        raise ValueError("Слишком длинное выражение.")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Слишком большая степень.")
            result = OPERATORS[type(node.op)](left, right)
            if abs(result) > 10**30:
                raise ValueError("Слишком большое число.")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](visit(node.operand))
        raise ValueError("Разрешены только числа и действия +, -, *, /, //, %, ** и скобки.")

    return visit(ast.parse(expression, mode="eval"))


def is_connected():
    return client is not None and client.is_connected()


def menu(connected=False):
    rows = [
        [InlineKeyboardButton(text="Информация", callback_data="info")],
        [InlineKeyboardButton(text="Команды", callback_data="commands")],
        [InlineKeyboardButton(text="ДОПОЛНИТЕЛЬНЫЕ ИГРЫ", callback_data="premium_commands")],
        [InlineKeyboardButton(text="О создателе", callback_data="creator")],
        [InlineKeyboardButton(text="Подключить аккаунт", callback_data="connect")],
    ]
    if connected:
        rows.append([InlineKeyboardButton(text="Отключить аккаунт", callback_data="disconnect")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Назад", callback_data="home")]]
    )


async def owner_only(message: Message) -> bool:
    if message.from_user and message.from_user.id == OWNER_ID:
        return True
    await message.answer("Доступ закрыт.")
    return False


@dp.message(CommandStart())
async def start(message: Message):
    if not await owner_only(message):
        return
    await message.answer(
        "<b>KASKADZ</b>\nПанель управления Telegram.",
        reply_markup=menu(is_connected()),
        parse_mode="HTML",
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    if not await owner_only(message):
        return
    await message.answer(
        "<b>Команды KASKADZ</b>\n\n"
        "/start — открыть главное меню\n"
        "/help — список команд\n"
        "/status — статус подключения\n"
        "/ping — проверить отклик бота\n"
        "/id — ID этого чата\n"
        "/time — время сервера\n"
        "/calc выражение — калькулятор\n"
        "/profile — информация о подключённом аккаунте\n"
        "/info — информация о KASKADZ\n\n"
        "После подключения аккаунта доступны игры с другом: /quiz, /guess, /rps, /vote, /truth, /challenge, /troll.\n"
        "Полный список команд: /help в личном чате с другом.",
        parse_mode="HTML",
    )


@dp.message(Command("info"))
async def info_command(message: Message):
    if not await owner_only(message):
        return
    await message.answer(
        "KASKADZ — игры, викторины и безобидные розыгрыши с другом через подключённый аккаунт.\n"
        "Создатель: @Kaskadz_official"
    )


@dp.message(Command("status"))
async def status_command(message: Message):
    if not await owner_only(message):
        return
    state = "Подключён" if is_connected() else "Не подключён"
    await message.answer(f"Статус KASKADZ: работает\nАккаунт: {state}")


@dp.message(Command("ping"))
async def ping_command(message: Message):
    if not await owner_only(message):
        return
    await message.answer("Pong! KASKADZ на связи.")


@dp.message(Command("id"))
async def id_command(message: Message):
    if not await owner_only(message):
        return
    await message.answer(f"ID этого чата: <code>{message.chat.id}</code>", parse_mode="HTML")


@dp.message(Command("time"))
async def time_command(message: Message):
    if not await owner_only(message):
        return
    now = datetime.now().astimezone()
    await message.answer(f"Время сервера: {now.strftime('%d.%m.%Y %H:%M:%S %Z')}")


@dp.message(Command("calc"))
async def calc_command(message: Message):
    if not await owner_only(message):
        return
    expression = (message.text or "").partition(" ")[2].strip()
    if not expression:
        await message.answer("Пример: /calc 12 * (4 + 2)")
        return
    try:
        result = calculate(expression)
        await message.answer(f"<code>{result}</code>", parse_mode="HTML")
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
        await message.answer("Не получилось вычислить. Используй числа, скобки и + - * / // % **.")


@dp.message(Command("profile"))
async def profile_command(message: Message):
    if not await owner_only(message):
        return
    if not is_connected():
        await message.answer("Сначала подключи аккаунт через кнопку «Подключить аккаунт».")
        return
    try:
        me = await client.get_me()
        username = f"@{me.username}" if me.username else "не задан"
        full_name = " ".join(x for x in [me.first_name, me.last_name] if x) or "не указано"
        await message.answer(
            f"<b>Подключённый аккаунт</b>\n"
            f"Имя: {full_name}\n"
            f"Username: {username}\n"
            f"ID: <code>{me.id}</code>",
            parse_mode="HTML",
        )
    except Exception:
        log.exception("Could not read connected profile")
        await message.answer("Не удалось получить профиль. Проверь подключение.")


@dp.callback_query()
async def handle(c: CallbackQuery):
    global connecting, client
    if c.from_user.id != OWNER_ID:
        await c.answer("Доступ закрыт.", show_alert=True)
        return

    action = c.data
    if action == "home":
        await c.message.edit_text(
            "<b>KASKADZ</b>\nПанель управления Telegram.",
            reply_markup=menu(is_connected()),
            parse_mode="HTML",
        )
    elif action == "info":
        await c.message.edit_text(
            "KASKADZ — игры, викторины и дружеские розыгрыши с подключённого аккаунта.",
            reply_markup=back(),
        )
    elif action == "commands":
        await c.message.edit_text(
            "/start — главное меню\n/help — список команд\n/status — статус\n"
            "/ping — проверка отклика\n/id — ID чата\n/time — время\n"
            "/calc — калькулятор\n/profile — подключённый аккаунт\n/info — о боте\n\n"
            "Игры с другом: /quiz, /guess, /rps, /vote, /truth, /challenge, /troll.\n"
            "Полный список: /help в личном чате после подключения аккаунта.\n"
            "Дополнительные игры: кнопка в меню.",
            reply_markup=back(),
        )
    elif action == "premium_commands":
        lines = [f"ДОПОЛНИТЕЛЬНЫЕ ИГРЫ ({len(PREMIUM)})"]
        lines.extend(f"/{name} — {description}" for name, description in PREMIUM.items())
        lines.append("Все команды сейчас бесплатные. Оплаты и подписок нет.")
        await c.message.edit_text("\n".join(lines), reply_markup=back())
    elif action == "creator":
        await c.message.edit_text("Создатель: @Kaskadz_official", reply_markup=back())
    elif action == "connect":
        if is_connected():
            await c.answer("Аккаунт уже подключён.", show_alert=True)
            return
        await c.message.edit_text(
            "<b>Важно перед подключением</b>\n\n"
            "Сессия получает широкий доступ к аккаунту и будет храниться на сервере, "
            "где запущен KASKADZ. Оператор сервера потенциально может использовать этот доступ. "
            "Продолжай только на устройстве/сервере, которому доверяешь.\n\n"
            "QR-код — секретный временный ключ. Не пересылай его. Бот не запрашивает "
            "коды входа или пароль двухэтапной проверки. Подключай только свой аккаунт.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Согласен", callback_data="consent")],
                [InlineKeyboardButton(text="Отмена", callback_data="home")],
            ]),
            parse_mode="HTML",
        )
    elif action == "consent":
        if connecting:
            await c.answer("Подключение уже выполняется.", show_alert=True)
            return
        if is_connected():
            await c.answer("Аккаунт уже подключён.", show_alert=True)
            return
        connecting = True
        await c.answer()
        asyncio.create_task(connect_account(c.message.chat.id))
        return
    elif action == "disconnect":
        if not is_connected():
            await c.answer("Аккаунт не подключён.", show_alert=True)
            return
        try:
            await client.log_out()
            await client.disconnect()
            client = None
            (SESSIONS / "owner.session").unlink(missing_ok=True)
            (SESSIONS / "owner.session-journal").unlink(missing_ok=True)
            await c.message.edit_text(
                "Аккаунт отключён, сессия отозвана.",
                reply_markup=menu(),
            )
        except Exception:
            log.exception("Disconnect failed")
            await c.message.answer(
                "Не удалось отключить автоматически. Отзови сеанс в Telegram → Настройки → Устройства."
            )
    else:
        await c.answer("Неизвестное действие.", show_alert=True)
        return
    await c.answer()


async def connect_account(chat_id):
    global client, connecting
    path = SESSIONS / "owner"
    temp = TelegramClient(str(path), int(API_ID), API_HASH)
    qr_message_id = None
    try:
        await temp.connect()
        if await temp.is_user_authorized():
            client = temp
            install_user_commands(client, premium_enabled=True)
            await bot.send_message(chat_id, "Аккаунт уже авторизован. Команды / доступны в личных чатах.", reply_markup=menu(True))
            return
        qr_login = await temp.qr_login()
        image = qrcode.make(qr_login.url)
        data = BytesIO()
        image.save(data, format="PNG")
        sent = await bot.send_photo(
            chat_id,
            BufferedInputFile(data.getvalue(), filename="kaskadz-qr.png"),
            caption=(
                "Telegram → Настройки → Устройства → Подключить устройство. "
                "Отсканируй QR в официальном приложении. Не пересылай его. Код действует до 2 минут."
            ),
        )
        qr_message_id = sent.message_id
        try:
            await qr_login.wait(timeout=120)
        except asyncio.TimeoutError:
            await bot.send_message(
                chat_id,
                "QR-код истёк. Начни подключение заново.",
                reply_markup=menu(),
            )
            await temp.disconnect()
            path.with_suffix(".session").unlink(missing_ok=True)
            return
        except SessionPasswordNeededError:
            await bot.send_message(
                chat_id,
                "Нужна дополнительная проверка. Я не запрашиваю пароль в чате. "
                "Подключение остановлено; проверь Telegram → Настройки → Устройства.",
                reply_markup=menu(),
            )
            await temp.disconnect()
            path.with_suffix(".session").unlink(missing_ok=True)
            return
        client = temp
        install_user_commands(client, premium_enabled=True)
        me = await client.get_me()
        name = f"@{me.username}" if me.username else str(me.id)
        await bot.send_message(
            chat_id,
            f"Аккаунт подключён: <b>{name}</b>\n"
            "Сеанс активен, пока ты не отключишь его здесь или в Telegram → Устройства.",
            reply_markup=menu(True),
            parse_mode="HTML",
        )
    except Exception:
        log.exception("QR login failed")
        if temp.is_connected():
            await temp.disconnect()
        await bot.send_message(
            chat_id,
            "Не удалось подключить аккаунт. Проверь настройки и попробуй снова.",
            reply_markup=menu(),
        )
    finally:
        if qr_message_id:
            try:
                await bot.delete_message(chat_id, qr_message_id)
            except Exception:
                pass
        connecting = False


async def restore():
    global client
    temp = TelegramClient(str(SESSIONS / "owner"), int(API_ID), API_HASH)
    try:
        await temp.connect()
        if await temp.is_user_authorized():
            client = temp
            install_user_commands(client, premium_enabled=True)
        else:
            await temp.disconnect()
    except Exception:
        log.exception("Session restore failed")


async def main():
    await restore()
    await bot.set_my_name("KASKADZ")
    await bot.set_my_short_description("Игры, викторины и дружеские розыгрыши с KASKADZ.")
    await bot.set_my_description("KASKADZ — дружеские игры, викторины и безобидные розыгрыши в личных Telegram-чатах. Подключи свой аккаунт и играй с другом.")
    await bot.set_my_commands([
        BotCommand(command="start", description="Открыть главное меню"),
        BotCommand(command="help", description="Список команд"),
        BotCommand(command="status", description="Статус подключения"),
        BotCommand(command="ping", description="Проверить отклик"),
        BotCommand(command="id", description="ID этого чата"),
        BotCommand(command="time", description="Текущее время"),
        BotCommand(command="calc", description="Калькулятор"),
        BotCommand(command="profile", description="Мой подключённый аккаунт"),
        BotCommand(command="info", description="Информация о KASKADZ"),
    ])
    try:
        await dp.start_polling(bot)
    finally:
        if is_connected():
            await client.disconnect()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
