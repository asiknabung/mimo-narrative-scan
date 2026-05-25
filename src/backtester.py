"""Backtester for evaluating signal strategies on historical data."""
import json
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
from rich.console import Console
from rich.table import Table

from .models import Signal, SignalType
from .narrative_detector import NarrativeDetector
from .signal_generator import SignalGenerator
from .trend_analyzer import TrendAnalyzer

console = Console()


class Backtester:
    """Replay historical data through the signal pipeline and measure performance."""

    def __init__(self, config_path: str = "config/signal_rules.yaml"):
        self.detector = NarrativeDetector()
        self.generator = SignalGenerator(config_path)
        self.analyzer = TrendAnalyzer(config_path)

    def run(self, historical_posts: list[dict],
            price_series: list[float]) -> dict:
        """Run backtest on historical posts and corresponding price data.

        Args:
            historical_posts: List of {"text": str, "timestamp": str, ...}
            price_series: Price at each time step

        Returns:
            Dict with metrics and signal history.
        """
        narratives = self.detector.detect(historical_posts)
        if not narratives:
            return {"signals": [], "metrics": {"total_return": 0, "accuracy": 0}}

        series_map = {}
        for n in narratives:
            counts = []
            for p in historical_posts:
                kw_hits = sum(1 for kw in n.keywords if kw in p.get("text", "").lower())
                counts.append(float(kw_hits))
            series_map[n.name] = counts

        trends = self.analyzer.analyze_batch(series_map)
        signals = self.generator.generate_all(narratives, trends)

        # Simulate: buy on BUY signals, sell on SELL
        position = 0.0
        cash = 10000.0
        trades = []
        for sig in signals:
            if sig.signal_type == SignalType.BUY and position == 0:
                position = cash / price_series[-1]
                trades.append(("BUY", price_series[-1]))
            elif sig.signal_type == SignalType.SELL and position > 0:
                cash = position * price_series[-1]
                trades.append(("SELL", price_series[-1]))
                position = 0

        final_value = cash + position * price_series[-1]
        total_return = (final_value - 10000) / 10000
        buy_hold_return = (price_series[-1] - price_series[0]) / price_series[0]

        return {
            "signals": [str(s) for s in signals],
            "trades": trades,
            "metrics": {
                "total_return": round(total_return, 4),
                "buy_hold_return": round(buy_hold_return, 4),
                "alpha": round(total_return - buy_hold_return, 4),
                "num_signals": len(signals),
                "num_trades": len(trades),
            },
        }

    def display_results(self, results: dict) -> None:
        """Show backtest results in a rich table."""
        table = Table(title="📊 Backtest Results")
        table.add_column("Metric", style="bold")
        table.add_column("Value", justify="right")
        for k, v in results["metrics"].items():
            if isinstance(v, float):
                table.add_row(k, f"{v:.4f}")
            else:
                table.add_row(k, str(v))
        console.print(table)

        if results.get("signals"):
            console.print("\n[bold]Generated Signals:[/bold]")
            for s in results["signals"][:10]:
                console.print(f"  • {s}")
