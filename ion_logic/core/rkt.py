"""Redox Kinetic Tensor (RKT) - Butler-Volmer neural kinetics.

Equation: RKT = i_0(θ) × [exp(αFη/RT) - exp(-(1-α)Fη/RT)]

i_0(θ): neural exchange current density (A/m²) | η: overpotential (V)
Weight in LFI: 20%
"""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class RKTResult:
    """RKT computation result."""
    value: float
    normalized: float
    status: str
    exchange_current: float  # A/m²
    overpotential: float  # V
    anodic_term: float
    cathodic_term: float


class RKTDescriptor:
    """Redox Kinetic Tensor based on Butler-Volmer equation."""

    F = 96485.0  # Faraday constant (C/mol)
    R = 8.314  # Gas constant (J/(mol·K))

    THRESHOLDS = {
        "EXCELLENT": (0.92, 1.08),  # RKT ~1.0 is optimal
        "GOOD": (0.77, 0.92),
        "MODERATE": (0.62, 0.77),
        "CRITICAL": (0.46, 0.62),
        "COLLAPSE": (0.0, 0.46),
    }

    def __init__(
        self,
        temperature: float = 298.15,  # K
        symmetry_factor: float = 0.5,  # α (0 < α < 1)
        exchange_current: Optional[float] = None,
    ):
        self.temperature = temperature
        self.alpha = symmetry_factor
        self.i_0 = exchange_current  # A/m²

    def compute(
        self,
        overpotential: float,  # V (η = E_applied - E_eq)
        exchange_current: Optional[float] = None,
    ) -> RKTResult:
        """Compute RKT from Butler-Volmer equation.

        Args:
            overpotential: η (V)
            exchange_current: i_0 (A/m²) - uses stored value if None

        Returns:
            RKTResult
        """
        i_0 = exchange_current if exchange_current is not None else (self.i_0 or 1.0)

        RT = self.R * self.temperature
        F_RT = self.F / RT

        # Butler-Volmer equation
        anodic_term = math.exp(self.alpha * F_RT * overpotential)
        cathodic_term = math.exp(-(1 - self.alpha) * F_RT * overpotential)

        rkt_raw = i_0 * (anodic_term - cathodic_term)

        # Normalize to [0,1] using reference range [0.46, 1.08] for optimal
        # RKT values below 0.46 = collapse, above 1.08 = also problematic
        # We'll use a bell-shaped normalization around 1.0
        if rkt_raw >= 1.08:
            rkt_normalized = max(0.0, 1.0 - (rkt_raw - 1.08) / 0.5)
        elif rkt_raw <= 0.46:
            rkt_normalized = max(0.0, rkt_raw / 0.46 * 0.2)
        else:
            # Map [0.46, 1.08] to [0.2, 1.0]
            rkt_normalized = 0.2 + (rkt_raw - 0.46) / (1.08 - 0.46) * 0.8

        rkt_normalized = max(0.0, min(1.0, rkt_normalized))

        status = self._get_status(rkt_raw)

        return RKTResult(
            value=rkt_raw,
            normalized=rkt_normalized,
            status=status,
            exchange_current=i_0,
            overpotential=overpotential,
            anodic_term=anodic_term,
            cathodic_term=cathodic_term,
        )

    def _get_status(self, value: float) -> str:
        """Get status based on raw RKT value."""
        if 0.92 <= value <= 1.08:
            return "EXCELLENT"
        elif 0.77 <= value < 0.92:
            return "GOOD"
        elif 0.62 <= value < 0.77:
            return "MODERATE"
        elif 0.46 <= value < 0.62:
            return "CRITICAL"
        else:
            return "COLLAPSE"
