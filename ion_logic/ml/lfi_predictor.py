"""ML-based LFI predictor with ensemble learning (numpy free)."""

import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class MLPrediction:
    """ML prediction result."""
    lfi: float
    confidence: float
    model_predictions: Dict[str, float]
    feature_importance: Dict[str, float]


class LFIPredictor:
    """Ensemble ML predictor for LFI."""

    def __init__(self):
        self.models = {}
        self.model_weights = {
            'linear_regression': 0.5,
            'random_forest': 0.5,
        }
        self.feature_names = [
            'Rs', 'Rct', 'Warburg', 'Coherence',
            'Diffusion', 'DebyeLength', 'ExchangeCurrent', 'IonicStrength'
        ]

    def set_models(self, models: dict):
        """Set trained models."""
        self.models = models

    def predict(self, features: List[List[float]]) -> MLPrediction:
        """Predict LFI using ensemble of trained models."""
        predictions = {}
        
        for name, model in self.models.items():
            if hasattr(model, 'predict'):
                pred = model.predict(features)[0]
                predictions[name] = float(pred)
        
        if not predictions:
            # Fallback to physics-based estimation
            lfi = self._physics_based_estimate(features[0])
            return MLPrediction(
                lfi=lfi,
                confidence=0.5,
                model_predictions={'physics': lfi},
                feature_importance=self._calculate_importance(features[0])
            )
        
        # Weighted ensemble
        total_weight = sum(self.model_weights.get(name, 0) for name in predictions)
        if total_weight > 0:
            lfi = sum(predictions[name] * self.model_weights.get(name, 0) / total_weight 
                     for name in predictions)
        else:
            lfi = sum(predictions.values()) / len(predictions)
        
        # Calculate confidence based on prediction agreement
        pred_values = list(predictions.values())
        mean_pred = sum(pred_values) / len(pred_values)
        std_pred = math.sqrt(sum((p - mean_pred) ** 2 for p in pred_values) / len(pred_values))
        confidence = 1.0 - (std_pred / (abs(mean_pred) + 1e-8))
        confidence = min(1.0, max(0.0, confidence))
        
        return MLPrediction(
            lfi=float(lfi),
            confidence=float(confidence),
            model_predictions=predictions,
            feature_importance=self._calculate_importance(features[0])
        )

    def _physics_based_estimate(self, features: List[float]) -> float:
        """Fallback physics-based LFI estimation."""
        rs, rct, warburg, coherence, diffusion, debye, i0, ionic = features
        
        nifp = min(1.0, rct / (rs * 50)) if rs > 0 else 0.5
        dhct = min(1.0, 1.0 / (1.0 + rs / 20))
        rkt_val = min(1.0, i0 * 10)
        msc = coherence
        icfd = min(1.0, 1.0 / (1.0 + warburg / 20))
        ntii = min(1.0, 0.37 + warburg / 100)
        
        lfi = (0.26 * nifp + 0.22 * dhct + 0.20 * rkt_val + 
               0.16 * msc + 0.10 * icfd + 0.06 * ntii)
        
        return lfi

    def _calculate_importance(self, features: List[float]) -> Dict[str, float]:
        """Calculate feature importance for current prediction."""
        nominal = [10, 50, 5, 0.5, 1e-9, 0.3, 0.001, 1.0]
        importance = [abs(f - n) / (abs(n) + 1e-8) for f, n in zip(features, nominal)]
        total = sum(importance)
        if total > 0:
            importance = [i / total for i in importance]
        
        return dict(zip(self.feature_names, importance))

    def calibrate(self, X: List[List[float]], y: List[float]):
        """Calibrate model weights based on validation data."""
        if not self.models:
            return
        
        errors = {}
        for name, model in self.models.items():
            preds = model.predict(X)
            mse = sum((p - t) ** 2 for p, t in zip(preds, y)) / len(y)
            errors[name] = 1.0 / (mse + 1e-8)
        
        total = sum(errors.values())
        if total > 0:
            for name in self.model_weights:
                self.model_weights[name] = errors.get(name, 0) / total
            print(f"📊 Calibrated weights: {self.model_weights}")
