"""Generate buy/sell/hold signals from narratives and trend data."""
import yaml
from pathlib import Path

from .models import Narrative, Trend, Signal, SignalType


class SignalGenerator:
    """Produce trading signals from narrative + trend analysis."""

    def __init__(self, config_path: str = "config/signal_rules.yaml"):
        cfg = yaml.safe_load(Path(config_path).read_text())["signal_generation"]
        self.buy_threshold = cfg["buy_threshold"]
        self.sell_threshold = cfg["sell_threshold"]
        self.vol_spike_mult = cfg["volume_spike_multiplier"]

    def _compute_confidence(self, narrative: Narrative, trend: Trend) -> float:
        """Combine narrative strength and trend momentum into a score 0-1."""
        # Normalize components to [0, 1]
        sentiment_score = (narrative.sentiment_score + 1) / 2  # map [-1,1]→[0,1]
        velocity_score = min(narrative.velocity / 50, 1.0)
        momentum_score = (trend.momentum + 1) / 2  # map [-1,1]→[0,1]

        confidence = (
            0.35 * sentiment_score +
            0.30 * momentum_score +
            0.20 * velocity_score +
            0.15 * trend.strength
        )
        if trend.volume_spike:
            confidence = min(confidence * 1.2, 1.0)
        return round(confidence, 4)

    def generate(self, narrative: Narrative, trend: Trend) -> Signal:
        """Generate a signal for a single narrative+trend pair."""
        confidence = self._compute_confidence(narrative, trend)

        if confidence >= self.buy_threshold:
            sig_type = SignalType.BUY
            reason = f"High sentiment ({narrative.sentiment_score:.2f}), strong momentum ({trend.momentum:.2f})"
        elif confidence <= self.sell_threshold:
            sig_type = SignalType.SELL
            reason = f"Low sentiment ({narrative.sentiment_score:.2f}), weak momentum ({trend.momentum:.2f})"
        else:
            sig_type = SignalType.HOLD
            reason = "Mixed signals — confidence in neutral zone"

        if trend.volume_spike:
            reason += " | volume spike detected"

        return Signal(
            signal_type=sig_type,
            confidence=confidence,
            narrative=narrative.name,
            reason=reason,
            trend=trend,
        )

    def generate_all(self, narratives: list[Narrative], trends: dict[str, Trend]) -> list[Signal]:
        """Generate signals for all narratives with matching trends."""
        signals = []
        for n in narratives:
            trend = trends.get(n.name)
            if trend is None:
                trend = Trend(narrative_name=n.name, momentum=0.0, strength=0.0)
            signals.append(self.generate(n, trend))
        return sorted(signals, key=lambda s: s.confidence, reverse=True)
