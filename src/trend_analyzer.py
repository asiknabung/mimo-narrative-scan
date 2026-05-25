"""Analyze trend momentum for narratives using moving averages."""
import numpy as np
import yaml
from pathlib import Path

from .models import Trend


class TrendAnalyzer:
    """Compute momentum and strength metrics for narrative time series."""

    def __init__(self, config_path: str = "config/signal_rules.yaml"):
        cfg = yaml.safe_load(Path(config_path).read_text())["trend_momentum"]
        self.short_window = cfg["short_window"]
        self.long_window = cfg["long_window"]
        self.decay = cfg["momentum_decay"]

    def _moving_avg(self, series: list[float], window: int) -> float:
        if len(series) < window:
            return float(np.mean(series)) if series else 0.0
        return float(np.mean(series[-window:]))

    def analyze(self, name: str, mention_series: list[float],
                volumes: list[float] | None = None) -> Trend:
        """Compute trend metrics for a narrative.

        Args:
            name: Narrative name
            mention_series: Time-ordered mention counts
            volumes: Optional volume data for spike detection

        Returns:
            Trend with momentum, strength, and volume spike flag.
        """
        if len(mention_series) < 2:
            return Trend(narrative_name=name, momentum=0.0, strength=0.0)

        short_avg = self._moving_avg(mention_series, self.short_window)
        long_avg = self._moving_avg(mention_series, self.long_window)

        # Momentum: normalized difference between short and long averages
        denom = max(long_avg, 1.0)
        momentum = np.clip((short_avg - long_avg) / denom, -1.0, 1.0)

        # Strength: exponential decay-weighted variance
        weights = np.array([self.decay ** i for i in range(len(mention_series))][::-1])
        weighted_var = np.average(
            (np.array(mention_series) - np.mean(mention_series)) ** 2,
            weights=weights,
        )
        strength = min(float(np.sqrt(weighted_var)) / max(denom, 1.0), 1.0)

        # Volume spike detection
        volume_spike = False
        if volumes and len(volumes) >= 2:
            avg_vol = float(np.mean(volumes[:-1]))
            volume_spike = volumes[-1] > avg_vol * 2.0

        return Trend(
            narrative_name=name,
            momentum=round(float(momentum), 4),
            strength=round(strength, 4),
            short_avg=round(short_avg, 2),
            long_avg=round(long_avg, 2),
            volume_spike=volume_spike,
        )

    def analyze_batch(self, series_map: dict[str, list[float]],
                      vol_map: dict[str, list[float]] | None = None) -> dict[str, Trend]:
        """Analyze trends for multiple narratives."""
        vol_map = vol_map or {}
        return {
            name: self.analyze(name, series, vol_map.get(name))
            for name, series in series_map.items()
        }
