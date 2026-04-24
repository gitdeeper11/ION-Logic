"""Lambda-Flow Index (LFI) - Composite weighted index.

Equation: LFI = 0.26·NIFP* + 0.22·DHCT* + 0.20·RKT* + 0.16·MSC* + 0.10·ICFD* + 0.06·NTII*

LFI < 0.20: EXCELLENT | 0.20-0.38: GOOD | 0.38-0.58: MODERATE | 0.58-0.78: CRITICAL | > 0.78: COLLAPSE
"""

import math
from dataclasses import dataclass
from typing import Optional

from ion_logic.core.nifp import NIFPDescriptor, NIFPResult
from ion_logic.core.dhct import DHCTDescriptor, DHCTResult
from ion_logic.core.rkt import RKTDescriptor, RKTResult
from ion_logic.core.msc import MSCDescriptor, MSCResult
from ion_logic.core.icfd import ICFDDescriptor, ICFDResult
from ion_logic.core.ntii import NTIIDescriptor, NTIIResult


@dataclass
class LFIResult:
    """Complete LFI computation result."""
    lfi: float
    status: str
    nifp: float
    dhct: float
    rkt: float
    msc: float
    icfd: float
    ntii: float
    days_to_failure: int
    intervention_recommendation: str


class LFIComputer:
    """Lambda-Flow Index computer - weighted composite of 6 descriptors."""

    # LFI weights (from paper)
    WEIGHTS = {
        "nifp": 0.26,
        "dhct": 0.22,
        "rkt": 0.20,
        "msc": 0.16,
        "icfd": 0.10,
        "ntii": 0.06,
    }

    # Alert thresholds
    THRESHOLDS = {
        "EXCELLENT": (0.0, 0.20),
        "GOOD": (0.20, 0.38),
        "MODERATE": (0.38, 0.58),
        "CRITICAL": (0.58, 0.78),
        "COLLAPSE": (0.78, float("inf")),
    }

    # Average days to failure per status (from paper: 38 days mean)
    DAYS_TO_FAILURE = {
        "EXCELLENT": 90,
        "GOOD": 60,
        "MODERATE": 38,
        "CRITICAL": 14,
        "COLLAPSE": 3,
    }

    def __init__(
        self,
        temperature: float = 298.15,
        bias_conc: float = 0.0,
        bias_therm: float = 0.0,
        bias_em: float = 0.0,
    ):
        self.temperature = temperature
        self.bias_conc = bias_conc
        self.bias_therm = bias_therm
        self.bias_em = bias_em

        # Initialize descriptors
        self.nifp_desc = NIFPDescriptor(temperature=temperature)
        self.dhct_desc = DHCTDescriptor(temperature=temperature)
        self.rkt_desc = RKTDescriptor(temperature=temperature)
        self.msc_desc = MSCDescriptor(temperature=temperature)
        self.icfd_desc = ICFDDescriptor()
        self.ntii_desc = NTIIDescriptor()

    def compute(
        self,
        concentration: float = 1.0,
        concentration_gradient: float = 0.1,
        potential_gradient: float = 10.0,
        overpotential: float = 0.05,
        exchange_current: Optional[float] = None,
        permeability_target: float = 1e-6,
        permeability_competing: float = 1e-7,
        selectivity_energy: float = -10.0,
        fractal_dimension: float = 1.7,
        intact_degradation_rate: float = 0.37,
        degraded_degradation_rate: float = 1.0,
        ionic_strength: Optional[float] = None,
        mean_ionic_diameter: float = 165.0,
    ) -> LFIResult:
        """Compute complete LFI from all parameters.

        Args:
            concentration: Ion concentration (mol/L)
            concentration_gradient: ∇c (mol/(L·m))
            potential_gradient: ∇φ (V/m)
            overpotential: η (V)
            exchange_current: i_0 (A/m²)
            permeability_target: P_target (m/s)
            permeability_competing: P_competing (m/s)
            selectivity_energy: ΔG_select (kJ/mol)
            fractal_dimension: D_f
            intact_degradation_rate: k_intact (%/year)
            degraded_degradation_rate: k_degraded (%/year)
            ionic_strength: I (mol/L) - defaults to concentration for 1:1
            mean_ionic_diameter: a (pm)

        Returns:
            LFIResult with all descriptor values and composite index
        """
        # Compute each descriptor
        nifp_result = self.nifp_desc.compute(
            concentration=concentration,
            concentration_gradient=concentration_gradient,
            potential_gradient=potential_gradient,
        )

        if ionic_strength is None:
            ionic_strength = concentration

        dhct_result = self.dhct_desc.compute(
            cation_valence=1,
            anion_valence=1,
            ionic_strength=ionic_strength,
            mean_ionic_diameter=mean_ionic_diameter,
        )

        rkt_result = self.rkt_desc.compute(
            overpotential=overpotential,
            exchange_current=exchange_current,
        )

        msc_result = self.msc_desc.compute(
            permeability_target=permeability_target,
            permeability_competing=permeability_competing,
            selectivity_free_energy=selectivity_energy,
        )

        icfd_result = self.icfd_desc.compute_fractal_dimension(fractal_dimension)

        ntii_result = self.ntii_desc.compute(
            intact_degradation_rate=intact_degradation_rate,
            degraded_degradation_rate=degraded_degradation_rate,
        )

        # Weighted composite
        lfi_raw = (
            self.WEIGHTS["nifp"] * nifp_result.normalized +
            self.WEIGHTS["dhct"] * dhct_result.normalized +
            self.WEIGHTS["rkt"] * rkt_result.normalized +
            self.WEIGHTS["msc"] * msc_result.normalized +
            self.WEIGHTS["icfd"] * icfd_result.normalized +
            self.WEIGHTS["ntii"] * ntii_result.normalized
        )

        # AI correction with sigmoid activation
        total_bias = self.bias_conc + self.bias_therm + self.bias_em
        lfi_adj = 1.0 / (1.0 + math.exp(-(lfi_raw + total_bias)))

        # Get status
        status = self._get_status(lfi_adj)

        # Days to failure and recommendation
        days = self.DAYS_TO_FAILURE.get(status, 38)
        recommendation = self._get_recommendation(status, nifp_result, dhct_result, rkt_result)

        return LFIResult(
            lfi=lfi_adj,
            status=status,
            nifp=nifp_result.normalized,
            dhct=dhct_result.normalized,
            rkt=rkt_result.normalized,
            msc=msc_result.normalized,
            icfd=icfd_result.normalized,
            ntii=ntii_result.normalized,
            days_to_failure=days,
            intervention_recommendation=recommendation,
        )

    def _get_status(self, lfi_value: float) -> str:
        """Get status based on LFI value."""
        for status, (low, high) in self.THRESHOLDS.items():
            if low <= lfi_value < high:
                return status
        return "COLLAPSE"

    def _get_recommendation(self, status: str, nifp: NIFPResult, dhct: DHCTResult, rkt: RKTResult) -> str:
        """Generate intervention recommendation based on dominant failure driver."""
        if status == "EXCELLENT":
            return "Continue standard ionic coherence monitoring"
        elif status == "GOOD":
            return "Schedule seasonal impedance spectroscopy review"
        elif status == "MODERATE":
            if dhct.status == "COMPROMISED":
                return "Adjust electrolyte concentration or ionic strength"
            elif rkt.status not in ["EXCELLENT", "GOOD"]:
                return "Inspect electrode surfaces for contamination"
            else:
                return "Electrolyte redesign or membrane replacement planning required"
        elif status == "CRITICAL":
            return "Emergency transport recalibration - reduce current density immediately"
        else:  # COLLAPSE
            return "IMMEDIATE IONIC RECOVERY PROTOCOL - Shut down and replace electrolyte"
