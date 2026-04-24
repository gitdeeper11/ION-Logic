"""Improved EIS to LFI conversion with physics-based models."""

import math
from dataclasses import dataclass
from typing import Optional

from ion_logic.core.lfi import LFIComputer, LFIResult
from ion_logic.eis.eis_parser import EISSpectrum
from ion_logic.eis.nyquist_analyzer import NyquistAnalyzer, NyquistParameters


@dataclass
class PhysicsParameters:
    """Physics-based parameters extracted from EIS."""
    diffusion_coefficient: float  # m²/s
    ionic_strength: float  # mol/L
    debye_length: float  # nm
    exchange_current: float  # A/m²
    charge_transfer_coefficient: float  # α


class ImprovedEISToLFIConverter:
    """Convert EIS to LFI using physics-informed models.

    Based on:
    - Nernst-Planck equation for diffusion/migration
    - Debye-Hückel theory for activity coefficients
    - Butler-Volmer equation for kinetics
    """

    F = 96485.0  # Faraday constant (C/mol)
    R = 8.314  # Gas constant (J/(mol·K))
    epsilon_r = 78.4  # Water dielectric constant at 25°C
    epsilon_0 = 8.854e-12  # Vacuum permittivity (F/m)

    def __init__(self, temperature: float = 298.15, concentration: float = 1.0):
        self.T = temperature
        self.c0 = concentration
        self.RT = self.R * self.T
        self.analyzer = NyquistAnalyzer()
        self.lfi_computer = LFIComputer(temperature=temperature)

    def convert(self, spectrum: EISSpectrum) -> tuple:
        """Convert EIS to LFI with physics-based parameter extraction."""
        # Extract EIS parameters
        eis_params = self.analyzer.analyze(spectrum)

        # Extract physics-based parameters
        physics = self._extract_physics_params(eis_params, spectrum.concentration)

        # Compute NIFP from Nernst-Planck equation
        nifp = self._compute_nifp_from_eis(eis_params, physics)

        # Compute DHCT from Debye-Hückel theory
        dhct = self._compute_dhct_from_eis(eis_params, physics)

        # Compute RKT from Butler-Volmer
        rkt = self._compute_rkt_from_eis(eis_params, physics)

        # MSC from selectivity analysis
        msc = self._compute_msc_from_eis(eis_params, physics)

        # ICFD from fractal analysis of impedance
        icfd = self._compute_icfd_from_eis(eis_params)

        # NTII from noise analysis
        ntii = self._compute_ntii_from_eis(eis_params)

        # Compute LFI
        lfi = (
            0.26 * nifp +
            0.22 * dhct +
            0.20 * rkt +
            0.16 * msc +
            0.10 * icfd +
            0.06 * ntii
        )

        # Get status
        if lfi < 0.20:
            status = "EXCELLENT"
            days = 90
        elif lfi < 0.38:
            status = "GOOD"
            days = 60
        elif lfi < 0.58:
            status = "MODERATE"
            days = 38
        elif lfi < 0.78:
            status = "CRITICAL"
            days = 14
        else:
            status = "COLLAPSE"
            days = 3

        # Generate recommendation
        recommendation = self._get_recommendation(lfi, dhct, rkt, msc)

        # Create result object
        from ion_logic.core.lfi import LFIResult
        result = LFIResult(
            lfi=lfi,
            status=status,
            nifp=nifp,
            dhct=dhct,
            rkt=rkt,
            msc=msc,
            icfd=icfd,
            ntii=ntii,
            days_to_failure=days,
            intervention_recommendation=recommendation,
        )

        return result, eis_params, physics

    def _extract_physics_params(self, params: NyquistParameters, concentration: float) -> PhysicsParameters:
        """Extract physics-based parameters from EIS."""
        # Diffusion coefficient from Warburg coefficient
        # σ = RT/(n²F²A√2) * (1/D^{1/2} * 1/c)
        if params.warburg_coefficient > 0:
            # Simplified: D ∝ 1/σ²
            D = 1e-9 / (params.warburg_coefficient ** 2 + 1e-6)
        else:
            D = 1e-9

        # Ionic strength (approximation for 1:1 electrolyte)
        ionic_strength = concentration

        # Debye length: κ⁻¹ = sqrt(ε_r ε_0 RT / (2F² I))
        if ionic_strength > 0:
            kappa_inv = math.sqrt(
                (self.epsilon_r * self.epsilon_0 * self.RT) /
                (2 * self.F ** 2 * ionic_strength * 1000)  # convert to mol/m³
            )
            debye_length = kappa_inv * 1e9  # convert to nm
        else:
            debye_length = 10.0

        # Exchange current from Rct
        # Rct = RT/(nF i_0)
        if params.charge_transfer_resistance > 0:
            i_0 = self.RT / (self.F * params.charge_transfer_resistance)
        else:
            i_0 = 0.01

        # Charge transfer coefficient (typical 0.5 for symmetric)
        alpha = 0.5

        return PhysicsParameters(D, ionic_strength, debye_length, i_0, alpha)

    def _compute_nifp_from_eis(self, params: NyquistParameters, physics: PhysicsParameters) -> float:
        """Compute NIFP using Nernst-Planck equation."""
        # NIFP ∝ D * (concentration gradient)
        # From EIS: concentration gradient ∝ Rct/Rs
        if params.solution_resistance > 0:
            gradient_ratio = params.charge_transfer_resistance / params.solution_resistance
        else:
            gradient_ratio = 1.0

        nifp_raw = physics.diffusion_coefficient * 1e9 * min(1.0, gradient_ratio / 100)
        nifp = min(1.0, max(0.0, nifp_raw * 10))
        return nifp

    def _compute_dhct_from_eis(self, params: NyquistParameters, physics: PhysicsParameters) -> float:
        """Compute DHCT using Debye-Hückel theory."""
        # DHCT decreases with increasing ionic strength
        # From EIS: higher Rs indicates lower conductivity → lower DHCT
        dhct_raw = 1.0 / (1.0 + physics.ionic_strength * params.solution_resistance / 10)
        return min(1.0, max(0.0, dhct_raw))

    def _compute_rkt_from_eis(self, params: NyquistParameters, physics: PhysicsParameters) -> float:
        """Compute RKT using Butler-Volmer kinetics."""
        # RKT = i_0 * [exp(αFη/RT) - exp(-(1-α)Fη/RT)]
        # Simplified: higher i_0 and lower Rct → higher RKT
        optimal_i0 = 0.1
        if physics.exchange_current > 0:
            rkt_raw = physics.exchange_current / optimal_i0
        else:
            rkt_raw = 0.5

        # Rct correction: lower Rct (better kinetics) increases RKT
        if params.charge_transfer_resistance > 0:
            rkt_raw *= min(2.0, 50.0 / params.charge_transfer_resistance)

        rkt = min(1.0, max(0.0, rkt_raw))
        return rkt

    def _compute_msc_from_eis(self, params: NyquistParameters, physics: PhysicsParameters) -> float:
        """Compute Membrane Selectivity Coefficient."""
        # Higher coherence = better selectivity
        msc = params.coherence_length
        return min(1.0, max(0.0, msc))

    def _compute_icfd_from_eis(self, params: NyquistParameters) -> float:
        """Compute Ion Concentration Fractal Dimension."""
        # Lower Warburg = more complex concentration field = higher ICFD
        if params.warburg_coefficient > 0:
            icfd_raw = 1.0 / (1.0 + params.warburg_coefficient / 20.0)
        else:
            icfd_raw = 0.6
        return min(1.0, max(0.0, icfd_raw))

    def _compute_ntii_from_eis(self, params: NyquistParameters) -> float:
        """Compute Noise-Transport Inhibition Index."""
        # Higher noise at high frequencies = higher NTII
        # Assume baseline 0.37 is optimal
        ntii = 0.37 + params.warburg_coefficient / 100.0
        return min(1.0, max(0.0, ntii))

    def _get_recommendation(self, lfi: float, dhct: float, rkt: float, msc: float) -> str:
        """Generate intervention recommendation."""
        if lfi < 0.20:
            return "Continue standard ionic coherence monitoring"
        elif lfi < 0.38:
            return "Schedule seasonal impedance spectroscopy review"
        elif lfi < 0.58:
            if dhct < 0.4:
                return "Adjust electrolyte concentration or ionic strength"
            elif rkt < 0.3:
                return "Inspect electrode surfaces for contamination"
            else:
                return "Electrolyte redesign planning required"
        elif lfi < 0.78:
            return "Emergency transport recalibration - reduce current density"
        else:
            return "IMMEDIATE IONIC RECOVERY PROTOCOL"
