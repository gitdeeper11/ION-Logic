"""Butler-Volmer kinetics engine for redox reactions.

Equation: i = i_0 [exp(αFη/RT) - exp(-(1-α)Fη/RT)]
"""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class ButlerVolmerResult:
    """Result of Butler-Volmer calculation."""
    current_density: float  # A/m²
    exchange_current: float  # A/m²
    overpotential: float  # V
    anodic_term: float
    cathodic_term: float
    net_current: float


class ButlerVolmerEngine:
    """Butler-Volmer equation solver for electrode kinetics."""

    F = 96485.0  # C/mol
    R = 8.314  # J/(mol·K)

    def __init__(
        self,
        temperature: float = 298.15,
        symmetry_factor: float = 0.5,
        exchange_current: Optional[float] = None,
    ):
        self.T = temperature
        self.alpha = symmetry_factor
        self.i_0 = exchange_current
        self.RT = self.R * self.T
        self.F_RT = self.F / self.RT

    def compute_current(
        self,
        overpotential: float,  # V (η = E_applied - E_eq)
        exchange_current: Optional[float] = None,
    ) -> ButlerVolmerResult:
        """Compute current density from overpotential.

        Args:
            overpotential: η (V)
            exchange_current: i_0 (A/m²)

        Returns:
            ButlerVolmerResult
        """
        i_0 = exchange_current if exchange_current is not None else (self.i_0 or 1.0)

        anodic = math.exp(self.alpha * self.F_RT * overpotential)
        cathodic = math.exp(-(1 - self.alpha) * self.F_RT * overpotential)
        net = i_0 * (anodic - cathodic)

        return ButlerVolmerResult(
            current_density=abs(net),
            exchange_current=i_0,
            overpotential=overpotential,
            anodic_term=anodic,
            cathodic_term=cathodic,
            net_current=net,
        )

    def compute_overpotential(
        self,
        current_density: float,
        exchange_current: Optional[float] = None,
        tolerance: float = 1e-6,
        max_iter: int = 100,
    ) -> float:
        """Compute overpotential from current density (inverse Butler-Volmer).

        Uses Newton-Raphson iteration.
        """
        i_0 = exchange_current if exchange_current is not None else (self.i_0 or 1.0)

        if current_density == 0:
            return 0.0

        # Initial guess
        eta = math.asinh(current_density / (2 * i_0)) * self.RT / self.F

        for _ in range(max_iter):
            i_calc = i_0 * (math.exp(self.alpha * self.F_RT * eta) -
                            math.exp(-(1 - self.alpha) * self.F_RT * eta))
            f = i_calc - current_density

            if abs(f) < tolerance:
                break

            # Derivative
            f_prime = i_0 * self.F_RT * (
                self.alpha * math.exp(self.alpha * self.F_RT * eta) +
                (1 - self.alpha) * math.exp(-(1 - self.alpha) * self.F_RT * eta)
            )
            eta -= f / f_prime

        return eta

    def tafel_slope(self, is_anodic: bool = True) -> float:
        """Calculate Tafel slope (mV/decade)."""
        # Tafel slope = (RT/αF) * ln(10)
        ln10 = 2.302585
        if is_anodic:
            slope = (self.RT / (self.alpha * self.F)) * ln10 * 1000
        else:
            slope = (self.RT / ((1 - self.alpha) * self.F)) * ln10 * 1000
        return slope
