"""Ionic failure type classifier.

Classifies failure types:
- concentration_polarization
- thermal_degradation
- electromagnetic_interference
- fouling
"""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class FailureClassification:
    """Failure classification result."""
    primary_failure_type: str
    confidence: float
    all_probabilities: Dict[str, float]
    recommendation: str


class FailureClassifier:
    """Classify ionic failure type from descriptor patterns."""

    # Pattern signatures for each failure type
    PATTERNS = {
        "concentration_polarization": {
            "nifp": "low",  # NIFP declines
            "dhct": "low",
            "icfd": "low",
            "rkt": "normal",
        },
        "thermal_degradation": {
            "nifp": "normal",
            "dhct": "low",
            "rkt": "high",  # RKT increases
            "icfd": "normal",
        },
        "electromagnetic_interference": {
            "nifp": "erratic",
            "ntii": "high",  # Noise transport increases
            "rkt": "erratic",
            "msc": "normal",
        },
        "fouling": {
            "msc": "low",  # Selectivity drops
            "rkt": "low",
            "dhct": "normal",
            "nifp": "normal",
        },
    }

    RECOMMENDATIONS = {
        "concentration_polarization": "Reduce current density or improve mixing",
        "thermal_degradation": "Reduce operating temperature or improve cooling",
        "electromagnetic_interference": "Add shielding or relocate sensors",
        "fouling": "Clean or replace membrane/electrode",
    }

    def __init__(self):
        pass

    def classify(self, descriptors: Dict[str, float]) -> FailureClassification:
        """Classify failure type from normalized descriptors.

        Args:
            descriptors: Dict with keys: nifp, dhct, rkt, msc, icfd, ntii

        Returns:
            FailureClassification with primary type and probabilities
        """
        probabilities = {}

        for failure_type, pattern in self.PATTERNS.items():
            score = 0.0
            count = 0

            for desc, expected in pattern.items():
                if desc in descriptors:
                    actual = descriptors[desc]
                    if expected == "low":
                        score += max(0.0, 1.0 - actual)
                    elif expected == "high":
                        score += actual
                    elif expected == "normal":
                        score += 1.0 - abs(actual - 0.5) * 2
                    elif expected == "erratic":
                        # For now, assume normal
                        score += 0.5
                    count += 1

            if count > 0:
                probabilities[failure_type] = score / count
            else:
                probabilities[failure_type] = 0.0

        # Normalize probabilities
        total = sum(probabilities.values())
        if total > 0:
            for k in probabilities:
                probabilities[k] /= total

        # Find primary failure type
        primary = max(probabilities.items(), key=lambda x: x[1])
        primary_type, confidence = primary

        recommendation = self.RECOMMENDATIONS.get(primary_type, "Perform full diagnostic")

        return FailureClassification(
            primary_failure_type=primary_type,
            confidence=confidence,
            all_probabilities=probabilities,
            recommendation=recommendation,
        )
