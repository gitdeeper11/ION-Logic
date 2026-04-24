"""Li-ion / Na-ion battery electrolyte environment configuration.

Parameters:
- Electrolyte: LiPF6/EC-DMC, solid electrolytes, gel polymers
- Concentration range: 0.5–3.0 M
- Temperature range: -20 to +80°C
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class BatteryElectrolyteEnvironment:
    """Battery electrolyte environment configuration."""

    electrolyte: str = "LiPF6_EC_DMC"
    concentration: float = 1.0  # mol/L
    temperature: float = 298.15  # K
    cycling_rate: str = "1C"
    state_of_charge: float = 50.0  # %
    cathode_material: str = "NMC-811"
    anode_material: str = "graphite"

    # Default parameters for this environment
    default_diffusion_coefficient: float = 1.8e-9  # m²/s
    default_ionic_valence: int = 1
    default_mean_ionic_diameter: float = 165.0  # pm
    default_exchange_current: float = 1.0  # A/m²

    def get_lfi_thresholds(self) -> dict:
        """Get environment-specific LFI thresholds."""
        return {
            "EXCELLENT": 0.20,
            "GOOD": 0.38,
            "MODERATE": 0.58,
            "CRITICAL": 0.78,
            "COLLAPSE": 1.00,
        }

    def get_expected_lifetime_days(self) -> int:
        """Get expected battery lifetime in days."""
        if "LFP" in self.cathode_material:
            return 2000
        elif "NMC" in self.cathode_material:
            return 1000
        else:
            return 500
