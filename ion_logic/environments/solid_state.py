"""Solid-state ionic conductor environment configuration.

Parameters:
- Materials: LLZO, NASICON, sulfide glass ceramics
- Conductivity range: 0.1–10 mS/cm
- Temperature range: 25–300°C
"""

from dataclasses import dataclass


@dataclass
class SolidStateEnvironment:
    """Solid-state ionic conductor environment configuration."""

    material: str = "LLZO"  # Li6.4La3Zr1.4Ta0.6O12
    temperature: float = 298.15  # K
    conductivity: float = 1.8  # mS/cm
    grain_structure: str = "columnar"  # columnar, equiaxed
    sintering_temperature: float = 1473.15  # K (1200°C)

    # Default parameters
    default_diffusion_coefficient: float = 1.5e-12  # m²/s (lower in solids)
    default_ionic_valence: int = 1
    default_mean_ionic_diameter: float = 120.0  # pm

    def get_lfi_thresholds(self) -> dict:
        """Get environment-specific LFI thresholds."""
        return {
            "EXCELLENT": 0.18,
            "GOOD": 0.35,
            "MODERATE": 0.55,
            "CRITICAL": 0.72,
            "COLLAPSE": 1.00,
        }

    def get_activation_energy(self) -> float:
        """Get ionic conductivity activation energy (eV)."""
        if self.material == "LLZO":
            return 0.35
        elif self.material == "NASICON":
            return 0.30
        else:
            return 0.40
