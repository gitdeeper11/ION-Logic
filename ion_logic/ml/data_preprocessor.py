"""Data preprocessing for ML models - numpy free."""

import math
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from statistics import mean, stdev


@dataclass
class NormalizedData:
    """Normalized data for ML training."""
    features: List[List[float]]
    targets: List[float]
    feature_names: List[str]
    mean: List[float]
    std: List[float]


class DataPreprocessor:
    """Preprocess EIS and physics data for ML models (no numpy)."""

    def __init__(self):
        self.feature_means = []
        self.feature_stds = []

    def extract_features(self, eis_params: dict, physics_params: dict) -> List[float]:
        """Extract feature vector from EIS and physics parameters."""
        features = [
            eis_params.get('rs', 10.0),
            eis_params.get('rct', 50.0),
            eis_params.get('warburg', 5.0),
            eis_params.get('coherence', 0.5),
            physics_params.get('diffusion', 1e-9),
            physics_params.get('debye_length', 0.3),
            physics_params.get('exchange_current', 0.001),
            physics_params.get('ionic_strength', 1.0),
        ]
        return features

    def normalize(self, data: List[List[float]], fit: bool = True) -> List[List[float]]:
        """Normalize features to zero mean and unit variance."""
        n_features = len(data[0]) if data else 0
        n_samples = len(data)
        
        if fit and n_samples > 0:
            # Calculate mean
            self.feature_means = []
            for j in range(n_features):
                col = [data[i][j] for i in range(n_samples)]
                self.feature_means.append(sum(col) / n_samples)
            
            # Calculate std
            self.feature_stds = []
            for j in range(n_features):
                col = [data[i][j] for i in range(n_samples)]
                mean_val = self.feature_means[j]
                variance = sum((x - mean_val) ** 2 for x in col) / n_samples
                self.feature_stds.append(math.sqrt(variance) + 1e-8)
        
        # Normalize
        normalized = []
        for i in range(n_samples):
            row = []
            for j in range(n_features):
                val = (data[i][j] - self.feature_means[j]) / self.feature_stds[j]
                row.append(val)
            normalized.append(row)
        
        return normalized

    def denormalize(self, data: List[float]) -> List[float]:
        """Denormalize predictions back to original scale."""
        return [data[i] * self.feature_stds[i] + self.feature_means[i] 
                for i in range(len(data))]

    def create_sequence_data(self, lfi_history: List[float], seq_length: int = 10):
        """Create sequence data for LSTM training."""
        if len(lfi_history) < seq_length + 1:
            return [], []
        
        X, y = [], []
        for i in range(len(lfi_history) - seq_length):
            X.append(lfi_history[i:i+seq_length])
            y.append(lfi_history[i+seq_length])
        
        return X, y
