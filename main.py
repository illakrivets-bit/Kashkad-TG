import ast
import asyncio
import operator
import os
from datetime import datetime

from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError

load_dotenv()

API_ID = os.getenv("API_ID", "").strip()
API_HASH = os.getenv("API_HASH", "").strip()
SESSION_NAME = "kaskadz_session"

if not API_ID.isdigit() or not API_HASH:
    raise SystemExit("Set API_ID and API_HASH in your local .env file first.")

client = TelegramClient(SESSION_NAME, int(API_ID), API_HASH)


async def login():
    if await client.is_user_authorized():
        return

    print("\nKASKADZ login")
    print("1 — QR code")
    print("2 — phone number")
    choice = input("Choose login method: ").strip()

    try:
        if choice == "1":
            qr = await client.qr_login()
            print("\nScan this QR link in Telegram > Settings > Devices > Link Desktop Device:")
            print(qr.url)
            print("Keep this window open until login finishes.")
            await qr.wait()
        elif choice == "2":
            phone = input("Phone number with country code: ").strip()
            sent = await client.send_code_request(phone)
            code = input("Telegram login code: ").strip().replace(" ", "")
            try:
                await client.sign_in(phone=phone, code=code, phone_code_hash=sent.phone_code_hash)
            except SessionPasswordNeededError:
                password = input("Two-step verification password: ")
                await client.sign_in(password=password)
        else:
            raise SystemExit("Unknown option.")
    except SessionPasswordNeededError:
        password = input("Two-step verification password: ")
        await client.sign_in(password=password)


# A small arithmetic parser: no eval(), variables, imports, or function calls.
_ALLOWED_OPERATORS = {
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


def safe_calculate(expression: str):
    if len(expression) > 100:
        raise ValueError("Expression is too long.")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large.")
            result = _ALLOWED_OPERATORS[type(node.op)](left, right)
            if abs(result) > 10**100:
                raise ValueError("Result is too large.")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[type(node.op)](visit(node.operand))
        raise ValueError("Only basic arithmetic is allowed.")

    return visit(ast.parse(expression, mode="eval"))


HELP = """KASKADZ — commands

.help — show commands
.id — show this chat ID
.info — show basic chat information
.time — show local device time
.calc 12 * (4 + 2) — calculate
.status — show connection status

Commands work only when you send them yourself in a private chat.
"""


@client.on(events.NewMessage(outgoing=True))
async def command_handler(event):
    if not event.is_private:
        return

    message = (event.raw_text or "").strip()
    if not message.startswith("."):
        return

    command, _, argument = message.partition(" ")
    command = command.lower()

    try:
        if command == ".help":
            await event.reply(HELP)
        elif command == ".id":
            await event.reply(f"Chat ID: {event.chat_id}")
        elif command == ".info":
            chat = await event.get_chat()
            title = (
                getattr(chat, "first_name", None)
                or getattr(chat, "title", None)
                or getattr(chat, "username", None)
                or "Private chat"
            )
            username = getattr(chat, "username", None)
            await event.reply(
                f"Name: {title}\n"
                f"Username: @{username}" if username else f"Name: {title}\nUsername: not set"
            )
        elif command == ".time":
            await event.reply(f"Device time: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}")
        elif command == ".calc":
            if not argument.strip():
                await event.reply("Usage: .calc 12 * (4 + 2)")
            else:
                await event.reply(f"Result: {safe_calculate(argument.strip())}")
        elif command == ".status":
            me = await client.get_me()
            label = f"@{me.username}" if me.username else (me.first_name or "Account")
            await event.reply(f"KASKADZ is connected.\nAccount: {label}\nUser ID: {me.id}")
    except Exception as exc:
        await event.reply(f"Error: {type(exc).__name__}: {exc}")


async def main():
    await client.connect()
    await login()
    me = await client.get_me()
    print(f"\nKASKADZ connected as {me.first_name or me.id}.")
    print("Open Telegram and send .help in a private chat to yourself.")
    print("Press Ctrl+C to stop.")
    await client.run_until_disconnected()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nKASKADZ stopped.")
