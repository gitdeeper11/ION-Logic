"""Noise-Transport Inhibition Index (NTII) - Noise-driven transport degradation.

Equation: NTII = k_noise,intact / k_noise,degraded

Mean field value: NTII = 0.37 (intact at 37% of degraded noise-transport rate)
Weight in LFI: 6%
"""

from dataclasses import dataclass


@dataclass
class NTIIResult:
    """NTII computation result."""
    value: float
    normalized: float
    status: str
    intact_degradation_rate: float  # %/year
    degraded_degradation_rate: float  # %/year


class NTIIDescriptor:
    """Noise-Transport Inhibition Index for signal degradation suppression."""

    DEFAULT_INTACT_RATE = 0.37  # %/year
    DEFAULT_DEGRADED_RATE = 1.0  # %/year

    THRESHOLDS = {
        "EXCELLENT": (-float("inf"), 0.28),
        "GOOD": (0.28, 0.44),
        "MODERATE": (0.44, 0.59),
        "CRITICAL": (0.59, 0.74),
        "COLLAPSE": (0.74, float("inf")),
    }

    def compute(
        self,
        intact_degradation_rate: float,  # % conductivity loss per year
        degraded_degradation_rate: float,  # % conductivity loss per year
    ) -> NTIIResult:
        """Compute NTII from degradation rates.

        Args:
            intact_degradation_rate: k_noise,intact (%/year)
            degraded_degradation_rate: k_noise,degraded (%/year)

        Returns:
            NTIIResult
        """
        if degraded_degradation_rate == 0:
            ntii_raw = float("inf")
        else:
            ntii_raw = intact_degradation_rate / degraded_degradation_rate

        # Normalize: mean field value 0.37 maps to 0.5
        # Lower NTII is better (less noise transport)
        if ntii_raw >= 0.74:
            normalized = 0.0
        elif ntii_raw <= 0.28:
            normalized = 1.0
        else:
            # Map [0.28, 0.74] -> [1.0, 0.0] inverse
            normalized = 1.0 - (ntii_raw - 0.28) / (0.74 - 0.28)

        normalized = max(0.0, min(1.0, normalized))

        status = self._get_status(ntii_raw)

        return NTIIResult(
            value=ntii_raw,
            normalized=normalized,
            status=status,
            intact_degradation_rate=intact_degradation_rate,
            degraded_degradation_rate=degraded_degradation_rate,
        )

    def _get_status(self, value: float) -> str:
        """Get status based on NTII value (lower is better)."""
        for status, (low, high) in self.THRESHOLDS.items():
            if low <= value < high:
                return status
        if value < 0.28:
            return "EXCELLENT"
        return "COLLAPSE"
