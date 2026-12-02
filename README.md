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

## Команды в личных чатах

После подключения личного аккаунта команды начинаются с `/` и вводятся владельцем
непосредственно в личном чате. Подключённый аккаунт отвечает на команду в этом же чате,
поэтому ответ виден участникам переписки. Команды в группах не обрабатываются.

- 59 бесплатных команд: `/help` или `/free`
- 15 команд в разделе «ПРЕМИУМ-КОМАНДЫ» — сейчас они полностью бесплатны: `/premium`.
- Оплаты, подписки и проверок Premium нет.

Важно: Telegram не позволяет обычному пользовательскому аккаунту заглушить собеседника
в личной переписке. `/mute` и `/unmute` остаются шуточным статусом. Команда `/limit 15`
считает входящие сообщения в выбранном личном чате и один раз отправляет уведомление
после 15-го сообщения. Она не удаляет сообщения и не блокирует собеседника. Счётчик
работает только до перезапуска программы и не сохраняет текст сообщений.

Все 130 команд, включая 15 из раздела «ПРЕМИУМ-КОМАНДЫ», сейчас бесплатны.
Команды запускает только владелец подключённой сессии.


## Игры с другом
После подключения своего аккаунта в личном чате доступны `/quiz`, `/guess`, `/rps`, `/vote`, `/truth`, `/challenge`, `/troll` и другие команды. Игры ждут ответ собеседника до 10 минут. `/cancelgame` останавливает игру. Троллинг здесь только шуточный: команды не мутят людей, не удаляют сообщения и не меняют настройки чужого аккаунта.
