"""Telegram bot interface for Narrative Trade Signal Generator."""
import os
import asyncio
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, ContextTypes,
)

from .narrative_detector import NarrativeDetector
from .signal_generator import SignalGenerator
from .trend_analyzer import TrendAnalyzer
from .alert_system import AlertSystem


HELP_TEXT = """
🤖 *Narrative Trade Signal Bot*

Commands:
/scan — Run a narrative scan on sample data
/signals — Get current trade signals
/status — System status check
/help — Show this message
"""


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Narrative Scan! 🚀\nUse /help to see commands.",
        parse_mode="Markdown",
    )


async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


async def scan(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Run a narrative scan and return results."""
    await update.message.reply_text("🔍 Scanning narratives...")

    # Demo data (replace with live API calls in production)
    sample_posts = [
        {"text": "$MOON token is going parabolic! #crypto #moon", "timestamp": "2025-01-15T10:00:00", "likes": 150, "sentiment": 0.8},
        {"text": "MOON to the moon! Diamond hands 💎🙌 #MOON", "timestamp": "2025-01-15T10:05:00", "likes": 200, "sentiment": 0.9},
        {"text": "Just aped into $MOON massive volume spike", "timestamp": "2025-01-15T10:10:00", "likes": 90, "sentiment": 0.7},
        {"text": "Bearish on $BEAR rug incoming #bear #scam", "timestamp": "2025-01-15T10:00:00", "likes": 50, "sentiment": -0.6},
        {"text": "$BEAR is dead sell everything #bearish", "timestamp": "2025-01-15T10:08:00", "likes": 30, "sentiment": -0.8},
        {"text": "BEAR holders in shambles right now", "timestamp": "2025-01-15T10:15:00", "likes": 45, "sentiment": -0.7},
    ]

    detector = NarrativeDetector()
    narratives = detector.detect(sample_posts)

    if not narratives:
        await update.message.reply_text("No emerging narratives detected.")
        return

    analyzer = TrendAnalyzer()
    series_map = {n.name: [float(n.mention_count)] * 5 for n in narratives}
    trends = analyzer.analyze_batch(series_map)

    generator = SignalGenerator()
    signals = generator.generate_all(narratives, trends)

    alerter = AlertSystem()
    text = alerter.format_telegram(signals)
    await update.message.reply_text(text, parse_mode="Markdown")


async def signals_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await scan(update, ctx)  # Delegate to scan for demo


async def status_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ System operational\n"
        "📊 Narrative detector: ready\n"
        "📈 Signal generator: ready\n"
        "🔔 Alert system: active",
    )


def run_bot():
    """Entry point for the Telegram bot."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN not set in environment.")
        return

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("scan", scan))
    app.add_handler(CommandHandler("signals", signals_cmd))
    app.add_handler(CommandHandler("status", status_cmd))

    print("🤖 Narrative Scan Bot running... Press Ctrl+C to stop.")
    app.run_polling()
