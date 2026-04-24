"""Convert EIS data to LFI descriptors."""

from dataclasses import dataclass
from typing import Optional

from ion_logic.core.lfi import LFIComputer, LFIResult
from ion_logic.core.nifp import NIFPDescriptor
from ion_logic.core.dhct import DHCTDescriptor
from ion_logic.core.rkt import RKTDescriptor
from ion_logic.eis.eis_parser import EISSpectrum
from ion_logic.eis.nyquist_analyzer import NyquistAnalyzer, NyquistParameters


@dataclass
class EISToLFIResult:
    """Result of converting EIS to LFI."""
    lfi_result: LFIResult
    eis_params: NyquistParameters
    confidence: float


class EISToLFIConverter:
    """Convert EIS measurements to LFI predictions."""

    def __init__(self, temperature: float = 298.15):
        self.temperature = temperature
        self.analyzer = NyquistAnalyzer()
        self.lfi_computer = LFIComputer(temperature=temperature)

    def convert(self, spectrum: EISSpectrum) -> EISToLFIResult:
        """Convert EIS spectrum to LFI prediction."""
        # Extract EIS parameters
        eis_params = self.analyzer.analyze(spectrum)

        # Map EIS parameters to LFI descriptors
        # NIFP: from Warburg coefficient and Rct
        nifp_value = self._eis_to_nifp(eis_params)

        # DHCT: from solution resistance
        dhct_value = self._eis_to_dhct(eis_params)

        # RKT: from charge transfer resistance
        rkt_value = self._eis_to_rkt(eis_params)

        # MSC: from coherence length
        msc_value = eis_params.coherence_length

        # ICFD: from Warburg and Rct ratio
        icfd_value = self._eis_to_icfd(eis_params)

        # NTII: from high frequency noise
        ntii_value = self._eis_to_ntii(eis_params)

        # Compute LFI with these mapped values
        result = self.lfi_computer.compute(
            concentration=spectrum.concentration,
            concentration_gradient=self._estimate_gradient(eis_params),
            potential_gradient=self._estimate_potential_gradient(eis_params),
            overpotential=0.05,
            fractal_dimension=icfd_value,
        )

        # Override descriptor values with EIS-derived ones
        result.nifp = nifp_value
        result.dhct = dhct_value
        result.rkt = rkt_value
        result.msc = msc_value
        result.icfd = icfd_value
        result.ntii = ntii_value

        # Recompute LFI with new descriptors
        result.lfi = (
            0.26 * nifp_value +
            0.22 * dhct_value +
            0.20 * rkt_value +
            0.16 * msc_value +
            0.10 * icfd_value +
            0.06 * ntii_value
        )

        # Get status
        result.status = self.lfi_computer._get_status(result.lfi)
        result.days_to_failure = self.lfi_computer.DAYS_TO_FAILURE.get(result.status, 38)
        
        # Generate recommendation
        if result.status == "EXCELLENT":
            result.intervention_recommendation = "Continue standard ionic coherence monitoring"
        elif result.status == "GOOD":
            result.intervention_recommendation = "Schedule seasonal impedance spectroscopy review"
        elif result.status == "MODERATE":
            if dhct_value < 0.5:
                result.intervention_recommendation = "Adjust electrolyte concentration or ionic strength"
            else:
                result.intervention_recommendation = "Electrolyte redesign planning required"
        elif result.status == "CRITICAL":
            result.intervention_recommendation = "Emergency transport recalibration - reduce current density"
        else:
            result.intervention_recommendation = "IMMEDIATE IONIC RECOVERY PROTOCOL"

        confidence = self._calculate_confidence(eis_params)

        return EISToLFIResult(
            lfi_result=result,
            eis_params=eis_params,
            confidence=confidence,
        )

    def _eis_to_nifp(self, params: NyquistParameters) -> float:
        """Map EIS parameters to NIFP (normalized 0-1)."""
        if params.solution_resistance > 0:
            raw = params.charge_transfer_resistance / (params.solution_resistance * 10)
            return min(1.0, max(0.0, raw))
        return 0.5

    def _eis_to_dhct(self, params: NyquistParameters) -> float:
        """Map EIS parameters to DHCT (normalized 0-1)."""
        if params.solution_resistance > 0:
            raw = 1.0 / (1.0 + params.solution_resistance / 10.0)
            return min(1.0, max(0.0, raw))
        return 0.5

    def _eis_to_rkt(self, params: NyquistParameters) -> float:
        """Map EIS parameters to RKT (normalized 0-1)."""
        optimal_rct = 50.0
        if params.charge_transfer_resistance > 0:
            raw = 1.0 - abs(params.charge_transfer_resistance - optimal_rct) / optimal_rct
            return min(1.0, max(0.0, raw))
        return 0.5

    def _eis_to_icfd(self, params: NyquistParameters) -> float:
        """Map EIS parameters to ICFD (normalized 0-1)."""
        if params.warburg_coefficient > 0:
            raw = 1.0 / (1.0 + params.warburg_coefficient / 10.0)
            return min(1.0, max(0.0, raw))
        return 0.6

    def _eis_to_ntii(self, params: NyquistParameters) -> float:
        """Map EIS parameters to NTII (normalized 0-1, lower is better)."""
        raw = 0.37 + params.warburg_coefficient / 100.0
        return min(1.0, max(0.0, raw))

    def _estimate_gradient(self, params: NyquistParameters) -> float:
        """Estimate concentration gradient from EIS."""
        gradient = params.charge_transfer_resistance / 500.0
        return min(1.0, max(0.01, gradient))

    def _estimate_potential_gradient(self, params: NyquistParameters) -> float:
        """Estimate potential gradient from EIS."""
        if params.solution_resistance > 0:
            return min(20.0, 10.0 / params.solution_resistance)
        return 10.0

    def _calculate_confidence(self, params: NyquistParameters) -> float:
        """Calculate confidence in EIS-to-LFI conversion."""
        confidence = 0.7
        if params.characteristic_frequency > 0:
            confidence += 0.1
        if params.warburg_coefficient > 0:
            confidence += 0.1
        if params.coherence_length > 0.3:
            confidence += 0.1
        return min(1.0, confidence)
