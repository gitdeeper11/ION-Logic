"""PEM fuel cell / electrolyzer membrane environment configuration.

Parameters:
- Membrane: Nafion 117/212, PEMFC stacks, PEM electrolyzers
- Concentration range: 0.1–2.0 M H⁺
- Temperature range: 60–90°C
"""

from dataclasses import dataclass


@dataclass
class PEMMembraneEnvironment:
    """PEM membrane environment configuration."""

    membrane_type: str = "Nafion_117"
    temperature: float = 353.15  # K (80°C)
    current_density: float = 1.5  # A/cm²
    relative_humidity: float = 0.85
    membrane_thickness: float = 183.0  # μm for Nafion 117

    # Default parameters
    default_diffusion_coefficient: float = 1.2e-9  # m²/s
    default_ionic_valence: int = 1  # H⁺
    default_mean_ionic_diameter: float = 240.0  # pm

    def get_lfi_thresholds(self) -> dict:
        """Get environment-specific LFI thresholds."""
        # PEM has higher thresholds due to stricter requirements
        return {
            "EXCELLENT": 0.15,
            "GOOD": 0.30,
            "MODERATE": 0.50,
            "CRITICAL": 0.70,
            "COLLAPSE": 1.00,
        }

    def get_hydration_status(self) -> str:
        """Get membrane hydration status."""
        if self.relative_humidity > 0.9:
            return "OVER_HYDRATED"
        elif self.relative_humidity > 0.7:
            return "OPTIMAL"
        elif self.relative_humidity > 0.5:
            return "MODERATE"
        else:
            return "DEHYDRATED"
