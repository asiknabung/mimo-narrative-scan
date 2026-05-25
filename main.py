#!/usr/bin/env python3
"""Narrative Trade Signal Generator — main entry point.

Usage:
    python main.py scan              Run narrative detection + signal generation
    python main.py backtest          Run backtesting on sample data
    python main.py bot               Start Telegram bot
"""
import sys
import json
from pathlib import Path

import yaml
from rich.console import Console
from rich.table import Table

from src.narrative_detector import NarrativeDetector
from src.signal_generator import SignalGenerator
from src.trend_analyzer import TrendAnalyzer
from src.alert_system import AlertSystem
from src.backtester import Backtester

console = Console()
CONFIG = "config/signal_rules.yaml"

# Demo social posts for showcase
DEMO_POSTS = [
    {"text": "$MOON token is going parabolic! #crypto #moon", "timestamp": "2025-01-15T10:00:00", "likes": 150, "sentiment": 0.8},
    {"text": "MOON to the moon! Diamond hands 💎🙌 #MOON", "timestamp": "2025-01-15T10:05:00", "likes": 200, "sentiment": 0.9},
    {"text": "Just aped into $MOON massive volume spike", "timestamp": "2025-01-15T10:10:00", "likes": 90, "sentiment": 0.7},
    {"text": "Everyone talking about MOON coin #defi", "timestamp": "2025-01-15T10:12:00", "likes": 120, "sentiment": 0.75},
    {"text": "Bearish on $BEAR rug incoming #bear #scam", "timestamp": "2025-01-15T10:00:00", "likes": 50, "sentiment": -0.6},
    {"text": "$BEAR is dead sell everything #bearish", "timestamp": "2025-01-15T10:08:00", "likes": 30, "sentiment": -0.8},
    {"text": "BEAR holders in shambles right now", "timestamp": "2025-01-15T10:15:00", "likes": 45, "sentiment": -0.7},
    {"text": "Sold all my $BEAR for a loss #crypto", "timestamp": "2025-01-15T10:20:00", "likes": 60, "sentiment": -0.9},
]


def cmd_scan():
    """Run the full narrative detection + signal pipeline."""
    console.print("[bold cyan]🔍 Narrative Trade Signal Scanner[/bold cyan]\n")

    # Step 1: Detect narratives
    detector = NarrativeDetector(similarity_threshold=0.45, min_cluster_size=3)
    narratives = detector.detect(DEMO_POSTS)
    console.print(f"Found [bold]{len(narratives)}[/bold] narrative(s):\n")
    for n in narratives:
        console.print(f"  📢 [bold]{n.name}[/bold] — {n.mention_count} mentions, velocity {n.velocity:.1f}/hr")
        console.print(f"     Keywords: {', '.join(n.keywords[:5])}")
        console.print(f"     Sentiment: {n.sentiment_score:+.2f}\n")

    # Step 2: Analyze trends
    analyzer = TrendAnalyzer(CONFIG)
    series_map = {}
    for n in narratives:
        counts = []
        for p in DEMO_POSTS:
            hits = sum(1 for kw in n.keywords if kw in p["text"].lower())
            counts.append(float(hits))
        series_map[n.name] = counts
    trends = analyzer.analyze_batch(series_map)

    # Step 3: Generate signals
    generator = SignalGenerator(CONFIG)
    signals = generator.generate_all(narratives, trends)

    # Step 4: Display alerts
    alerter = AlertSystem(CONFIG)
    console.print("[bold cyan]📈 Trade Signals:[/bold cyan]\n")
    alerter.display(signals)


def cmd_backtest():
    """Run backtesting on demo data."""
    console.print("[bold cyan]📊 Backtest Mode[/bold cyan]\n")
    bt = Backtester(CONFIG)
    prices = [100 + i * 2.5 for i in range(len(DEMO_POSTS))]
    results = bt.run(DEMO_POSTS, prices)
    bt.display_results(results)


def cmd_bot():
    """Start the Telegram bot."""
    from src.telegram_bot import run_bot
    run_bot()


def main():
    commands = {"scan": cmd_scan, "backtest": cmd_backtest, "bot": cmd_bot}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        console.print("[bold]Narrative Trade Signal Generator[/bold]\n")
        console.print("Commands: scan | backtest | bot")
        console.print("  scan      — Detect narratives and generate signals")
        console.print("  backtest  — Run strategy backtesting")
        console.print("  bot       — Start Telegram bot")
        sys.exit(1)
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
