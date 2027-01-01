import os
import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, filters
)
from openai import OpenAI

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 স্বাগতম! আমি NOBITA AI।\n"
        "আমাকে যেকোনো প্রশ্ন করতে পারো।"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/start - শুরু\n"
        "/help - সাহায্য\n"
        "/about - NOBITA AI সম্পর্কে\n"
        "সাধারণ মেসেজ পাঠিয়ে AI-এর সাথে কথা বলো।"
    )

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "NOBITA AI — Your Personal AI Assistant 🤖"
    )

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content":
                 "তুমি NOBITA AI, একজন বন্ধুসুলভ বাংলা ও ইংরেজি AI সহকারী।"},
                {"role": "user", "content": message}
            ]
        )
        answer = response.choices[0].message.content
        await update.message.reply_text(answer or "উত্তর পাওয়া যায়নি।")
    except Exception:
        logging.exception("AI error")
        await update.message.reply_text("দুঃখিত, আপাতত সমস্যা হচ্ছে।")

def main():
    if not BOT_TOKEN or not OPENAI_API_KEY:
        raise RuntimeError("API secrets are missing!")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.run_polling()

if __name__ == "__main__":
    main()
