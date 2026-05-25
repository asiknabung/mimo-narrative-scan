"""Narrative Trade Signal Generator - Source Package."""
from .models import Signal, Narrative, Trend, SignalType
from .narrative_detector import NarrativeDetector
from .signal_generator import SignalGenerator
from .trend_analyzer import TrendAnalyzer
from .alert_system import AlertSystem
from .backtester import Backtester

__version__ = "1.0.0"
__all__ = [
    "Signal", "Narrative", "Trend", "SignalType",
    "NarrativeDetector", "SignalGenerator",
    "TrendAnalyzer", "AlertSystem", "Backtester",
]
