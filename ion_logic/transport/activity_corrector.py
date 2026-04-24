"""Debye-Hückel activity coefficient corrector for concentrated electrolytes.

Extended Debye-Hückel equation:
log γ = -A |z+ z-| √I / (1 + B a √I)
"""

import math
from dataclasses import dataclass


@dataclass
class ActivityResult:
    """Activity correction result."""
    activity_coefficient: float
    ionic_strength: float
    debye_length: float  # nm


class ActivityCorrector:
    """Activity coefficient calculator using extended Debye-Hückel theory."""

    # Debye-Hückel constants for water at 298.15 K
    A = 0.509  # (mol/L)^(-1/2)
    B = 3.28e-9  # m^(-1)·(mol/L)^(-1/2)

    def __init__(self, temperature: float = 298.15):
        self.T = temperature
        # Adjust A for temperature: A ∝ T^(-3/2)
        if temperature != 298.15:
            self.A = 0.509 * (298.15 / temperature) ** 1.5

    def compute_activity_coefficient(
        self,
        ionic_strength: float,  # mol/L
        mean_ionic_diameter: float,  # pm
        cation_valence: int = 1,
        anion_valence: int = -1,
    ) -> ActivityResult:
        """Compute mean activity coefficient using extended Debye-Hückel.

        Args:
            ionic_strength: I (mol/L)
            mean_ionic_diameter: a (pm)
            cation_valence: z+
            anion_valence: z-

        Returns:
            ActivityResult with coefficient and derived parameters
        """
        sqrt_I = math.sqrt(max(0.0, ionic_strength))

        # Convert diameter from pm to meters
        a_m = mean_ionic_diameter * 1e-12

        denominator = 1.0 + self.B * a_m * sqrt_I

        if denominator <= 0:
            log_gamma = -self.A * abs(cation_valence * anion_valence) * sqrt_I
        else:
            log_gamma = -self.A * abs(cation_valence * anion_valence) * sqrt_I / denominator

        gamma = math.exp(log_gamma)

        # Debye length (nm): κ^(-1) = sqrt(ε_r ε_0 RT / (2F² I))
        # Simplified: ≈ 0.304 / sqrt(I) nm for water at 298K
        debye_length = 0.304 / sqrt_I if sqrt_I > 0 else float("inf")

        return ActivityResult(
            activity_coefficient=gamma,
            ionic_strength=ionic_strength,
            debye_length=debye_length,
        )

    def corrected_concentration(
        self,
        concentration: float,
        activity_coefficient: float,
    ) -> float:
        """Compute effective concentration using activity coefficient."""
        return concentration * activity_coefficient
