#!/usr/bin/env python
"""ML-enhanced EIS analysis with physics-based LFI prediction."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, PhysicsIntegratedConverter
from ion_logic.ml import LFIPredictor
import numpy as np


def main():
    print("=" * 60)
    print("ML-Enhanced ION-Logic Analysis")
    print("=" * 60)
    
    # Load ML model if available
    predictor = LFIPredictor()
    try:
        import joblib
        models = {}
        for name in ['linear_regression', 'random_forest', 'svr']:
            path = f"models/ml/{name}.pkl"
            if os.path.exists(path):
                models[name] = joblib.load(path)
        if models:
            predictor.set_models(models)
            print("✅ Loaded ML models")
    except Exception as e:
        print(f"⚠️ ML models not available: {e}")
        print("   Using physics-based prediction only")
    
    parser = EISParser()
    converter = PhysicsIntegratedConverter()
    
    eis_files = [
        ("data/examples/battery_electrolyte_real.csv", "Li-ion Battery"),
        ("data/examples/pem_membrane_real.csv", "PEM Fuel Cell"),
    ]
    
    print("\n" + "=" * 60)
    print("Comparing Physics vs ML Predictions")
    print("=" * 60)
    
    for filepath, name in eis_files:
        if not os.path.exists(filepath):
            continue
        
        spectrum = parser.parse_csv(filepath)
        spectrum.platform_id = name
        
        # Physics-based prediction
        result = converter.convert(spectrum)
        
        # ML prediction
        from ion_logic.eis import NyquistAnalyzer
        analyzer = NyquistAnalyzer()
        eis_params = analyzer.analyze(spectrum)
        
        features = np.array([[
            eis_params.solution_resistance,
            eis_params.charge_transfer_resistance,
            eis_params.warburg_coefficient,
            eis_params.coherence_length,
            1e-9, 0.3, 0.001, 1.0
        ]])
        
        ml_result = predictor.predict(features)
        
        print(f"\n📊 {name}:")
        print(f"  Physics LFI:  {result.lfi:.4f} [{result.status}]")
        print(f"  ML LFI:       {ml_result.lfi:.4f} (confidence: {ml_result.confidence:.1%})")
        
        if ml_result.model_predictions:
            print(f"  Ensemble:     {ml_result.model_predictions}")
        
        # Combined prediction (weighted average)
        combined = 0.6 * result.lfi + 0.4 * ml_result.lfi
        print(f"  Combined:     {combined:.4f}")


if __name__ == "__main__":
    main()
