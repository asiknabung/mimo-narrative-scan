"""Alert system for high-confidence trading signals."""
import time
import yaml
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .models import Signal, SignalType

console = Console()


class AlertSystem:
    """Filter and display high-confidence alerts with rate limiting."""

    def __init__(self, config_path: str = "config/signal_rules.yaml"):
        cfg = yaml.safe_load(Path(config_path).read_text())["alerts"]
        self.min_confidence = cfg["min_confidence"]
        self.cooldown = timedelta(minutes=cfg["cooldown_minutes"])
        self.max_per_hour = cfg["max_alerts_per_hour"]
        self._last_alert: dict[str, datetime] = {}
        self._hour_count = 0
        self._hour_start = datetime.utcnow()

    def _can_alert(self, narrative: str) -> bool:
        now = datetime.utcnow()
        if now - self._hour_start > timedelta(hours=1):
            self._hour_count = 0
            self._hour_start = now
        if self._hour_count >= self.max_per_hour:
            return False
        last = self._last_alert.get(narrative)
        if last and now - last < self.cooldown:
            return False
        return True

    def filter(self, signals: list[Signal]) -> list[Signal]:
        """Return only signals meeting alert thresholds."""
        return [s for s in signals if s.confidence >= self.min_confidence]

    def display(self, signals: list[Signal]) -> list[Signal]:
        """Show alerts in a rich table. Returns signals that were alerted."""
        alerted = []
        for sig in self.filter(signals):
            if not self._can_alert(sig.narrative):
                continue
            self._last_alert[sig.narrative] = datetime.utcnow()
            self._hour_count += 1
            alerted.append(sig)

        if not alerted:
            console.print("[dim]No high-confidence alerts at this time.[/dim]")
            return []

        table = Table(title="🚨 Narrative Trade Alerts", show_lines=True)
        table.add_column("Signal", style="bold")
        table.add_column("Narrative")
        table.add_column("Confidence", justify="right")
        table.add_column("Reason")

        color = {SignalType.BUY: "green", SignalType.SELL: "red", SignalType.HOLD: "yellow"}
        for s in alerted:
            style = color.get(s.signal_type, "white")
            table.add_row(
                f"[{style}]{s.signal_type.value}[/{style}]",
                s.narrative,
                f"{s.confidence:.2%}",
                s.reason,
            )
        console.print(table)
        return alerted

    def format_telegram(self, signals: list[Signal]) -> str:
        """Format alert signals for Telegram message."""
        lines = ["🚨 *Narrative Trade Alerts*\n"]
        for s in self.filter(signals):
            emoji = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}.get(s.signal_type.value, "⚪")
            lines.append(f"{emoji} *{s.signal_type.value}* — {s.narrative}")
            lines.append(f"   Confidence: {s.confidence:.2%}")
            lines.append(f"   {s.reason}\n")
        return "\n".join(lines)
