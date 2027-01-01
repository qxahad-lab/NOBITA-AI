import logging
import os

from openai import AsyncOpenAI
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("nobita")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
MAX_HISTORY_MESSAGES = 20
TELEGRAM_MESSAGE_LIMIT = 4000

SYSTEM_PROMPT = (
    "তুমি NOBITA AI, একজন সহায়ক, বন্ধুসুলভ বাংলা ও ইংরেজি AI সহকারী। "
    "ব্যবহারকারীর ভাষায় উত্তর দেবে। উত্তর পরিষ্কার, সত্যনিষ্ঠ ও সংক্ষিপ্ত রাখবে। "
    "যে কাজ করতে পারো না, তা করার দাবি করবে না।"
)

client = AsyncOpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["history"] = []
    await update.effective_message.reply_text(
        "🤖 স্বাগতম! আমি NOBITA AI।\n"
        "বাংলা বা ইংরেজিতে আমাকে যেকোনো প্রশ্ন করতে পারো।\n\n"
        "কমান্ড: /help"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "NOBITA AI ব্যবহার:\n"
        "/start — বট চালু করো\n"
        "/help — সাহায্য\n"
        "/about — বট সম্পর্কে\n"
        "/reset — আগের কথোপকথন মুছে নতুন করে শুরু\n"
        "/status — বটের সংযোগের অবস্থা\n\n"
        "সাধারণ মেসেজ পাঠালেই আমার সঙ্গে কথা বলতে পারবে।"
    )


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "NOBITA AI — Your Personal AI Assistant 🤖\n"
        "Powered by OpenAI."
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["history"] = []
    await update.effective_message.reply_text(
        "🧹 কথোপকথনের স্মৃতি পরিষ্কার করা হয়েছে। নতুন করে শুরু করি!"
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    api_status = "যুক্ত আছে" if client else "API key সেট করা নেই"
    await update.effective_message.reply_text(
        f"🤖 NOBITA চলছে।\nOpenAI API: {api_status}\nমডেল: {MODEL}"
    )


async def send_long_message(message, text):
    text = text or "উত্তর পাওয়া যায়নি।"
    for start_index in range(0, len(text), TELEGRAM_MESSAGE_LIMIT):
        await message.reply_text(text[start_index:start_index + TELEGRAM_MESSAGE_LIMIT])


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    user_text = message.text

    if not client:
        await message.reply_text(
            "OpenAI API key এখনো সেট করা হয়নি। Render-এর Environment-এ "
            "OPENAI_API_KEY যোগ করে Worker restart করো।"
        )
        return

    history = context.user_data.setdefault("history", [])
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-MAX_HISTORY_MESSAGES:])
    messages.append({"role": "user", "content": user_text})

    try:
        await context.bot.send_chat_action(
            chat_id=message.chat_id, action=ChatAction.TYPING
        )
        response = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
            timeout=45.0,
        )
        answer = response.choices[0].message.content or "উত্তর পাওয়া যায়নি।"

        history.extend([
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": answer},
        ])
        context.user_data["history"] = history[-MAX_HISTORY_MESSAGES:]
        await send_long_message(message, answer)

    except Exception:
        logger.exception("NOBITA chat request failed")
        await message.reply_text(
            "দুঃখিত, AI-তে সাময়িক সমস্যা হয়েছে। একটু পরে আবার চেষ্টা করো।"
        )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable is missing.")
    if not OPENAI_API_KEY:
        logger.warning("OPENAI_API_KEY is missing; bot will start without AI replies.")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    logger.info("Starting NOBITA Telegram bot with model %s", MODEL)
    app.run_polling()


if __name__ == "__main__":
    main()
