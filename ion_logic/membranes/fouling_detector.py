"""Membrane fouling detection and early warning."""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class FoulingResult:
    """Fouling detection result."""
    is_fouling: bool
    confidence: float  # 0-1
    fouling_type: str  # organic, inorganic, biofouling, particulate
    recommendation: str


class FoulingDetector:
    """Detect membrane fouling from transport parameters."""

    def __init__(self, baseline_permeability: Optional[float] = None):
        self.baseline_permeability = baseline_permeability
        self.history: List[float] = []

    def update_permeability(self, permeability: float) -> None:
        """Update permeability history."""
        self.history.append(permeability)
        if len(self.history) > 100:
            self.history.pop(0)

    def detect(
        self,
        current_permeability: float,
        current_selectivity: float,
    ) -> FoulingResult:
        """Detect fouling from current measurements."""
        self.update_permeability(current_permeability)

        confidence = 0.0
        fouling_type = "unknown"

        # Check permeability decline
        if self.baseline_permeability:
            perm_decline = 1.0 - (current_permeability / self.baseline_permeability)
            if perm_decline > 0.3:
                confidence += 0.5
                fouling_type = "particulate"
            elif perm_decline > 0.15:
                confidence += 0.3

        # Check selectivity decline
        if current_selectivity < 0.55:
            confidence += 0.4
            fouling_type = "organic"

        # Check trend in history
        if len(self.history) >= 5:
            recent = self.history[-5:]
            if all(recent[i] < recent[i - 1] for i in range(1, 5)):
                confidence += 0.2

        is_fouling = confidence > 0.4
        confidence = min(1.0, confidence)

        if is_fouling:
            recommendation = "Clean membrane immediately or replace degraded membrane"
        else:
            recommendation = "Continue routine monitoring"

        return FoulingResult(
            is_fouling=is_fouling,
            confidence=confidence,
            fouling_type=fouling_type,
            recommendation=recommendation,
        )
