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
4. Get your numeric Telegram ID (for example, from @userinfobot). Copy .env.example to .env and fill all four values. Use the numeric ID belonging to the @Kaskadz_official account for OWNER_TELEGRAM_ID. Access is checked by numeric ID because usernames can change.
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

Игра ждёт ответ до 10 минут. Одновременно в одном личном чате работает одна игра. Активная игра сохраняется в SQLite и восстанавливается после перезапуска. История сообщений не сохраняется.

Команды не мутят собеседника, не удаляют его сообщения, не рассылают массовые сообщения и не меняют настройки чужого аккаунта. Друг может участвовать ответами, но запуск команд остаётся за владельцем подключённого аккаунта.


## Local or server deployment with Docker

1. Copy `.env.example` to `.env`.
2. Fill in `BOT_TOKEN`, `API_ID`, `API_HASH` and the numeric `OWNER_TELEGRAM_ID`.
3. Run `docker compose up -d --build`.
4. View logs with `docker compose logs -f kaskadz`.
5. Stop with `docker compose down`.

Docker Compose keeps the Telethon session in a named persistent volume and restarts the container after a process or host restart. Back up that volume securely. The session is sensitive account access: do not upload it to GitHub or share it.

## Automated checks

GitHub Actions runs Python compilation and the unit tests on pushes and pull requests to `main`. The checks do not replace a live Telegram test with the bot and the owner's own account.


### Persistent game state

Active game metadata (game type, answer/options, attempts and expiry time) is stored in `data/kaskadz.sqlite3`. Message history is not stored. When using Docker Compose, the database is kept in the persistent `kaskadz_data` volume.
