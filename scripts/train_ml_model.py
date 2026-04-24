#!/usr/bin/env python
"""Train ML model for LFI prediction - numpy free version."""

import sys
import os
import random
import math

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.ml.data_preprocessor import DataPreprocessor
from ion_logic.ml.model_trainer import ModelTrainer
from ion_logic.ml.lfi_predictor import LFIPredictor


def generate_training_data(n_samples: int = 200) -> tuple:
    """Generate synthetic training data for ML model."""
    random.seed(42)
    
    X = []
    y = []
    
    for _ in range(n_samples):
        # Random EIS parameters
        rs = random.uniform(5, 50)
        rct = random.uniform(10, 200)
        warburg = random.uniform(1, 30)
        coherence = random.uniform(0.1, 0.9)
        
        # Random physics parameters
        diffusion = random.uniform(1e-12, 1e-8)
        debye = random.uniform(0.1, 5)
        exchange = random.uniform(1e-4, 0.1)
        ionic = random.uniform(0.1, 2)
        
        features = [rs, rct, warburg, coherence, diffusion, debye, exchange, ionic]
        
        # Calculate target LFI using physics-based formula
        nifp = min(1.0, rct / (rs * 50))
        dhct = min(1.0, 1.0 / (1.0 + rs / 20))
        rkt_val = min(1.0, exchange * 100)
        msc = coherence
        icfd = min(1.0, 1.0 / (1.0 + warburg / 20))
        ntii = min(1.0, 0.37 + warburg / 100)
        
        lfi = (0.26 * nifp + 0.22 * dhct + 0.20 * rkt_val + 
               0.16 * msc + 0.10 * icfd + 0.06 * ntii)
        
        # Add noise
        lfi += random.gauss(0, 0.02)
        lfi = max(0.0, min(1.0, lfi))
        
        X.append(features)
        y.append(lfi)
    
    return X, y


def main():
    print("=" * 60)
    print("Training ML Model for LFI Prediction (NumPy-Free)")
    print("=" * 60)
    
    # Generate training data
    print("\n📊 Generating synthetic training data...")
    X, y = generate_training_data(200)
    print(f"  Generated {len(X)} samples")
    
    # Preprocess
    preprocessor = DataPreprocessor()
    X_norm = preprocessor.normalize(X, fit=True)
    
    # Split data (80/20)
    split_idx = int(0.8 * len(X))
    X_train = X_norm[:split_idx]
    y_train = y[:split_idx]
    X_test = X_norm[split_idx:]
    y_test = y[split_idx:]
    
    print(f"\n📊 Data split:")
    print(f"  Training: {len(X_train)} samples")
    print(f"  Testing: {len(X_test)} samples")
    
    # Train models
    trainer = ModelTrainer()
    
    print("\n🤖 Training Linear Regression...")
    result_lr = trainer.train_linear_regression(X_train, y_train)
    print(f"  R² = {result_lr.r2_score:.4f}, MSE = {result_lr.mse:.4f}")
    
    print("\n🌲 Training Random Forest...")
    result_rf = trainer.train_random_forest(X_train, y_train)
    print(f"  R² = {result_rf.r2_score:.4f}, MSE = {result_rf.mse:.4f}")
    
    # Test on unseen data
    print("\n🧪 Testing on unseen data...")
    for name, model in trainer.models.items():
        preds = model.predict(X_test)
        mse = sum((p - t) ** 2 for p, t in zip(preds, y_test)) / len(y_test)
        print(f"  {name}: MSE = {mse:.4f}")
    
    # Save models
    trainer.save_models()
    
    # Create predictor
    predictor = LFIPredictor()
    predictor.set_models(trainer.models)
    
    # Test predictor
    print("\n🔮 Testing predictor on sample:")
    sample = [X_test[0]]
    prediction = predictor.predict(sample)
    print(f"  Predicted LFI: {prediction.lfi:.4f}")
    print(f"  Confidence: {prediction.confidence:.1%}")
    print(f"  Model predictions: {prediction.model_predictions}")
    
    print("\n" + "=" * 60)
    print("✅ ML Model Training Complete (No NumPy Required)!")
    print("=" * 60)


if __name__ == "__main__":
    main()
