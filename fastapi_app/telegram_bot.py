from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from sqlalchemy.orm import Session
import crud, schemas
from database import SessionLocal
import os
from dotenv import load_dotenv
import re

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# URL validation regex
URL_REGEX = re.compile(
    r'^(?:http|ftp)s?://'  # http:// or https://
    r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'  # domain...
    r'localhost|'  # localhost...
    r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
    r'(?::\d+)?'  # optional port
    r'(?:/?|[/?]\S+)$', re.IGNORECASE)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 **URL Shortener Bot**\n\n"
        "**Commands:**\n"
        "• `/shorten <url>` - Shorten a URL\n"
        "• `/stats <code>` - Get URL statistics\n"
        "• Or just send me a URL to shorten!\n\n"
        "**Examples:**\n"
        "`/shorten https://example.com`\n"
        "`/stats abc123`"
    )


async def shorten_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "❌ Please provide a URL.\n\n"
            "**Usage:** `/shorten https://example.com`\n"
            "**Or** just send the URL directly!"
        )
        return

    url = ' '.join(context.args)
    await process_url_shortening(update, url)


async def handle_url_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    await process_url_shortening(update, url)


async def process_url_shortening(update: Update, url: str):
    if not URL_REGEX.match(url):
        await update.message.reply_text(
            "❌ Invalid URL format. Please provide a valid URL starting with http:// or https://"
        )
        return

    db = SessionLocal()

    try:
        url_create = schemas.URLCreate(original_url=url)
        db_url = crud.create_url(db=db, url=url_create, user_id=str(update.effective_user.id))

        short_url = f"http://localhost:8000/r/{db_url.short_code}"  # Change to your domain in production
        stats_url = f"http://localhost:8000/stats/{db_url.short_code}"

        await update.message.reply_text(
            f"✅ **URL Shortened Successfully!**\n\n"
            f"**Original URL:**\n`{url}`\n\n"
            f"**Short URL:**\n{short_url}\n\n"
            f"**Short Code:** `{db_url.short_code}`\n\n"
            f"**View Stats:**\n{stats_url}"
        )
    except Exception as e:
        await update.message.reply_text(
            "❌ Error shortening URL. Please try again later."
        )
    finally:
        db.close()


async def get_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "❌ Please provide a short code.\n\n"
            "**Usage:** `/stats abc123`"
        )
        return

    short_code = context.args[0]
    db = SessionLocal()

    try:
        stats = crud.get_url_stats(db=db, short_code=short_code)
        if not stats:
            await update.message.reply_text("❌ URL not found")
            return

        country_stats = "\n".join([f"• {country}: {count}" for country, count in
                                   stats.clicks_by_country.items()]) if stats.clicks_by_country else "• No country data yet"

        await update.message.reply_text(
            f"📊 **Statistics for `{stats.short_code}`**\n\n"
            f"**Original URL:**\n`{stats.original_url}`\n\n"
            f"**Total Clicks:** {stats.total_clicks}\n"
            f"**Clicks Today:** {stats.clicks_today}\n"
            f"**Created:** {stats.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"
            f"**Clicks by Country:**\n{country_stats}"
        )
    except Exception as e:
        await update.message.reply_text("❌ Error getting statistics")
    finally:
        db.close()


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)


def run_bot():
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN environment variable is not set")
        return

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("shorten", shorten_url))
    application.add_handler(CommandHandler("stats", get_stats))
    application.add_handler(CommandHandler("help", help_command))

    # URL message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_url_message))

    print("🤖 Telegram bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    run_bot()
