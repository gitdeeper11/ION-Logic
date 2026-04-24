"""Membrane Selectivity Coefficient (MSC) - Membrane transport selectivity.

Equation: MSC = (P_target / P_competing) × exp(-ΔG_select / RT)

MSC > 0.85: SELECTIVE | 0.55-0.85: MODERATE | < 0.55: NON-SELECTIVE
Weight in LFI: 16%
"""

import math
from dataclasses import dataclass


@dataclass
class MSCResult:
    """MSC computation result."""
    value: float
    normalized: float
    status: str
    permeability_ratio: float
    selectivity_energy: float  # kJ/mol


class MSCDescriptor:
    """Membrane Selectivity Coefficient for ion channel/membrane transport."""

    R = 8.314  # J/(mol·K)

    THRESHOLDS = {
        "SELECTIVE": (0.85, float("inf")),
        "MODERATE": (0.55, 0.85),
        "NON_SELECTIVE": (-float("inf"), 0.55),
    }

    def __init__(self, temperature: float = 298.15):
        self.temperature = temperature

    def compute(
        self,
        permeability_target: float,  # m/s
        permeability_competing: float,  # m/s
        selectivity_free_energy: float,  # kJ/mol (negative for selective)
    ) -> MSCResult:
        """Compute MSC from permeability ratio and selectivity energy.

        Args:
            permeability_target: P_target (m/s)
            permeability_competing: P_competing (m/s)
            selectivity_free_energy: ΔG_select (kJ/mol)

        Returns:
            MSCResult
        """
        permeability_ratio = permeability_target / max(permeability_competing, 1e-12)

        # Convert ΔG from kJ/mol to J/mol
        delta_G = selectivity_free_energy * 1000.0

        RT = self.R * self.temperature

        if RT > 0:
            exp_term = math.exp(-delta_G / RT)
        else:
            exp_term = 1.0

        msc_raw = permeability_ratio * exp_term

        # Normalize to [0,1] (reference max = 1.0)
        msc_normalized = min(1.0, max(0.0, msc_raw))

        status = self._get_status(msc_raw)

        return MSCResult(
            value=msc_raw,
            normalized=msc_normalized,
            status=status,
            permeability_ratio=permeability_ratio,
            selectivity_energy=selectivity_free_energy,
        )

    def _get_status(self, value: float) -> str:
        """Get status based on MSC value."""
        if value >= 0.85:
            return "SELECTIVE"
        elif value >= 0.55:
            return "MODERATE"
        else:
            return "NON_SELECTIVE"
