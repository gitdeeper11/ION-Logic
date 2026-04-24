"""Overpotential tracker for real-time monitoring."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class OverpotentialRecord:
    """Single overpotential measurement."""
    timestamp: datetime
    applied_potential: float  # V
    equilibrium_potential: float  # V
    overpotential: float  # V
    current_density: float  # A/m²


@dataclass
class OverpotentialStats:
    """Statistics of overpotential measurements."""
    mean: float
    std: float
    max: float
    min: float
    trend: str  # increasing, decreasing, stable


class OverpotentialTracker:
    """Track overpotential evolution over time."""

    def __init__(self, window_size: int = 100):
        self.window_size = window_size
        self.records: List[OverpotentialRecord] = []
        self.last_overpotential: Optional[float] = None

    def record(
        self,
        applied_potential: float,
        equilibrium_potential: float,
        current_density: float,
    ) -> OverpotentialRecord:
        """Record a new overpotential measurement."""
        eta = applied_potential - equilibrium_potential

        record = OverpotentialRecord(
            timestamp=datetime.now(),
            applied_potential=applied_potential,
            equilibrium_potential=equilibrium_potential,
            overpotential=eta,
            current_density=current_density,
        )

        self.records.append(record)
        if len(self.records) > self.window_size:
            self.records.pop(0)

        self.last_overpotential = eta
        return record

    def get_stats(self) -> OverpotentialStats:
        """Get statistics of recent overpotential measurements."""
        if not self.records:
            return OverpotentialStats(0.0, 0.0, 0.0, 0.0, "stable")

        values = [r.overpotential for r in self.records]
        mean = sum(values) / len(values)
        std = (sum((v - mean) ** 2 for v in values) / len(values)) ** 0.5

        # Determine trend
        if len(values) >= 3:
            recent = values[-3:]
            if recent[-1] > recent[0] * 1.05:
                trend = "increasing"
            elif recent[-1] < recent[0] * 0.95:
                trend = "decreasing"
            else:
                trend = "stable"
        else:
            trend = "stable"

        return OverpotentialStats(
            mean=mean,
            std=std,
            max=max(values),
            min=min(values),
            trend=trend,
        )

    def is_critical(self, threshold: float = 0.1) -> bool:
        """Check if overpotential exceeds critical threshold."""
        if self.last_overpotential is None:
            return False
        return abs(self.last_overpotential) > threshold
