"""SHAP-based explainer for LFI predictions.

Identifies which descriptor contributed most to LFI decline and
provides actionable engineering recommendations.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class SHAPExplanation:
    """SHAP attribution result."""
    lfi: float
    base_lfi: float
    contributions: Dict[str, float]  # descriptor → contribution
    dominant_driver: str
    dominant_contribution: float
    recommendation: str


class SHAPExplainer:
    """SHAP-based explainability for LFI predictions."""

    # Mapping from dominant driver to recommendation
    RECOMMENDATIONS = {
        "nifp": "Check concentration polarization / reduce current density",
        "dhct": "Adjust ionic strength / change electrolyte concentration",
        "rkt": "Inspect electrode surface / replace contaminated electrodes",
        "msc": "Inspect membrane fouling / replace degraded membrane",
        "icfd": "Improve mixing / add stirring / thermal management",
        "ntii": "Improve electromagnetic shielding / replace noisy sensors",
    }

    def __init__(self, base_lfi: float = 0.20):
        """Initialize SHAP explainer.

        Args:
            base_lfi: Baseline LFI value (e.g., from previous measurement)
        """
        self.base_lfi = base_lfi

    def explain(
        self,
        current_lfi: float,
        descriptors: Dict[str, float],
        previous_descriptors: Optional[Dict[str, float]] = None,
    ) -> SHAPExplanation:
        """Compute SHAP contributions for LFI change.

        Args:
            current_lfi: Current LFI value
            descriptors: Current descriptor values (normalized)
            previous_descriptors: Previous descriptor values (for delta analysis)

        Returns:
            SHAPExplanation with contributions and recommendation
        """
        contributions = {}
        delta_lfi = current_lfi - self.base_lfi

        if previous_descriptors:
            # Compute per-descriptor contribution based on change
            total_change = 0.0
            for name, current_val in descriptors.items():
                prev_val = previous_descriptors.get(name, self.base_lfi)
                change = current_val - prev_val
                # Weight by LFI weight from paper
                weight = self._get_weight(name)
                contribution = change * weight
                contributions[name] = contribution
                total_change += contribution

            # Normalize if needed
            if abs(total_change) > 1e-6:
                for name in contributions:
                    contributions[name] *= delta_lfi / total_change
        else:
            # Simple contribution: difference from baseline
            for name, val in descriptors.items():
                weight = self._get_weight(name)
                contributions[name] = (val - 0.5) * weight * delta_lfi * 2

        # Find dominant driver
        dominant_driver = max(contributions.items(), key=lambda x: abs(x[1]))
        driver_name, driver_contrib = dominant_driver

        # Generate recommendation
        recommendation = self.RECOMMENDATIONS.get(
            driver_name,
            "Perform full electrochemical system diagnostic"
        )

        # If LFI is good, adjust recommendation
        if current_lfi < 0.20:
            recommendation = "Continue standard ionic coherence monitoring"
        elif current_lfi < 0.38:
            recommendation = "Schedule seasonal impedance spectroscopy review"

        return SHAPExplanation(
            lfi=current_lfi,
            base_lfi=self.base_lfi,
            contributions=contributions,
            dominant_driver=driver_name,
            dominant_contribution=driver_contrib,
            recommendation=recommendation,
        )

    def _get_weight(self, descriptor_name: str) -> float:
        """Get LFI weight for descriptor."""
        weights = {
            "nifp": 0.26,
            "dhct": 0.22,
            "rkt": 0.20,
            "msc": 0.16,
            "icfd": 0.10,
            "ntii": 0.06,
        }
        return weights.get(descriptor_name.lower(), 0.10)
