# Blackjack Strategy Bot

Telegram-бот, подсказывающий ход по базовой стратегии блэкджека (6-8 колод, S17, DAS).

## Команды

- `/start` — приветствие + инструкция
- `/strategy [карты] [карта_дилера]` — подсказать ход
  - Пример: `/strategy A,7 5`
  - Пример: `/strategy 10 6 8`

Можно просто писать сообщение вида `A,7 5` — бот сам поймёт.

## Быстрый деплой на Render

1. Залей код на GitHub (или просто через Render Dashboard → Blueprint)
2. Создай бота в [@BotFather](https://t.me/BotFather), получи токен
3. На [Render.com](https://render.com) → New → Web Service
   - Подключи репозиторий
   - Runtime: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python bot.py`
   - Добавь переменную окружения: `BOT_TOKEN = твой_токен` (секретная)
4. Готово. Render даст URL, бот запустится.

## Или Railway

1. [Railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Add переменную `BOT_TOKEN`
3. Start Command: `python bot.py`

## Или локально через Termux (Android)

```bash
pkg install python git
git clone <repo>
cd blackjack_bot
pip install -r requirements.txt
BOT_TOKEN=токен python bot.py
```

Не забудь установить переменную `BOT_TOKEN` в самом боте (сейчас там заглушка `YOUR_BOT_TOKEN_HERE`).