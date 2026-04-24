"""Physics-Informed Neural Network (PINN) for ion transport constraints.

Enforces three physical constraints:
1. Nernst-Planck compliance
2. Charge electroneutrality
3. Thermodynamic consistency (Debye-Hückel at observed ionic strength)
"""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class PINNConstraints:
    """Physical constraints enforced by PINN."""
    nernst_planck_violation: float  # 0 = perfect compliance
    electroneutrality_violation: float  # 0 = neutral
    thermodynamics_violation: float  # 0 = consistent
    total_penalty: float


class PINNTransport:
    """PINN-constrained ion transport model."""

    F = 96485.0
    R = 8.314

    def __init__(
        self,
        temperature: float = 298.15,
        penalty_strength: float = 0.9,
        enforce_nernst_planck: bool = True,
        enforce_electroneutrality: bool = True,
        enforce_thermodynamics: bool = True,
    ):
        self.T = temperature
        self.penalty_strength = penalty_strength
        self.enforce_nernst_planck = enforce_nernst_planck
        self.enforce_electroneutrality = enforce_electroneutrality
        self.enforce_thermodynamics = enforce_thermodynamics

    def nernst_planck_residual(
        self,
        concentration: float,
        concentration_gradient: float,
        potential_gradient: float,
        diffusion_coefficient: float = 1.8e-9,
    ) -> float:
        """Compute residual of Nernst-Planck equation.

        Residual = |∂c/∂t + ∇·J| where J = -D∇c - (zF/RT)Dc∇φ
        """
        # Simplified: assume steady state, residual = |∇·J|
        RT = self.R * self.T
        z = 1  # valence

        # Flux divergence approximation
        J = -diffusion_coefficient * concentration_gradient
        J -= (z * self.F / RT) * diffusion_coefficient * concentration * potential_gradient

        # Assume divergence ~ J / characteristic length
        char_length = 1e-3  # m
        div_J = abs(J) / char_length

        return min(1.0, div_J / 1e6)  # Normalized residual

    def electroneutrality_residual(
        self,
        cation_concentration: float,
        anion_concentration: float,
        cation_valence: int = 1,
        anion_valence: int = -1,
    ) -> float:
        """Compute charge electroneutrality violation.

        At equilibrium: Σ z_i * c_i = 0
        """
        charge_sum = cation_valence * cation_concentration + anion_valence * anion_concentration
        total_concentration = cation_concentration + abs(anion_concentration)

        if total_concentration > 0:
            violation = abs(charge_sum) / total_concentration
        else:
            violation = 0.0

        return min(1.0, violation)

    def thermodynamics_residual(
        self,
        concentration: float,
        activity_coefficient: float,
        ideal_activity: float = 1.0,
    ) -> float:
        """Compute thermodynamic consistency violation.

        Extended Debye-Hückel: log γ = -A|z+z-|√I/(1+Ba√I)
        """
        # Compare provided activity coefficient with Debye-Hückel prediction
        ionic_strength = concentration  # for 1:1 electrolyte
        sqrt_I = math.sqrt(max(0.0, ionic_strength))

        # Debye-Hückel constants
        A = 0.509
        B = 3.28e-9
        a = 165e-12  # mean ionic diameter (m)

        denominator = 1.0 + B * a * sqrt_I
        if denominator > 0:
            log_gamma_DH = -A * abs(1 * -1) * sqrt_I / denominator
            gamma_DH = math.exp(log_gamma_DH)
        else:
            gamma_DH = 1.0

        # Compare to provided coefficient
        violation = abs(activity_coefficient - gamma_DH) / max(gamma_DH, 0.1)
        return min(1.0, violation)

    def compute_penalty(
        self,
        concentration: float,
        concentration_gradient: float,
        potential_gradient: float,
        cation_conc: float,
        anion_conc: float,
        activity_coefficient: float = 1.0,
    ) -> PINNConstraints:
        """Compute total PINN penalty from all constraints."""
        nernst_penalty = 0.0
        elec_penalty = 0.0
        thermo_penalty = 0.0

        if self.enforce_nernst_planck:
            nernst_penalty = self.nernst_planck_residual(
                concentration, concentration_gradient, potential_gradient
            )

        if self.enforce_electroneutrality:
            elec_penalty = self.electroneutrality_residual(cation_conc, anion_conc)

        if self.enforce_thermodynamics:
            thermo_penalty = self.thermodynamics_residual(concentration, activity_coefficient)

        total = (nernst_penalty + elec_penalty + thermo_penalty) / 3.0

        return PINNConstraints(
            nernst_planck_violation=nernst_penalty,
            electroneutrality_violation=elec_penalty,
            thermodynamics_violation=thermo_penalty,
            total_penalty=total * self.penalty_strength,
        )

    def corrected_lfi(self, raw_lfi: float, constraints: PINNConstraints) -> float:
        """Apply PINN correction to raw LFI value."""
        correction = 1.0 - constraints.total_penalty
        corrected = raw_lfi * correction
        return max(0.0, min(1.0, corrected))
