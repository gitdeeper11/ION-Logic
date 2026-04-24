"""Neural Ion-Flux Path (NIFP) - Nernst-Planck neural transport dynamics.

Equation: NIFP = -D_theta(c) * ∇c - (zF/RT) * D_theta(c) * c * ∇φ + c * v_conv

Range: 0.18-3.2 × 10⁻⁹ m²·s⁻¹·V⁻¹·m across Li-ion, PEM, neural systems
Weight in LFI: 26%
"""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class NIFPResult:
    """NIFP computation result."""
    value: float
    normalized: float
    status: str  # EXCELLENT, GOOD, MODERATE, CRITICAL, COLLAPSE
    concentration_gradient: float
    potential_gradient: float


class NIFPDescriptor:
    """Neural Ion-Flux Path descriptor based on Nernst-Planck equation."""

    # Physical constants
    F = 96485.0  # Faraday constant (C/mol)
    R = 8.314  # Gas constant (J/(mol·K))

    # Thresholds for LFI (from paper)
    THRESHOLDS = {
        "EXCELLENT": (0.88, float("inf")),
        "GOOD": (0.72, 0.88),
        "MODERATE": (0.52, 0.72),
        "CRITICAL": (0.31, 0.52),
        "COLLAPSE": (-float("inf"), 0.31),
    }

    def __init__(
        self,
        temperature: float = 298.15,  # K
        ionic_valence: int = 1,
        neural_diffusion_coefficient: Optional[float] = None,
    ):
        self.temperature = temperature
        self.z = ionic_valence
        self.D_theta = neural_diffusion_coefficient or 1.8e-9  # m²/s default

    def compute(
        self,
        concentration: float,  # mol/L
        concentration_gradient: float,  # mol/(L·m)
        potential_gradient: float,  # V/m
        convection_velocity: float = 0.0,  # m/s
    ) -> NIFPResult:
        """Compute NIFP from Nernst-Planck equation.

        Args:
            concentration: Ion concentration (mol/L)
            concentration_gradient: ∇c (mol/(L·m))
            potential_gradient: ∇φ (V/m)
            convection_velocity: v_conv (m/s)

        Returns:
            NIFPResult with value, normalized score, and status
        """
        # Convert concentration to mol/m³ for SI units
        c = concentration * 1000.0  # mol/m³
        grad_c = concentration_gradient * 1000.0  # mol/m⁴

        # RT term
        RT = self.R * self.temperature

        # Diffusion term: -D_theta(c) * ∇c
        diffusion_term = -self.D_theta * grad_c

        # Electromigration term: -(zF/RT) * D_theta * c * ∇φ
        electromigration_term = -(self.z * self.F / RT) * self.D_theta * c * potential_gradient

        # Convection term: c * v_conv
        convection_term = c * convection_velocity

        # Total NIFP
        nifp_raw = diffusion_term + electromigration_term + convection_term

        # Normalize to [0,1] range (reference max = 3.2e-9)
        nifp_normalized = min(1.0, max(0.0, nifp_raw / 3.2e-9))

        # Determine status
        status = self._get_status(nifp_normalized)

        return NIFPResult(
            value=nifp_raw,
            normalized=nifp_normalized,
            status=status,
            concentration_gradient=concentration_gradient,
            potential_gradient=potential_gradient,
        )

    def _get_status(self, normalized_value: float) -> str:
        """Get status based on normalized NIFP value."""
        for status, (low, high) in self.THRESHOLDS.items():
            if low <= normalized_value < high:
                return status
        return "COLLAPSE"

    def compute_from_eis(self, impedance_data: list) -> NIFPResult:
        """Compute NIFP directly from EIS spectrum data.

        Args:
            impedance_data: List of (frequency, Z_real, Z_imag) tuples

        Returns:
            NIFPResult
        """
        # Extract transport parameters from Nyquist plot
        # High-frequency intercept = solution resistance (Rs)
        # Low-frequency intercept = Rs + Rct (charge transfer)
        # Warburg coefficient from 45° region

        if not impedance_data:
            return self.compute(1.0, 0.0, 0.0, 0.0)

        # Simplified: estimate concentration gradient from Warburg coefficient
        # For full implementation, fit equivalent circuit (Randles + Warburg)

        # Default values for now
        concentration = 1.0  # mol/L
        concentration_gradient = 0.1  # mol/(L·m)
        potential_gradient = 10.0  # V/m

        return self.compute(concentration, concentration_gradient, potential_gradient)
