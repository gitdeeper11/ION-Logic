"""LFI ensemble combining NernstNN, XGBoost, and LSTM predictions.

Ensemble formula: LFI_ensemble = 0.36·LFI_NernstNN + 0.32·LFI_XGB + 0.32·LFI_LSTM
"""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class EnsembleResult:
    """Ensemble prediction result."""
    lfi: float
    nernst_nn_lfi: float
    xgboost_lfi: float
    lstm_lfi: float
    weights: Dict[str, float]
    confidence: float


class LFIEnsemble:
    """Ensemble model for LFI prediction with three components."""

    # Default weights (from paper)
    DEFAULT_WEIGHTS = {
        "nernst_nn": 0.36,
        "xgboost": 0.32,
        "lstm": 0.32,
    }

    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()

    def predict(
        self,
        nernst_nn_lfi: float,
        xgboost_lfi: float,
        lstm_lfi: float,
    ) -> EnsembleResult:
        """Compute ensemble LFI from three component predictions.

        Args:
            nernst_nn_lfi: Prediction from Nernst-Planck neural network
            xgboost_lfi: Prediction from XGBoost with SHAP
            lstm_lfi: Prediction from LSTM time-series model

        Returns:
            EnsembleResult with weighted average and confidence
        """
        # Weighted average
        lfi = (
            self.weights["nernst_nn"] * nernst_nn_lfi +
            self.weights["xgboost"] * xgboost_lfi +
            self.weights["lstm"] * lstm_lfi
        )

        # Clamp to [0, 1]
        lfi = max(0.0, min(1.0, lfi))

        # Compute confidence based on agreement between models
        values = [nernst_nn_lfi, xgboost_lfi, lstm_lfi]
        std_dev = (max(values) - min(values)) / 2.0 if values else 1.0
        confidence = max(0.0, 1.0 - std_dev)

        return EnsembleResult(
            lfi=lfi,
            nernst_nn_lfi=nernst_nn_lfi,
            xgboost_lfi=xgboost_lfi,
            lstm_lfi=lstm_lfi,
            weights=self.weights,
            confidence=confidence,
        )

    def update_weights(self, new_weights: Dict[str, float]) -> None:
        """Update ensemble weights."""
        total = sum(new_weights.values())
        if abs(total - 1.0) > 0.01:
            # Normalize
            for k in new_weights:
                new_weights[k] /= total
        self.weights = new_weights
