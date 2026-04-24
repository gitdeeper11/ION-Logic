"""Biological neural channel environment configuration.

Parameters:
- Channels: Na⁺/K⁺ ATPase, voltage-gated channels, gap junctions
- Concentration range: 10–140 mM
- Temperature range: 35–42°C
"""

from dataclasses import dataclass


@dataclass
class NeuralChannelEnvironment:
    """Biological neural channel environment configuration."""

    channel_type: str = "voltage_gated_Na"
    temperature: float = 310.15  # K (37°C)
    membrane_potential: float = -70.0  # mV
    extracellular_Na: float = 145.0  # mM
    intracellular_Na: float = 15.0  # mM
    extracellular_K: float = 4.0  # mM
    intracellular_K: float = 140.0  # mM

    # Default parameters
    default_diffusion_coefficient: float = 1.0e-9  # m²/s
    default_ionic_valence: int = 1

    def get_reversal_potential(self, ion: str) -> float:
        """Calculate Nernst reversal potential for given ion."""
        R = 8.314
        F = 96485
        T = self.temperature

        if ion == "Na":
            out = self.extracellular_Na
            inn = self.intracellular_Na
        elif ion == "K":
            out = self.extracellular_K
            inn = self.intracellular_K
        else:
            return 0.0

        if inn > 0:
            E = (R * T / F) * (out / inn)
            return E * 1000  # mV
        return 0.0

    def get_lfi_thresholds(self) -> dict:
        """Get environment-specific LFI thresholds."""
        return {
            "EXCELLENT": 0.25,
            "GOOD": 0.42,
            "MODERATE": 0.60,
            "CRITICAL": 0.75,
            "COLLAPSE": 1.00,
        }
