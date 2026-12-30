
import os
import json
import logging
import asyncio
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

MODEL = "gpt-4o-mini"

keyboard = [
    ["✝️ Create Christian Post"],
    ["🎨 Generate New Image"],
    ["📅 Posting Schedule"],
    ["⚙️ Settings"],
]

reply_markup = ReplyKeyboardMarkup(
    keyboard,
    resize_keyboard=True
)


# -------------------------
# HTTP SERVER FOR CLOUD RUN
# -------------------------

class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Christian AI Content Bot is running!")

    def log_message(self, format, *args):
        return


def start_http_server():
    port = int(os.environ.get("PORT", 8080))

    server = HTTPServer(("0.0.0.0", port), HealthHandler)

    logging.info(f"HTTP server started on port {port}")

    server.serve_forever()


# -------------------------
# OPENAI CHRISTIAN POST GENERATOR
# -------------------------

def generate_post():

    if not OPENAI_API_KEY:
        return "OpenAI API key is missing. Please configure OPENAI_API_KEY."

    prompt = """
Create one original and inspiring Christian Facebook post in English.

The post must:
- Be emotionally powerful and encouraging.
- Be based on Christian faith, hope, prayer, or God's love.
- Have a strong opening hook.
- Be suitable for an American Facebook audience.
- Avoid repetitive generic phrases.
- Be between 60 and 120 words.
- Include a short engaging question at the end.
- Include 3 relevant hashtags.

Return only the finished Facebook post.
Do not include explanations.
"""

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are a professional Christian content writer for Facebook."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.9,
        "max_tokens": 400
    }

    request = Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}"
        },
        method="POST"
    )

    try:
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["choices"][0]["message"]["content"].strip()

    except HTTPError as e:
        logging.error(f"OpenAI HTTP error: {e.code}")
        return "OpenAI error. Please check your API key and account."

    except URLError as e:
        logging.error(f"OpenAI connection error: {e}")
        return "Connection error. Please try again."

    except Exception as e:
        logging.exception("Unexpected OpenAI error")
        return "Something went wrong. Please try again."


# -------------------------
# TELEGRAM COMMANDS
# -------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Welcome to Christian AI Content! ✝️\n\n"
        "I will help you create inspiring Christian posts "
        "for your Facebook page.\n\n"
        "You will approve every post before publishing.\n\n"
        "Choose an option below:",
        reply_markup=reply_markup
    )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    text = update.message.text

    if text == "✝️ Create Christian Post":

        await update.message.reply_text(
            "✝️ Creating your Christian Facebook post...\n"
            "Please wait."
        )

        post = await asyncio.to_thread(generate_post)

        context.user_data["current_post"] = post

        await update.message.reply_text(
            post,
            reply_markup=reply_markup
        )

        await update.message.reply_text(
            "Would you like another post?\n\n"
            "Choose Create Christian Post again to generate a new one."
        )

    elif text == "🎨 Generate New Image":

        await update.message.reply_text(
            "🎨 Image generation is the next feature to connect.\n\n"
            "The bot can already generate text posts."
        )

    elif text == "📅 Posting Schedule":

        await update.message.reply_text(
            "📅 Planned Facebook posting schedule:\n\n"
            "02:00 Riga time\n"
            "06:00 Riga time\n"
            "10:00 Riga time\n"
            "14:00 Riga time\n"
            "18:00 Riga time\n"
            "22:00 Riga time\n\n"
            "Automatic scheduling will be connected later."
        )

    elif text == "⚙️ Settings":

        await update.message.reply_text(
            "⚙️ Settings\n\n"
            "Facebook connection: Not connected yet.\n"
            "Image generation: Not connected yet.\n"
            "Automatic publishing: Not connected yet.\n\n"
            "Every post will require your approval."
        )

    else:

        await update.message.reply_text(
            "Please select an option from the menu.",
            reply_markup=reply_markup
        )


# -------------------------
# MAIN
# -------------------------

def main():

    if not TOKEN:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN environment variable is missing"
        )

    if not OPENAI_API_KEY:
        logging.warning(
            "OPENAI_API_KEY is missing. Post generation will not work."
        )

    Thread(
        target=start_http_server,
        daemon=True
    ).start()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    logging.info("Starting Telegram bot...")

    app.run_polling()


if __name__ == "__main__":
    main()
