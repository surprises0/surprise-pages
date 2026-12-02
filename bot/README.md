# Surprises Telegram Bot

Bot: @surprises0_bot

## Run locally
```
export TELEGRAM_BOT_TOKEN="YOUR_TOKEN"
python3 bot/surprises_bot.py
```

## Run on Render (free, stays online)
1. Create account on render.com (free, no card needed for the free plan).
2. New > Background Worker > connect GitHub repo surprises0/surprise-pages.
3. Start command: `python bot/surprises_bot.py`
4. Add Environment Variable: `TELEGRAM_BOT_TOKEN` = token from BotFather.
5. Deploy. The bot will keep polling Telegram.

Orders are saved by the bot while it runs; on Render the orders file is
ephemeral, so orders should be forwarded to the owner as they arrive.
