"""Membrane selectivity coefficient engine."""

import math
from dataclasses import dataclass


@dataclass
class SelectivityResult:
    """Membrane selectivity calculation result."""
    selectivity: float
    permeability_ratio: float
    status: str  # SELECTIVE, MODERATE, NON_SELECTIVE


class SelectivityEngine:
    """Calculate membrane selectivity for ion transport."""

    R = 8.314  # J/(mol·K)

    def __init__(self, temperature: float = 298.15):
        self.T = temperature
        self.RT = self.R * self.T

    def compute_selectivity(
        self,
        permeability_target: float,  # m/s
        permeability_competing: float,  # m/s
        selectivity_energy: float,  # kJ/mol (negative for selective)
    ) -> SelectivityResult:
        """Compute membrane selectivity coefficient.

        MSC = (P_target / P_competing) × exp(-ΔG_select / RT)
        """
        perm_ratio = permeability_target / max(permeability_competing, 1e-12)

        delta_G = selectivity_energy * 1000.0  # J/mol
        exp_term = math.exp(-delta_G / self.RT)

        selectivity = perm_ratio * exp_term

        # Determine status
        if selectivity >= 0.85:
            status = "SELECTIVE"
        elif selectivity >= 0.55:
            status = "MODERATE"
        else:
            status = "NON_SELECTIVE"

        return SelectivityResult(
            selectivity=selectivity,
            permeability_ratio=perm_ratio,
            status=status,
        )
