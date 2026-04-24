"""Tipping point detection using critical slowing down indicators.

Detects precursors to ionic coherence collapse using:
- TCS (Transport Coherence Stability)
- AR(1) autocorrelation increase
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class TippingPointResult:
    """Tipping point detection result."""
    is_approaching: bool
    tcs_value: float  # Transport Coherence Stability
    ar1_coefficient: float  # Autocorrelation
    warning_level: str  # NONE, LOW, MEDIUM, HIGH
    days_to_tipping: int


class TippingPointDetector:
    """Detect approach to ionic coherence tipping point.

    Based on critical slowing down theory:
    - Increased autocorrelation (AR1 → 1)
    - Decreased TCS (Transport Coherence Stability → 0)
    """

    def __init__(self, window_size: int = 10):
        self.window_size = window_size
        self.history: List[float] = []

    def update(self, lfi: float) -> None:
        """Update LFI history."""
        self.history.append(lfi)
        if len(self.history) > self.window_size * 2:
            self.history.pop(0)

    def compute_ar1(self, values: List[float]) -> float:
        """Compute first-order autocorrelation coefficient."""
        if len(values) < 3:
            return 0.0

        # Center the data
        mean = sum(values) / len(values)
        centered = [v - mean for v in values]

        # Compute AR(1) using Yule-Walker
        numerator = sum(centered[i] * centered[i - 1] for i in range(1, len(centered)))
        denominator = sum(centered[i] ** 2 for i in range(len(centered) - 1))

        if denominator == 0:
            return 0.0

        ar1 = numerator / denominator
        return max(-1.0, min(1.0, ar1))

    def compute_tcs(self, lfi: float, ar1: float) -> float:
        """Compute Transport Coherence Stability.

        TCS = 1 - (LFI + AR1) / 2
        Higher TCS = more stable
        """
        return max(0.0, min(1.0, 1.0 - (lfi + abs(ar1)) / 2.0))

    def detect(self, current_lfi: float) -> TippingPointResult:
        """Detect if system is approaching a tipping point."""
        self.update(current_lfi)

        if len(self.history) < 5:
            return TippingPointResult(
                is_approaching=False,
                tcs_value=0.8,
                ar1_coefficient=0.0,
                warning_level="NONE",
                days_to_tipping=90,
            )

        # Compute AR(1) on recent history
        recent = self.history[-self.window_size:]
        ar1 = self.compute_ar1(recent)

        # Compute TCS
        tcs = self.compute_tcs(current_lfi, ar1)

        # Determine warning level
        if tcs < 0.2 and ar1 > 0.7:
            warning_level = "HIGH"
            days_to_tipping = 7
        elif tcs < 0.4 and ar1 > 0.5:
            warning_level = "MEDIUM"
            days_to_tipping = 14
        elif tcs < 0.6 and ar1 > 0.3:
            warning_level = "LOW"
            days_to_tipping = 30
        else:
            warning_level = "NONE"
            days_to_tipping = 90

        is_approaching = warning_level in ("MEDIUM", "HIGH")

        return TippingPointResult(
            is_approaching=is_approaching,
            tcs_value=tcs,
            ar1_coefficient=ar1,
            warning_level=warning_level,
            days_to_tipping=days_to_tipping,
        )
