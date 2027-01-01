# NOBITA AI Telegram Assistant

NOBITA is a Telegram-based AI assistant powered by the OpenAI API.

## Deploy on Render

1. Create a **Background Worker** and connect this repository.
2. Runtime: Python.
3. Build command: `pip install -r requirements.txt`
4. Start command: `python bot.py`
5. Add these environment variables in Render:
   - `TELEGRAM_BOT_TOKEN`: token from BotFather
   - `OPENAI_API_KEY`: your OpenAI API key
   - `OPENAI_MODEL` (optional): defaults to `gpt-4.1-mini`
6. Deploy or restart the worker.

The repository includes `render.yaml` for the worker configuration.

## Telegram commands

- `/start` — start the bot
- `/help` — show help
- `/about` — about NOBITA
- `/reset` — clear the current in-memory conversation
- `/status` — show basic bot/API configuration status

Conversation history is kept temporarily in the running bot process and is not a permanent database.
