# Telegram Auto-Poster Bot

This repository contains the Telegram bot prepared for deployment on Railway.

## Required environment variables

Set the following variables in Railway. Do not commit them to GitHub:

| Variable | Description |
|---|---|
| `BOT_TOKEN` | Telegram bot token from BotFather |
| `API_ID` | Telegram application ID |
| `API_HASH` | Telegram application hash |
| `OWNER_ID` | Main owner Telegram user ID; defaults to `6891530912` |
| `DEVELOPER_USER` | Contact username; defaults to `@Nnisa14` |
| `SOURCE_CHANNEL` | Source/contact username; defaults to `@Nnisa14` |

## Start command

Railway can use the included `Procfile`, which starts the bot with:

```text
python bot.py
```

The bot stores runtime data in `bot_data.json` and Pyrogram sessions in `sessions/`. For production persistence, attach a Railway Volume and mount it at the application working directory, otherwise these files may be lost when the service is redeployed.

## Security

Secrets are read from environment variables and are intentionally not stored in this repository. If a token or API credential has been exposed, revoke it and create a replacement before production deployment.
