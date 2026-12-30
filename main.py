```python
import os
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
PORT = int(os.environ.get("PORT", 8080))


# HTTP server for Google Cloud Run
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Christian AI Content Bot is running!")

    def log_message(self, format, *args):
        return


def start_http_server():
    server = HTTPServer(("0.0.0.0", PORT), HealthHandler)
    logging.info("HTTP server listening on port %s", PORT)
    server.serve_forever()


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


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Christian AI Content! ✝️\n\n"
        "I will help you create inspiring Christian posts "
        "for your Facebook page.\n\n"
        "You will approve every post before publishing.",
        reply_markup=reply_markup,
    )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    text = update.message.text

    if text == "✝️ Create Christian Post":
        response = (
            "✝️ Christian Post Generator\n\n"
            "This feature will generate an original English "
            "Christian message and caption."
        )

    elif text == "🎨 Generate New Image":
        response = (
            "🎨 Image Generator\n\n"
            "Soon you will be able to create beautiful "
            "Christian images with different designs."
        )

    elif text == "📅 Posting Schedule":
        response = (
            "📅 Posting Schedule\n\n"
            "Your planned posting times will appear here."
        )

    elif text == "⚙️ Settings":
        response = (
            "⚙️ Settings\n\n"
            "Facebook connection and content settings "
            "will be configured here."
        )

    else:
        response = "Please select an option from the menu."

    await update.message.reply_text(response)


def main():
    if not TOKEN:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN environment variable is missing"
        )

    # Start HTTP server for Cloud Run
    http_thread = threading.Thread(
        target=start_http_server,
        daemon=True
    )
    http_thread.start()

    # Start Telegram bot
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    logging.info("Starting Telegram bot...")
    app.run_polling()


if __name__ == "__main__":
    main()
```
