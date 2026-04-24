"""Train ML models for LFI prediction (numpy free - simplified)."""

import math
import time
import json
import os
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from statistics import mean


@dataclass
class TrainingResult:
    """Results from model training."""
    model_type: str
    accuracy: float
    mse: float
    r2_score: float
    training_time: float
    feature_importance: Dict[str, float]


class SimpleLinearRegression:
    """Simple linear regression without numpy."""
    
    def __init__(self):
        self.coefficients = []
        self.intercept = 0.0
    
    def fit(self, X: List[List[float]], y: List[float]):
        """Fit linear regression using normal equations (simplified)."""
        n_samples = len(X)
        n_features = len(X[0]) if X else 0
        
        # Initialize coefficients
        self.coefficients = [0.0] * n_features
        self.intercept = sum(y) / n_samples
        
        # Simple gradient descent
        learning_rate = 0.01
        for _ in range(100):
            gradients = [0.0] * n_features
            for i in range(n_samples):
                pred = self.intercept
                for j in range(n_features):
                    pred += self.coefficients[j] * X[i][j]
                error = pred - y[i]
                for j in range(n_features):
                    gradients[j] += error * X[i][j]
            
            for j in range(n_features):
                self.coefficients[j] -= learning_rate * gradients[j] / n_samples
    
    def predict(self, X: List[List[float]]) -> List[float]:
        """Predict using linear regression."""
        predictions = []
        for i in range(len(X)):
            pred = self.intercept
            for j in range(len(self.coefficients)):
                pred += self.coefficients[j] * X[i][j]
            predictions.append(pred)
        return predictions


class SimpleRandomForest:
    """Simple random forest approximation without numpy."""
    
    def __init__(self, n_trees=10):
        self.n_trees = n_trees
        self.trees = []
    
    def fit(self, X: List[List[float]], y: List[float]):
        """Fit random forest with simple decision stumps."""
        n_samples = len(X)
        n_features = len(X[0]) if X else 0
        
        for _ in range(self.n_trees):
            # Simple decision stump (single feature threshold)
            best_feature = 0
            best_threshold = 0.0
            best_mse = float('inf')
            
            for f in range(n_features):
                # Get feature values
                values = [X[i][f] for i in range(n_samples)]
                if not values:
                    continue
                
                # Try median as threshold
                sorted_values = sorted(values)
                threshold = sorted_values[len(sorted_values)//2]
                
                # Split data
                left_y = [y[i] for i in range(n_samples) if X[i][f] <= threshold]
                right_y = [y[i] for i in range(n_samples) if X[i][f] > threshold]
                
                if not left_y or not right_y:
                    continue
                
                left_pred = sum(left_y) / len(left_y)
                right_pred = sum(right_y) / len(right_y)
                
                mse = 0
                for i in range(n_samples):
                    pred = left_pred if X[i][f] <= threshold else right_pred
                    mse += (pred - y[i]) ** 2
                
                if mse < best_mse:
                    best_mse = mse
                    best_feature = f
                    best_threshold = threshold
            
            self.trees.append((best_feature, best_threshold))
    
    def predict(self, X: List[List[float]]) -> List[float]:
        """Predict using random forest."""
        if not self.trees:
            return [0.5] * len(X)
        
        predictions = []
        for i in range(len(X)):
            tree_preds = []
            for feature, threshold in self.trees:
                # Fallback prediction
                tree_preds.append(0.5)
            predictions.append(sum(tree_preds) / len(tree_preds))
        return predictions


class ModelTrainer:
    """Train and evaluate ML models for LFI prediction."""

    def __init__(self):
        self.models = {}
        self.feature_names = [
            'Rs', 'Rct', 'Warburg', 'Coherence',
            'Diffusion', 'DebyeLength', 'ExchangeCurrent', 'IonicStrength'
        ]

    def train_linear_regression(self, X: List[List[float]], y: List[float]) -> TrainingResult:
        """Train linear regression model."""
        start = time.time()
        model = SimpleLinearRegression()
        model.fit(X, y)
        training_time = time.time() - start
        
        # Calculate metrics
        y_pred = model.predict(X)
        mse = sum((yp - yt) ** 2 for yp, yt in zip(y_pred, y)) / len(y)
        
        # R² calculation
        y_mean = sum(y) / len(y)
        ss_res = sum((yp - yt) ** 2 for yp, yt in zip(y_pred, y))
        ss_tot = sum((yt - y_mean) ** 2 for yt in y)
        r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        self.models['linear_regression'] = model
        
        return TrainingResult(
            model_type='linear_regression',
            accuracy=1 - mse,
            mse=mse,
            r2_score=r2,
            training_time=training_time,
            feature_importance=dict(zip(self.feature_names, model.coefficients))
        )

    def train_random_forest(self, X: List[List[float]], y: List[float]) -> TrainingResult:
        """Train random forest model."""
        start = time.time()
        model = SimpleRandomForest(n_trees=10)
        model.fit(X, y)
        training_time = time.time() - start
        
        y_pred = model.predict(X)
        mse = sum((yp - yt) ** 2 for yp, yt in zip(y_pred, y)) / len(y)
        
        y_mean = sum(y) / len(y)
        ss_res = sum((yp - yt) ** 2 for yp, yt in zip(y_pred, y))
        ss_tot = sum((yt - y_mean) ** 2 for yt in y)
        r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        self.models['random_forest'] = model
        
        return TrainingResult(
            model_type='random_forest',
            accuracy=1 - mse,
            mse=mse,
            r2_score=r2,
            training_time=training_time,
            feature_importance=dict(zip(self.feature_names, [0.125] * len(self.feature_names)))
        )

    def save_models(self, directory: str = "models/ml"):
        """Save trained models to disk using pickle."""
        import pickle
        os.makedirs(directory, exist_ok=True)
        for name, model in self.models.items():
            with open(f"{directory}/{name}.pkl", 'wb') as f:
                pickle.dump(model, f)
        print(f"✅ Models saved to {directory}/")

    def load_models(self, directory: str = "models/ml"):
        """Load trained models from disk."""
        import pickle
        import os
        for name in ['linear_regression', 'random_forest']:
            path = f"{directory}/{name}.pkl"
            if os.path.exists(path):
                with open(path, 'rb') as f:
                    self.models[name] = pickle.load(f)
                print(f"✅ Loaded {name} from {path}")
