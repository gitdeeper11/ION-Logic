"""Debye-Hückel Coupling Tensor (DHCT) - Electrostatic activity correction.

Equation: DHCT = -A_DH * |z+ * z-| * sqrt(I) / (1 + B_DH * a * sqrt(I))

DHCT > 0.83: COHERENT | 0.54-0.83: MODERATE | < 0.54: COMPROMISED
Weight in LFI: 22%
"""

import math
from dataclasses import dataclass


@dataclass
class DHCTResult:
    """DHCT computation result."""
    value: float
    normalized: float
    status: str
    ionic_strength: float
    mean_ionic_diameter: float  # pm


class DHCTDescriptor:
    """Debye-Hückel Coupling Tensor for electrostatic ion-ion correlations."""

    # Debye-Hückel constants (water at 298.15 K)
    A_DH = 0.509  # (mol/L)^(-1/2)
    B_DH = 3.28e-9  # m^(-1)·(mol/L)^(-1/2) - converted to meters

    THRESHOLDS = {
        "COHERENT": (0.83, float("inf")),
        "MODERATE": (0.54, 0.83),
        "COMPROMISED": (-float("inf"), 0.54),
    }

    def __init__(self, temperature: float = 298.15):
        self.temperature = temperature
        # Adjust constants for temperature if needed
        # A_DH ∝ T^(-3/2), B_DH ∝ T^(-1/2)

    def compute(
        self,
        cation_valence: int,
        anion_valence: int,
        ionic_strength: float,  # mol/L
        mean_ionic_diameter: float,  # pm (picometers)
    ) -> DHCTResult:
        """Compute DHCT from Debye-Hückel theory.

        Args:
            cation_valence: z+ (e.g., +1 for Li⁺)
            anion_valence: z- (e.g., -1 for PF6⁻)
            ionic_strength: I (mol/L)
            mean_ionic_diameter: a (pm)

        Returns:
            DHCTResult with value, normalized score, and status
        """
        sqrt_I = math.sqrt(max(0.0, ionic_strength))

        # Convert mean ionic diameter from pm to meters
        a_m = mean_ionic_diameter * 1e-12

        # B_DH * a * sqrt(I)
        denominator = 1.0 + self.B_DH * a_m * sqrt_I

        if denominator == 0:
            dhct_raw = -self.A_DH * abs(cation_valence * anion_valence) * sqrt_I
        else:
            dhct_raw = -self.A_DH * abs(cation_valence * anion_valence) * sqrt_I / denominator

        # Normalize to [0,1] (reference: ideal = 0, failure = 1)
        # But in paper, DHCT > 0.83 is coherent
        # We'll normalize so that 1.0 = ideal, 0.0 = collapse
        dhct_normalized = max(0.0, min(1.0, (dhct_raw + 1.0) / 2.0))

        # Alternative normalization: map 0.83→1.0, 0.54→0.5, 0.0→0.0
        if dhct_raw >= 0.83:
            dhct_normalized = 1.0
        elif dhct_raw >= 0.54:
            dhct_normalized = 0.5 + (dhct_raw - 0.54) / (0.83 - 0.54) * 0.5
        else:
            dhct_normalized = max(0.0, dhct_raw / 0.54 * 0.5)

        status = self._get_status(dhct_raw)

        return DHCTResult(
            value=dhct_raw,
            normalized=dhct_normalized,
            status=status,
            ionic_strength=ionic_strength,
            mean_ionic_diameter=mean_ionic_diameter,
        )

    def _get_status(self, value: float) -> str:
        """Get status based on raw DHCT value."""
        if value >= 0.83:
            return "COHERENT"
        elif value >= 0.54:
            return "MODERATE"
        else:
            return "COMPROMISED"

    def compute_from_concentration(self, concentration: float, temperature: float = 298.15) -> DHCTResult:
        """Estimate DHCT from single concentration value.

        For 1:1 electrolyte like LiPF6, I = concentration
        Mean ionic diameter for Li⁺ (~76 pm) and PF6⁻ (~254 pm) = ~165 pm
        """
        ionic_strength = concentration  # for 1:1 electrolyte
        mean_diameter = 165.0  # pm (Li⁺ + PF6⁻ average)

        return self.compute(1, 1, ionic_strength, mean_diameter)
