"""Electroneutrality constraint enforcer for ion transport.

At equilibrium, the local sum of ionic charges must be zero: Σ z_i * c_i = 0
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class ElectroneutralityResult:
    """Result of electroneutrality check."""
    is_neutral: bool
    charge_sum: float
    violation_pct: float
    correction_applied: bool


class ElectroneutralityEnforcer:
    """Enforce charge electroneutrality in transport calculations."""

    def check(
        self,
        concentrations: List[Tuple[float, int]],  # list of (concentration, valence)
        tolerance: float = 1e-6,
    ) -> ElectroneutralityResult:
        """Check if charge neutrality holds.

        Args:
            concentrations: List of (concentration in mol/m³, valence)
            tolerance: accepted charge sum magnitude

        Returns:
            ElectroneutralityResult
        """
        charge_sum = sum(c * z for c, z in concentrations)
        total_charge = sum(abs(c * z) for c, z in concentrations)

        if total_charge > 0:
            violation_pct = abs(charge_sum) / total_charge * 100
        else:
            violation_pct = 0.0

        is_neutral = abs(charge_sum) < tolerance

        return ElectroneutralityResult(
            is_neutral=is_neutral,
            charge_sum=charge_sum,
            violation_pct=violation_pct,
            correction_applied=False,
        )

    def enforce(
        self,
        cation_concentration: float,
        anion_concentration: float,
        cation_valence: int = 1,
        anion_valence: int = -1,
    ) -> Tuple[float, float]:
        """Enforce electroneutrality by adjusting concentrations.

        Ensures: z+·c+ + z-·c- = 0
        """
        charge_sum = cation_valence * cation_concentration + anion_valence * anion_concentration

        if abs(charge_sum) < 1e-9:
            return cation_concentration, anion_concentration

        # Adjust to neutralize
        if abs(cation_valence) > 0:
            adjusted_cation = anion_concentration * abs(anion_valence) / cation_valence
            return adjusted_cation, anion_concentration
        else:
            return cation_concentration, anion_concentration
