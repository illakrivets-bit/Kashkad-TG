import asyncio
import logging
import os
from io import BytesIO
from pathlib import Path

import qrcode
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from dotenv import load_dotenv
from telethon import TelegramClient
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

def menu(connected=False):
    rows = [
        [InlineKeyboardButton(text="Информация", callback_data="info")],
        [InlineKeyboardButton(text="Команды", callback_data="commands")],
        [InlineKeyboardButton(text="О создателе", callback_data="creator")],
        [InlineKeyboardButton(text="Подключить аккаунт", callback_data="connect")],
    ]
    if connected:
        rows.append([InlineKeyboardButton(text="Отключить аккаунт", callback_data="disconnect")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def back():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Назад", callback_data="home")]])

def is_connected():
    return client is not None and client.is_connected()

@dp.message(CommandStart())
async def start(message: Message):
    if message.from_user.id != OWNER_ID:
        await message.answer("Доступ закрыт.")
        return
    await message.answer("<b>KASKADZ</b>\nПанель управления Telegram.", reply_markup=menu(is_connected()), parse_mode="HTML")

@dp.callback_query()
async def handle(c: CallbackQuery):
    global connecting, client
    if c.from_user.id != OWNER_ID:
        await c.answer("Доступ закрыт.", show_alert=True)
        return
    action = c.data
    if action == "home":
        await c.message.edit_text("<b>KASKADZ</b>\nПанель управления Telegram.", reply_markup=menu(is_connected()), parse_mode="HTML")
    elif action == "info":
        await c.message.edit_text("KASKADZ — личная панель подключения собственного Telegram-аккаунта через QR.", reply_markup=back())
    elif action == "commands":
        await c.message.edit_text("/start — открыть меню\nПодключение и отключение доступны кнопками.", reply_markup=back())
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
            await c.message.edit_text("Аккаунт отключён, сессия отозвана.", reply_markup=menu())
        except Exception:
            log.exception("Disconnect failed")
            await c.message.answer("Не удалось отключить автоматически. Отзови сеанс в Telegram → Настройки → Устройства.")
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
            await bot.send_message(chat_id, "Аккаунт уже авторизован.", reply_markup=menu(True))
            return
        qr_login = await temp.qr_login()
        image = qrcode.make(qr_login.url)
        data = BytesIO()
        image.save(data, format="PNG")
        sent = await bot.send_photo(
            chat_id,
            BufferedInputFile(data.getvalue(), filename="kaskadz-qr.png"),
            caption="Telegram → Настройки → Устройства → Подключить устройство. Отсканируй QR в официальном приложении. Не пересылай его. Код действует до 2 минут.",
        )
        qr_message_id = sent.message_id
        try:
            await qr_login.wait(timeout=120)
        except asyncio.TimeoutError:
            await bot.send_message(chat_id, "QR-код истёк. Начни подключение заново.", reply_markup=menu())
            await temp.disconnect()
            path.with_suffix(".session").unlink(missing_ok=True)
            return
        except SessionPasswordNeededError:
            await bot.send_message(chat_id, "Нужна дополнительная проверка. Я не запрашиваю пароль в чате. Подключение остановлено; проверь Telegram → Настройки → Устройства.", reply_markup=menu())
            await temp.disconnect()
            path.with_suffix(".session").unlink(missing_ok=True)
            return
        client = temp
        me = await client.get_me()
        name = f"@{me.username}" if me.username else str(me.id)
        await bot.send_message(chat_id, f"Аккаунт подключён: <b>{name}</b>\nСеанс активен, пока ты не отключишь его здесь или в Telegram → Устройства.", reply_markup=menu(True), parse_mode="HTML")
    except Exception:
        log.exception("QR login failed")
        if temp.is_connected():
            await temp.disconnect()
        await bot.send_message(chat_id, "Не удалось подключить аккаунт. Проверь настройки и попробуй снова.", reply_markup=menu())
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
        else:
            await temp.disconnect()
    except Exception:
        log.exception("Session restore failed")

async def main():
    await restore()
    try:
        await dp.start_polling(bot)
    finally:
        if is_connected():
            await client.disconnect()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
