# KASKADZ

Private Telegram bot panel for linking your own Telegram account through QR login.

## Features
- Main menu: Information, Commands, About the Creator, Connect Account.
- QR authorization through Telethon.
- Owner-only access using OWNER_TELEGRAM_ID.
- Session is stored locally and restored after a restart.
- Disconnect logs out the Telegram session and removes the local file.
- QR image is deleted from the bot chat after the login attempt.

## Setup
1. Install Python 3.11+.
2. Create a bot with [@BotFather](https://t.me/BotFather).
3. Get API_ID and API_HASH from [my.telegram.org](https://my.telegram.org).
4. Copy .env.example to .env and fill all four values.
5. Install packages: `python -m pip install -r requirements.txt`.
6. Start: `python main.py`.

## Security
A linked Telegram session has broad access to the account. The session file is stored on the machine running the bot. Only run this on a device/server you control and trust. Never publish .env or anything in sessions/. Never share login codes, passwords, or QR codes. You can revoke access in Telegram → Settings → Devices.

This is an early owner-only prototype, not a public account-linking service.

Creator: [@Kaskadz_official](https://t.me/Kaskadz_official)

## Команды и игры в личных чатах

После подключения своего аккаунта владелец вводит команды в личном чате с другом. KASKADZ отвечает в том же чате. Входящие ответы друга могут продолжать активную мини-игру.

- 59 основных команд: `/help` или `/free`
- 15 дополнительных игровых команд: `/premium`
- Оплаты и подписки пока нет — дополнительные команды тоже доступны бесплатно.

### Интерактивные команды
- `/quiz` — викторина с проверкой ответа.
- `/guess` — друг угадывает число от 1 до 20.
- `/rps` — камень, ножницы, бумага.
- `/vote вариант 1 | вариант 2` — мини-голосование.
- `/riddle` — загадка с проверкой ответа.
- `/truth` и `/challenge` — вопрос или задание другу.
- `/duel`, `/bossfight`, `/treasure` — игровые раунды.
- `/troll` и `/fakeupdate` — только безобидные шуточные сообщения.
- `/cancelgame` — остановить активную игру.

Игра ждёт ответ до 10 минут. Одновременно в одном личном чате работает одна игра. Состояние игры хранится в памяти и сбрасывается после перезапуска программы.

Команды не мутят собеседника, не удаляют его сообщения, не рассылают массовые сообщения и не меняют настройки чужого аккаунта. Друг может участвовать ответами, но запуск команд остаётся за владельцем подключённого аккаунта.


После подключения своего аккаунта в личном чате доступны `/quiz`, `/guess`, `/rps`, `/vote`, `/truth`, `/challenge`, `/troll` и другие команды. Игры ждут ответ собеседника до 10 минут. `/cancelgame` останавливает игру. Троллинг здесь только шуточный: команды не мутят людей, не удаляют сообщения и не меняют настройки чужого аккаунта.
