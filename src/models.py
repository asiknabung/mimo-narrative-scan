"""Data models for signals, narratives, and trends."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


@dataclass
class Narrative:
    """A detected narrative cluster from social media."""
    name: str
    keywords: list[str]
    mention_count: int
    sentiment_score: float  # -1.0 to 1.0
    first_seen: datetime = field(default_factory=datetime.utcnow)
    last_seen: datetime = field(default_factory=datetime.utcnow)
    velocity: float = 0.0  # mentions per hour

    @property
    def age_hours(self) -> float:
        return (datetime.utcnow() - self.first_seen).total_seconds() / 3600


@dataclass
class Trend:
    """Trend momentum data for a narrative."""
    narrative_name: str
    momentum: float  # positive = upward, negative = downward
    strength: float  # 0.0 to 1.0
    short_avg: float = 0.0
    long_avg: float = 0.0
    volume_spike: bool = False


@dataclass
class Signal:
    """A trading signal derived from narrative + trend analysis."""
    signal_type: SignalType
    confidence: float  # 0.0 to 1.0
    narrative: str
    reason: str
    trend: Optional[Trend] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def __str__(self) -> str:
        return (
            f"[{self.signal_type.value}] {self.narrative} "
            f"(conf={self.confidence:.2f}) — {self.reason}"
        )
