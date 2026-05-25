"""Tests for signal generation pipeline."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.models import Signal, Narrative, Trend, SignalType
from src.narrative_detector import NarrativeDetector
from src.signal_generator import SignalGenerator
from src.trend_analyzer import TrendAnalyzer
from src.alert_system import AlertSystem


class TestNarrativeDetector(unittest.TestCase):
    def test_detect_clusters(self):
        posts = [
            {"text": "$MOON going up #moon #crypto", "timestamp": "2025-01-15T10:00:00", "likes": 100, "sentiment": 0.8},
            {"text": "MOON to the moon #moon", "timestamp": "2025-01-15T10:05:00", "likes": 80, "sentiment": 0.9},
            {"text": "Buying more MOON coin #crypto", "timestamp": "2025-01-15T10:10:00", "likes": 60, "sentiment": 0.7},
            {"text": "$BEAR is crashing #bear", "timestamp": "2025-01-15T10:00:00", "likes": 30, "sentiment": -0.6},
            {"text": "BEAR rug pull #bear #scam", "timestamp": "2025-01-15T10:05:00", "likes": 20, "sentiment": -0.8},
            {"text": "BEAR holders losing money #bear", "timestamp": "2025-01-15T10:10:00", "likes": 25, "sentiment": -0.7},
        ]
        detector = NarrativeDetector(min_cluster_size=2)
        narratives = detector.detect(posts)
        self.assertGreater(len(narratives), 0)
        for n in narratives:
            self.assertIsInstance(n, Narrative)
            self.assertGreater(len(n.keywords), 0)


class TestTrendAnalyzer(unittest.TestCase):
    def test_momentum_upward(self):
        analyzer = TrendAnalyzer()
        trend = analyzer.analyze("test", [1, 2, 3, 5, 8, 13, 21])
        self.assertGreater(trend.momentum, 0)

    def test_momentum_downward(self):
        analyzer = TrendAnalyzer()
        trend = analyzer.analyze("test", [21, 13, 8, 5, 3, 2, 1])
        self.assertLess(trend.momentum, 0)

    def test_volume_spike(self):
        analyzer = TrendAnalyzer()
        trend = analyzer.analyze("test", [1, 2, 3], volumes=[10, 10, 50])
        self.assertTrue(trend.volume_spike)

    def test_single_point(self):
        analyzer = TrendAnalyzer()
        trend = analyzer.analyze("test", [5])
        self.assertEqual(trend.momentum, 0.0)


class TestSignalGenerator(unittest.TestCase):
    def test_buy_signal_high_confidence(self):
        narrative = Narrative(
            name="moon", keywords=["moon", "crypto"],
            mention_count=50, sentiment_score=0.9, velocity=25.0,
        )
        trend = Trend(narrative_name="moon", momentum=0.8, strength=0.7, volume_spike=True)
        gen = SignalGenerator()
        sig = gen.generate(narrative, trend)
        self.assertEqual(sig.signal_type, SignalType.BUY)
        self.assertGreater(sig.confidence, 0.5)

    def test_sell_signal_low_sentiment(self):
        narrative = Narrative(
            name="bear", keywords=["bear", "crash"],
            mention_count=30, sentiment_score=-0.9, velocity=10.0,
        )
        trend = Trend(narrative_name="bear", momentum=-0.8, strength=0.3)
        gen = SignalGenerator()
        sig = gen.generate(narrative, trend)
        self.assertEqual(sig.signal_type, SignalType.SELL)

    def test_hold_signal(self):
        narrative = Narrative(
            name="neutral", keywords=["meh"],
            mention_count=5, sentiment_score=0.0, velocity=1.0,
        )
        trend = Trend(narrative_name="neutral", momentum=0.0, strength=0.2)
        gen = SignalGenerator()
        sig = gen.generate(narrative, trend)
        self.assertEqual(sig.signal_type, SignalType.HOLD)


class TestAlertSystem(unittest.TestCase):
    def test_filter_high_confidence(self):
        alerter = AlertSystem()
        signals = [
            Signal(SignalType.BUY, 0.9, "moon", "strong"),
            Signal(SignalType.HOLD, 0.5, "meh", "neutral"),
        ]
        filtered = alerter.filter(signals)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].narrative, "moon")

    def test_format_telegram(self):
        alerter = AlertSystem()
        signals = [Signal(SignalType.BUY, 0.85, "moon", "bullish")]
        text = alerter.format_telegram(signals)
        self.assertIn("BUY", text)
        self.assertIn("moon", text)


if __name__ == "__main__":
    unittest.main()
